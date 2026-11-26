#!/usr/bin/env python3
"""Monta os dados brutos da campanha 3 no repositório, juntando os dois snapshots de execução.

A campanha 3 rodou em dois snapshots com o MESMO plano (workflow/campanha3-etapa3-20261122.json), as mesmas sementes
e a mesma regra de verificação: o principal (10 hosts) e o da grace2 (submetida depois, quando o pack R para ARM foi
corrigido; caderno de 22/11). Este script COPIA (não move nem apaga nada) os pacotes por job e os registros dos dois
para dados/campanhas/<nome>/, no mesmo formato da campanha de 28/10 (archives/<host>/*.tar.gz + registro-*.jsonl),
para que entrega-e3/construir.sbatch leia a campanha inteira de um só diretório.

Confere antes de gravar: (1) os dois snapshots usam o mesmo plano (sha256 de CAMPANHA.json→plan); (2) nenhum host
aparece nos dois; (3) o sha256 de cada pacote bate com o registrado pelo job (archive_sha256); (4) nenhum índice
repetido por host. Grava UNIAO.json com a origem de cada parte e SHA256SUMS de tudo.

Uso: python3 scripts/unir_campanha3.py --destino dados/campanhas/campanha3-20261122 <snapshot1> <snapshot2> ...
"""
import argparse
import hashlib
import json
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('--destino', type=Path, required=True)
    a.add_argument('snapshots', type=Path, nargs='+')
    args = a.parse_args()
    dst = args.destino
    if dst.exists():
        sys.exit(f'{dst} já existe: nada é sobrescrito')
    planos, hosts, partes, registros = set(), {}, [], []
    for s in args.snapshots:
        s = s.resolve()
        camp = json.loads((s / 'CAMPANHA.json').read_text())
        plano = s / camp['plan'] if (s / camp['plan']).exists() else Path(camp['plan'])
        planos.add(sha(plano))
        regs = sorted(s.glob('registro-*.jsonl'))
        if len(regs) != 1:
            sys.exit(f'{s}: esperado 1 registro-*.jsonl, achados {len(regs)}')
        linhas = [json.loads(l) for l in regs[0].read_text().splitlines() if l.strip()]
        for j in linhas:
            if j['node'] in hosts and hosts[j['node']] != s:
                sys.exit(f'host {j["node"]} aparece em dois snapshots')
            hosts[j['node']] = s
        registros.append((s, regs[0].name, linhas))
        partes.append(dict(snapshot=str(s), registro=regs[0].name, jobs=len(linhas),
                           hosts=sorted({j['node'] for j in linhas}), plano_sha256=sha(plano)))
    if len(planos) != 1:
        sys.exit(f'os snapshots usam planos diferentes: {planos}')
    nomes = {n for _, n, _ in registros}
    if len(nomes) != 1:
        sys.exit(f'nomes de registro diferentes: {nomes}')
    vistos = set()
    for s, _, linhas in registros:
        for j in linhas:
            chave = (j['node'], j['index'])
            if chave in vistos:
                sys.exit(f'índice repetido: {chave}')
            vistos.add(chave)
            if j.get('archive'):
                f = s / j['archive']
                if not f.exists():
                    sys.exit(f'pacote ausente: {f}')
                if j.get('archive_sha256') and sha(f) != j['archive_sha256']:
                    sys.exit(f'sha256 não confere: {f}')
    dst.mkdir(parents=True)
    with open(dst / nomes.pop(), 'w') as reg:
        for s, _, linhas in registros:
            for j in linhas:
                reg.write(json.dumps(j, ensure_ascii=False) + '\n')
                if j.get('archive'):
                    alvo = dst / j['archive']
                    alvo.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(s / j['archive'], alvo)
                    if (s / (j['archive'] + '.sha256')).exists():
                        shutil.copy2(s / (j['archive'] + '.sha256'), dst / (j['archive'] + '.sha256'))
    principal = args.snapshots[0].resolve()
    for f in ('CAMPANHA.json', 'source.json'):
        if (principal / f).exists():
            shutil.copy2(principal / f, dst / f)
    for s in args.snapshots:
        s = s.resolve()
        for f in ('hosts.json', 'source.json', 'submission.json'):
            if (s / f).exists():
                (dst / 'snapshots' / s.name).mkdir(parents=True, exist_ok=True)
                shutil.copy2(s / f, dst / 'snapshots' / s.name / f)
    (dst / 'UNIAO.json').write_text(json.dumps(dict(
        gerado_utc=datetime.now(timezone.utc).isoformat(), partes=partes,
        regra='mesmo plano, mesmas sementes e mesma verificação; grace2 em snapshot próprio (caderno, 22/11)'),
        indent=2, ensure_ascii=False) + '\n')
    arquivos = sorted(p for p in dst.rglob('*') if p.is_file() and p.name != 'SHA256SUMS')
    (dst / 'SHA256SUMS').write_text(''.join(f'{sha(p)}  {p.relative_to(dst)}\n' for p in arquivos))
    print(f'{len(vistos)} jobs de {len(hosts)} hosts copiados para {dst}')
    print('UNIAO_OK')


if __name__ == '__main__':
    main()
