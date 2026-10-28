#!/usr/bin/env python3
"""Registra e empacota, depois do fato, um job encerrado por tempo antes do tratamento de SIGTERM.

Usa sacct para o fim e o estado; não altera os dados medidos, só acrescenta IDENTIFICACAO.json final.
Uso: registrar_tempo_esgotado.py <snapshot> <diretório do job>
"""
from datetime import datetime, timezone
import json
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from rastreio_piloto_v3 import archive_and_register, write_identification  # noqa: E402


def main(root, directory):
    root, out = Path(root).resolve(), Path(directory).resolve()
    ident = json.loads((out/'IDENTIFICACAO.json').read_text())
    if ident['status'] != 'EM_EXECUCAO':
        raise SystemExit('Job já tem status final: ' + ident['status'])
    job = ident['slurm_job_id'] + '_' + str(ident['index'])
    state, end = subprocess.check_output(['sacct', '-j', job, '-X', '-n', '-P', '-o', 'State,End'], text=True).split('\n')[0].split('|')
    if not state.startswith('TIMEOUT'):
        raise SystemExit('sacct não indica TIMEOUT: ' + state)
    files = list((out/'campaigns').glob('*/transfer.csv'))
    rows = sum(1 for _ in files[0].open()) - 1 if len(files) == 1 else 0
    finished = datetime.fromisoformat(end).astimezone(timezone.utc)
    ident.update(status='TEMPO_ESGOTADO', error='Encerrado pelo Slurm no limite de tempo (sacct ' + state + ')',
                 finished_utc=finished.isoformat(), rows_partial=rows,
                 registered_after_the_fact=datetime.now(timezone.utc).isoformat(),
                 note='Job anterior ao tratamento de SIGTERM no worker; dados medidos preservados sem alteração')
    write_identification(out, ident)
    plan = json.loads((root/json.loads((root/'CAMPANHA.json').read_text())['plan']).read_text())
    print(json.dumps(archive_and_register(root, out, ident, plan.get('registry', 'registro-p20.jsonl')), ensure_ascii=False))


if __name__ == '__main__':
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    main(*sys.argv[1:])
