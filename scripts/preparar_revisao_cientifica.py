"""Reconstrói o conjunto de revisão a partir de baterias fixadas por hash."""
import argparse, csv, hashlib, json, shutil, tarfile
from pathlib import Path
from validar_campanha import validate

def digest(p):
    h = hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda: f.read(1048576), b''):
            h.update(b)
    return h.hexdigest()

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--catalog', type=Path, required=True)
    p.add_argument('--previous-index', type=Path, required=True)
    p.add_argument('--archive-dir', type=Path, required=True)
    p.add_argument('--out', type=Path, required=True)
    p.add_argument('--additional-environment-index', type=Path)
    a = p.parse_args(); out = a.out.resolve(); out.mkdir(parents=True, exist_ok=False)
    (out / 'inputs').mkdir(); rows = []; sources = []
    previous = list(csv.DictReader(a.previous_index.open()))
    for r in previous:
        src = a.previous_index.parent / r['campaign']; target = out / 'inputs' / src.name
        v = validate(src); shutil.copytree(src, target)
        rows.append(dict(r, campaign=str(target.relative_to(out))))
        sources.append(dict(run=r['run'], csv_sha256=digest(src / 'transfer.csv'), validation=v))
    catalog = json.loads(a.catalog.read_text())
    for record in catalog['records']:
        assert record['validation'] == 'PASS'
        archive = a.archive_dir / Path(record['archive']).name
        assert digest(archive) == record['archive_sha256'], archive
        with tarfile.open(archive) as tar:
            campaign = record['campaigns'][0]; name = Path(campaign['path']).name
            prefix = Path(record['run']).name + '/source/campaigns/' + name + '/'
            target = out / 'inputs' / name; target.mkdir()
            for m in tar.getmembers():
                if not m.name.startswith(prefix) or not m.isfile():
                    continue
                relative = Path(m.name[len(prefix):])
                assert not relative.is_absolute() and '..' not in relative.parts
                dest = target / relative; dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(tar.extractfile(m).read())
        assert digest(target / 'transfer.csv') == campaign['csv_sha256']
        v = validate(target)
        rows.append(dict(node=record['node'], block=record['block'], run=record['run'], campaign=str(target.relative_to(out))))
        sources.append(dict(run=record['run'], archive=record['archive'], archive_sha256=record['archive_sha256'],
                            csv_sha256=digest(target / 'transfer.csv'), validation=v))
    assert len({r['run'] for r in rows}) == len(rows)
    with (out / 'campaign-index.csv').open('w') as f:
        w = csv.DictWriter(f, fieldnames=['node', 'block', 'run', 'campaign']); w.writeheader(); w.writerows(rows)
    (out / 'dataset-provenance.json').write_text(json.dumps(dict(catalog_sha256=digest(a.catalog),
        previous_index_sha256=digest(a.previous_index), campaigns=sources), indent=2) + '\n')
    latest = {r['node']:r['campaign'] for r in rows}
    if a.additional_environment_index:
        for name in json.loads(a.additional_environment_index.read_text()):
            src = a.additional_environment_index.parent / name
            m = json.loads((src/'manifest.json').read_text())
            if m['hostname'] in latest:continue
            validate(src); target=out/'inputs'/src.name;shutil.copytree(src,target)
            latest[m['hostname']]=str(target.relative_to(out))
    (out/'environment-source-index.json').write_text(json.dumps([latest[n] for n in sorted(latest)],indent=2)+'\n')
    print(json.dumps(dict(jobs=len(rows), observations=sum(x['validation']['rows'] for x in sources))))

if __name__ == '__main__':
    main()
