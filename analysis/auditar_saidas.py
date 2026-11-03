#!/usr/bin/env python3
"""Auditoria das saídas e erros de todas as campanhas e diagnósticos versionados em dados/.

Por campanha: jobs no registro por status; medições lidas dos pacotes (transfer.csv) com operation_status != OK ou
integrity_status != PASS; .err não vazios nos logs versionados. Por diagnóstico: execuções com status != 0 (fora de invalido/, as tentativas declaradas
como desvio) e .err não vazios. Listas ordenadas, para o resultado não depender da ordem do sistema de arquivos. Grava manuscript/etapa3-formal/auditoria-saidas.json. Uso: python3 analysis/auditar_saidas.py
"""
import csv, io, json, tarfile
from collections import Counter
from pathlib import Path

D = Path('dados'); res = {'campanhas': {}, 'diagnosticos': {}}
for c in sorted((D/'campanhas').iterdir()):
    regs = list(c.glob('registro*.jsonl'))
    if not regs:
        continue
    st = Counter(json.loads(l)['status'] for r in regs for l in open(r) if l.strip())
    med = ruins = 0; exemplos = []
    for a in sorted((c/'archives').rglob('*.tar.gz')):
        with tarfile.open(a) as t:
            for m in t.getmembers():
                if m.isfile() and m.name.endswith('transfer.csv'):
                    for r in csv.DictReader(io.StringIO(t.extractfile(m).read().decode())):
                        med += 1
                        if r.get('operation_status', 'OK') != 'OK' or r.get('integrity_status', 'PASS') != 'PASS':
                            ruins += 1; exemplos.append((a.name, r.get('operation_status'), r.get('integrity_status')))
    errs = sorted(str(p.relative_to(c)) for p in c.rglob('*.err') if p.stat().st_size > 0)
    res['campanhas'][c.name] = dict(jobs=dict(st), medicoes=med, medicoes_com_falha=ruins, exemplos_falha=exemplos[:3], err_nao_vazios=errs)
for d in sorted((D/'diagnosticos').iterdir()):
    ex = [l.strip() for p in sorted(d.rglob('execucoes.txt')) if 'invalido' not in str(p) for l in open(p) if l.strip()]
    falhas = [l for l in ex if 'status=0' not in l]
    errs = sorted(str(p.relative_to(d)) for p in d.rglob('*.err') if p.stat().st_size > 0 and 'invalido' not in str(p))
    ruins = 0; med = 0
    for p in d.rglob('transfer*.csv'):
        if 'invalido' in str(p):
            continue
        for r in csv.DictReader(open(p)):
            med += 1; ruins += r.get('operation_status', 'OK') != 'OK' or r.get('integrity_status', 'PASS') != 'PASS'
    res['diagnosticos'][d.name] = dict(execucoes=len(ex), execucoes_com_falha=falhas, medicoes=med, medicoes_com_falha=ruins, err_nao_vazios=errs)
Path('manuscript/etapa3-formal/auditoria-saidas.json').write_text(json.dumps(res, indent=1, ensure_ascii=False) + '\n')
for k, v in res['campanhas'].items():
    print(f"{k:40s} jobs={v['jobs']} medições={v['medicoes']} falhas={v['medicoes_com_falha']} err={len(v['err_nao_vazios'])}")
for k, v in res['diagnosticos'].items():
    print(f"{k:40s} execuções={v['execucoes']} com_falha={v['execucoes_com_falha']} medições={v['medicoes']} falhas={v['medicoes_com_falha']} err={v['err_nao_vazios']}")
