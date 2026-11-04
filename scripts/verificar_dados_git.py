#!/usr/bin/env python3
"""Confere a integridade dos dados versionados. Em dados/campanhas: para cada campanha, cada entrada do
registro aponta para um pacote presente, cujo SHA256 confere com o registro e com o arquivo .sha256 irmão (a falta
do irmão é contada como aviso); nenhum pacote fica sem entrada no registro. Em dados/diagnosticos: cada arquivo
listado no SHA256SUMS do estudo confere. Diretórios de dados sem registro nem SHA256SUMS são listados como aviso.
Grava dados/VERIFICACAO.json e sai com código 1 se algo falhar.
Uso: python3 scripts/verificar_dados_git.py [raiz do repositório]
"""
import hashlib
import json
from pathlib import Path
import sys

raiz = Path(sys.argv[1] if len(sys.argv) > 1 else '.').resolve()
base = raiz/'dados'/'campanhas'
res, ok = {}, True
for c in sorted(p for p in base.iterdir() if p.is_dir() and (p/'CAMPANHA.json').exists()):
    camp = json.loads((c/'CAMPANHA.json').read_text())
    reg = [json.loads(l) for l in (c/camp['registry']).read_text().splitlines() if l.strip()]
    problemas, avisos, status = [], [], {}
    citados = set()
    for e in reg:
        status[e['status']] = status.get(e['status'], 0) + 1
        if not e.get('archive'):
            problemas.append('sem pacote: ' + str(e.get('slurm_job_id'))); continue
        a = c/e['archive']; citados.add(a.resolve())
        if not a.exists():
            problemas.append('ausente: ' + e['archive']); continue
        h = hashlib.sha256(a.read_bytes()).hexdigest()
        if h != e['archive_sha256']:
            problemas.append('SHA256 diverge do registro: ' + e['archive'])
        irmao = a.with_name(a.name + '.sha256')
        if not irmao.exists():
            avisos.append('sem .sha256 irmão: ' + e['archive'])
        elif irmao.read_text().split()[0] != h:
            problemas.append('SHA256 diverge do .sha256: ' + e['archive'])
    soltos = [str(p.relative_to(c)) for p in (c/'archives').glob('*/*.tar.gz') if p.resolve() not in citados]
    res[c.name] = dict(registro=len(reg), status=status, pacotes=len(list((c/'archives').glob('*/*.tar.gz'))),
                       pacotes_sem_registro=soltos, problemas=problemas, avisos=avisos)
    ok &= not problemas
sem_verificacao = []
diag = {}
soltas = [p for p in base.iterdir() if p.is_dir() and not (p/'CAMPANHA.json').exists()]
for d in sorted(soltas + [p for p in (raiz/'dados'/'diagnosticos').iterdir() if p.is_dir()]):
    soma = d/'SHA256SUMS'
    if not soma.exists():
        sem_verificacao.append(str(d.relative_to(raiz/'dados'))); continue
    linhas = [l.split(None, 1) for l in soma.read_text().splitlines() if l.strip()]
    prob = [n.strip() for h, n in linhas
            if not (d/n.strip()).is_file() or hashlib.sha256((d/n.strip()).read_bytes()).hexdigest() != h]
    diag[str(d.relative_to(raiz/'dados'))] = dict(arquivos=len(linhas), problemas=prob); ok &= not prob
(raiz/'dados'/'VERIFICACAO.json').write_text(json.dumps(dict(ok=ok, campanhas=res, diagnosticos=diag, sem_verificacao=sorted(sem_verificacao)), indent=1, ensure_ascii=False) + '\n')
for k, v in res.items():
    print(f"{k:34} registro={v['registro']:4} pacotes={v['pacotes']:4} sem_registro={len(v['pacotes_sem_registro']):3} problemas={len(v['problemas'])} avisos={len(v['avisos'])} {v['status']}")
for k, v in diag.items():
    print(f"{k:34} arquivos={v['arquivos']:4} problemas={len(v['problemas'])}")
if sem_verificacao:
    print('aviso: sem registro nem SHA256SUMS: ' + ', '.join(sorted(sem_verificacao)))
print('OK' if ok else 'FALHA')
sys.exit(0 if ok else 1)
