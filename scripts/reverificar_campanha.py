#!/usr/bin/env python3
"""Refaz, a partir dos dados guardados, a decisão de verificação de cada job de uma campanha e compara com a decisão
que o próprio job gravou (result.json / verificacao.json).

Serve para provar que a aprovação ou reprovação de um job é reproduzível: qualquer pessoa, com o snapshot da
campanha e este script, chega à mesma decisão, sem IA e sem olhar gráfico. Usa o mesmo código que rodou no job
(scripts/verificar_medidas.py do snapshot) e a mesma referência (jobs anteriores do host, por índice).

Uso: python3 scripts/reverificar_campanha.py <raiz-do-snapshot> [--saida reverificacao.csv]
Sai com código 1 se alguma decisão refeita diferir da gravada.
"""
import argparse
import csv
import json
import sys
from pathlib import Path

CAMPOS = ('reprovado', 'R1', 'R2', 'R1_frac', 'R2_frac', 'R2_anteriores')


def anteriores(root, node, index):
    """Mesma regra do worker (executar_piloto_v3.anteriores): jobs completos do host com índice menor."""
    out = []
    for f in (root / 'results' / node).glob('*/result.json'):
        r = json.loads(f.read_text())
        if r['index'] < index:
            out.append((r['index'], root / r['csv']))
    return [c for _, c in sorted(out)]


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('root', type=Path)
    p.add_argument('--saida', type=Path)
    a = p.parse_args()
    root = a.root.resolve()
    sys.path.insert(0, str(root / 'scripts'))  # o verificador do snapshot, o mesmo que rodou nos jobs
    from verificar_medidas import verificar, VERSAO
    linhas, difs = [], 0
    for f in sorted(root.glob('results/*/*/result.json')):
        r = json.loads(f.read_text())
        gravada = r.get('verificacao')
        if not gravada:
            continue
        v = verificar(root / r['csv'], anteriores(root, r['node'], r['index']))
        iguais = all((round(v[k], 9) if isinstance(v[k], float) else v[k]) ==
                     (round(gravada[k], 9) if isinstance(gravada.get(k), float) else gravada.get(k)) for k in CAMPOS)
        difs += not iguais
        linhas.append(dict(host=r['node'], indice=r['index'], job=r['job_id'], gravada_reprovado=gravada['reprovado'],
                           refeita_reprovado=v['reprovado'], R1_frac=round(v['R1_frac'], 4),
                           R2_frac=None if v['R2_frac'] is None else round(v['R2_frac'], 4),
                           R2_anteriores=v['R2_anteriores'], igual=iguais))
    if a.saida:
        with open(a.saida, 'w', newline='') as h:
            w = csv.DictWriter(h, fieldnames=list(linhas[0]) if linhas else ['host']); w.writeheader(); w.writerows(linhas)
    rep = sum(x['refeita_reprovado'] for x in linhas)
    print(f'verificador {VERSAO}: {len(linhas)} jobs refeitos, {rep} reprovados, {difs} decisões diferentes da gravada')
    for x in linhas:
        if not x['igual']:
            print('DIFERENTE', json.dumps(x, ensure_ascii=False))
    print('REVERIFICACAO_OK' if not difs and linhas else 'REVERIFICACAO_FALHOU')
    sys.exit(0 if not difs and linhas else 1)


if __name__ == '__main__':
    main()
