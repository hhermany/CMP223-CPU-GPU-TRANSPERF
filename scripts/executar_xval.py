#!/usr/bin/env python3
"""Worker Slurm da validação cruzada: banda por eventos da GPU (método do bandwidthTest da NVIDIA).

Compila benchmark/xval/bw_events.cu (CUDA) ou bw_events_hip.cpp (HIP), fixa uma CPU da alocação e
roda o medidor. Mesma identificação, pacote .tar.gz, registro e tratamento de SIGTERM do worker do
estudo. Uso: executar_xval.py --plan <plano> --node <host>
"""
import argparse
import csv
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
from rastreio_piloto_v3 import archive_and_register, job_name, sha, write_identification  # noqa: E402


class TempoEsgotado(Exception):
    pass


def on_sigterm(signum, frame):
    raise TempoEsgotado('SIGTERM recebido (limite de tempo do Slurm ou cancelamento)')


def main():
    started = datetime.now(timezone.utc)
    p = argparse.ArgumentParser(description=__doc__); p.add_argument('--plan', type=Path, required=True); p.add_argument('--node', required=True)
    a = p.parse_args()
    if not os.environ.get('SLURM_JOB_ID'):
        p.error('Slurm allocation required')
    root = Path(__file__).resolve().parents[1]
    meta = json.loads((root/'source.json').read_text())
    for rel, expected in meta['files'].items():
        if sha(root/rel) != expected:
            raise ValueError('Snapshot changed: ' + rel)
    plan = json.loads(a.plan.read_text()); cfg = plan['platforms'][a.node]
    J = plan['J_per_platform'][a.node] if isinstance(plan['J_per_platform'], dict) else plan['J_per_platform']
    index = int(os.environ['SLURM_ARRAY_TASK_ID'])
    if plan['phase'] != 'crossvalidation' or plan['formal_authorized'] or not 1 <= index <= J:
        raise ValueError('This worker only executes the cross-validation plan')
    if any(json.loads(f.read_text())['index'] == index for f in (root/'results'/a.node).glob('*/result.json')):
        raise ValueError('Index already completed in this snapshot')
    if os.uname().nodename != a.node:
        raise ValueError('Unexpected physical node')
    source = root/plan['sources'][cfg['backend']]
    job = os.environ['SLURM_JOB_ID']; out = root/'results'/a.node/job_name(a.node, index, job, started, plan['campaign'])
    out.mkdir(parents=True, exist_ok=False)
    ident = dict(campaign=plan['campaign'], campaign_record='CAMPANHA.json', phase=plan['phase'], node=a.node, partition=cfg['partition'],
                 backend=cfg['backend'], index=index, J_target=J, iterations=plan['iterations'], repetitions=plan['repetitions'],
                 slurm_job_id=job, slurm_array_job_id=os.environ.get('SLURM_ARRAY_JOB_ID'), user=os.environ.get('USER'),
                 directory=str(out.relative_to(root)), started_utc=started.isoformat(), source_commit=meta['commit'],
                 source_branch=meta['branch'], plan_sha256=sha(a.plan), worker_sha256=sha(__file__), source_sha256=sha(source), status='EM_EXECUCAO')
    write_identification(out, ident); signal.signal(signal.SIGTERM, on_sigterm)
    registry = plan.get('registry', 'registro-xval.jsonl')
    try:
        result = run_xval(plan, cfg, out, source, root)
    except Exception as e:
        signal.signal(signal.SIGTERM, signal.SIG_IGN)
        ident.update(status='TEMPO_ESGOTADO' if isinstance(e, TempoEsgotado) else 'FALHA', error=f'{type(e).__name__}: {e}'[-1000:],
                     finished_utc=datetime.now(timezone.utc).isoformat())
        write_identification(out, ident); archive_and_register(root, out, ident, registry); raise
    finished = datetime.now(timezone.utc)
    ident.update(status='COMPLETO', finished_utc=finished.isoformat(), duration_seconds=round((finished - started).total_seconds(), 1), **result)
    write_identification(out, ident); print(json.dumps(archive_and_register(root, out, ident, registry), ensure_ascii=False))


def run_xval(plan, cfg, out, source, root):
    def run(cmd, label, check=True, stdout_file=None):
        t0 = time.monotonic(); r = subprocess.run(cmd, capture_output=True, text=True)
        (out/(label + '.stdout')).write_text(r.stdout); (out/(label + '.stderr')).write_text(r.stderr)
        (out/(label + '.command.json')).write_text(json.dumps(dict(command=cmd, returncode=r.returncode, elapsed_seconds=time.monotonic() - t0), indent=2) + '\n')
        if check and r.returncode:
            raise RuntimeError(label + ' failed: ' + r.stderr[-500:])
        return r
    cuda = cfg['backend'] == 'cuda'
    compiler = shutil.which('nvcc' if cuda else 'hipcc')
    if not compiler:
        raise RuntimeError('Native compiler unavailable')
    run([compiler, '--version'], 'compiler')
    binary = out/'bw_events'; cmd = [compiler, '-O3', '-std=c++17', str(source), '-o', str(binary)]
    if cuda and Path('/usr/bin/g++-11').exists():
        cmd += ['-ccbin', '/usr/bin/g++-11']
    run(cmd, 'compile')
    if cuda:
        run(['nvidia-smi', '--query-gpu=name,pci.bus_id,pcie.link.gen.current,pcie.link.width.current,clocks.sm,temperature.gpu', '--format=csv'], 'gpu-before', check=False)
    else:
        run(['rocm-smi', '--showproductname', '--showbus', '--showtemp'], 'gpu-before', check=False)
    allowed = sorted(os.sched_getaffinity(0)); os.sched_setaffinity(0, {allowed[0]})
    run([str(binary), str(plan['iterations']), str(plan['repetitions'])], 'xval')
    csv_path = out/'xval.csv'; csv_path.write_text((out/'xval.stdout').read_text())
    rows = list(csv.DictReader(csv_path.open()))
    expected = 2 * 2 * 10 * plan['repetitions']
    if len(rows) != expected or any(r['check'] != 'OK' or float(r['gbps']) <= 0 for r in rows):
        raise ValueError('xval output invalid: %d rows' % len(rows))
    result = dict(rows=len(rows), csv=str(csv_path.relative_to(root)), csv_sha256=sha(csv_path), binary_sha256=sha(binary),
                  cpu_bound=allowed[0], cpu_allowed_before=allowed, status='CROSSVALIDATION_COMPLETE', index=int(os.environ['SLURM_ARRAY_TASK_ID']),
                  node=os.uname().nodename, job_id=os.environ['SLURM_JOB_ID'])
    (out/'result.json').write_text(json.dumps(result, indent=2) + '\n')
    return {k: result[k] for k in ('rows', 'csv', 'csv_sha256', 'binary_sha256', 'cpu_bound')}


if __name__ == '__main__':
    main()
