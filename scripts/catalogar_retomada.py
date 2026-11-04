"""Valida e cataloga baterias conhecidas; não submete nem repete experimentos."""
import getpass
import argparse, csv, datetime, hashlib, json, os, shutil, subprocess
from pathlib import Path
from validar_campanha import validate

def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for b in iter(lambda: f.read(1024 * 1024), b''):
            h.update(b)
    return h.hexdigest()

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root', type=Path, default=Path.cwd())
    p.add_argument('--out', type=Path, required=True)
    p.add_argument('--reconcile-index', action='store_true')
    a = p.parse_args()
    if not os.environ.get('SLURM_JOB_ID'):
        raise RuntimeError('Executar a validação em alocação Slurm, sem benchmark GPU')
    root = a.root.resolve(); out = a.out.resolve(); out.mkdir(parents=True, exist_ok=False)
    entries = []; indices = {}
    for name in ('replication-available-20261023.json', 'replication-hype-20261023.json'):
        file = root / 'runs' / name
        data = json.loads(file.read_text()); indices[name] = data
        shutil.copy2(file, out / (name + '.before'))
        entries.extend(data)
    entries.extend([
        {'node': 'beagle', 'block': 1, 'run': 'runs/20261023T040825Z-c6e61ab8', 'collection_job': '832807', 'analysis_job': '832808'},
        {'node': 'blaise', 'block': 1, 'run': 'runs/20261023T040829Z-11f76256', 'collection_job': '832809', 'analysis_job': '832810'}])
    records = []; failures = []
    for entry in entries:
        record = {k: entry[k] for k in ('node', 'block', 'run', 'collection_job', 'analysis_job')}
        run = (root / entry['run']).resolve()
        try:
            assert root / 'runs' in run.parents
            status = json.loads((run / 'status.json').read_text())
            assert status['status'] == 'ANALYSIS_COMPLETE_REVIEW_PENDING', status
            archive = run.with_suffix('.tar.gz'); external = Path(str(archive) + '.sha256')
            assert sha(archive) == external.read_text().split()[0], 'archive hash'
            count = 0
            for line in (run / 'package-checksums.sha256').read_text().splitlines():
                digest, relative = line.split('  ', 1)
                target = (run / relative).resolve()
                assert run in target.parents and target.is_file() and sha(target) == digest, relative
                count += 1
            campaigns = []
            for name in status['campaigns']:
                campaign = run / name; result = validate(campaign)
                manifest = json.loads((campaign / 'manifest.json').read_text())
                with (campaign / 'transfer.csv').open() as f:
                    first = next(csv.DictReader(f))
                campaigns.append(dict(result, path=str(campaign.relative_to(root)),
                    csv_sha256=sha(campaign / 'transfer.csv'), hostname=manifest['hostname'],
                    gpu=first['gpu_name'], bus_id=first['pci_bus_id']))
            record.update(validation='PASS', scientific_review='PENDING', formal_approved=False,
                archive=str(archive.relative_to(root)), archive_sha256=sha(archive),
                archive_bytes=archive.stat().st_size, internal_hashes=count, campaigns=campaigns,
                plan_sha256=sha(run / 'plan.json'), source_hashes_path=str((run / 'source-hashes.json').relative_to(root)))
            if a.reconcile_index and entry.get('result') != status:
                entry['result'] = status
        except Exception as e:
            record.update(validation='FAIL', error=str(e)); failures.append(entry['run'])
        records.append(record)
    if a.reconcile_index:
        for name, data in indices.items():
            target = root / 'runs' / name
            tmp = target.with_suffix('.json.tmp'); tmp.write_text(json.dumps(data, indent=2) + '\n'); tmp.replace(target)
    jobs = sorted({str(x[k]) for x in entries for k in ('collection_job', 'analysis_job')} | {'832811', '832816'})
    commands = {'squeue': ['squeue', '-u', getpass.getuser(), '--noheader', '--format=%i|%P|%T|%M|%R'],
                'sacct': ['sacct', '-j', ','.join(jobs), '--parsable2', '--format=JobID,Partition,State,ExitCode,NodeList,Elapsed,Reason']}
    for name, command in commands.items():
        r = subprocess.run(command, capture_output=True, text=True)
        (out / (name + '.stdout')).write_text(r.stdout); (out / (name + '.stderr')).write_text(r.stderr)
    report = dict(observed_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
        validation_job=os.environ['SLURM_JOB_ID'], host='gppd-hpc.inf.ufrgs.br', remote_root=str(root),
        git_head=subprocess.check_output(['git', '-C', str(root), 'rev-parse', 'HEAD'], text=True).strip(),
        scope='Known 23 October pilots only; integrity and completion do not approve scientific inference or formal collection',
        records=records, failures=failures, operational_indices_reconciled=a.reconcile_index)
    (out / 'evidence-index.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({'batteries': len(records), 'passed': len(records) - len(failures), 'failures': failures}))
    if failures:
        raise RuntimeError('Baterias não validadas: ' + ', '.join(failures))

if __name__ == '__main__':
    main()
