#!/usr/bin/env python3
"""Análise do diagnóstico de concorrência do Cidia (diagnosticos/cidia-concorrencia-20261104/PLANO.md).
Mediana das 10 rodadas por teste e as razões que as regras de decisão do plano usam.
Uso: python3 analysis/cidia_concorrencia.py <dir. com <host>-<job>/medidas.csv> [saída]
"""
import csv, json, statistics as st, sys
from pathlib import Path

ent = Path(sys.argv[1]); out = Path(sys.argv[2] if len(sys.argv) > 2 else 'manuscript/etapa3-formal/cidia-concorrencia'); out.mkdir(parents=True, exist_ok=True)
res = {}
for d in sorted(p for p in ent.iterdir() if p.is_dir() and (p/'medidas.csv').exists()):
    host = d.name.split('-')[0]; rows = list(csv.DictReader(open(d/'medidas.csv')))
    med = {}
    for r in rows:
        med.setdefault((r['teste'], r['gpu'], r['direcao']), []).append(float(r['GBps']))
    m = {f'{t}|{g}|{dr}': dict(mediana=round(st.median(v), 3), minimo=round(min(v), 3), maximo=round(max(v), 3), n=len(v)) for (t, g, dr), v in sorted(med.items())}
    err = (d/'execucao.err').read_text()
    R = dict(medianas=m, p2p_acesso_direto='p2p_acesso_direto=1' in err, integridade_ok='FAIL' not in err and err.count('PASS') >= 4)
    g = lambda k: m[k]['mediana'] if k in m else None
    sozinha = {dr: st.mean([x for x in (g(f'copia_{dr}_gpu0|0|{dr}'), g(f'copia_{dr}_gpu1|1|{dr}')) if x]) for dr in ('H2D', 'D2H')}
    R['copia_sozinha_media'] = {k: round(v, 3) for k, v in sozinha.items()}
    if g('simultanea_H2D_H2D|-1|agregado'):
        R['H1_razao_agregado_H2D'] = round(g('simultanea_H2D_H2D|-1|agregado') / sozinha['H2D'], 3)
        R['H1_razao_agregado_D2H'] = round(g('simultanea_D2H_D2H|-1|agregado') / sozinha['D2H'], 3)
        R['agregado_misto_GBps'] = g('simultanea_H2D_D2H|-1|agregado')
        R['p2p_GBps'] = [g('p2p_0para1|0|P2P_via_host') or g('p2p_0para1|0|P2P'), g('p2p_1para0|1|P2P_via_host') or g('p2p_1para0|1|P2P')]
    R['H3_razao_zc_le_sobre_copia_H2D'] = [round(g(f'zc_le_gpu{i}|{i}|H2D') / g(f'copia_H2D_gpu{i}|{i}|H2D'), 3) for i in (0, 1) if g(f'zc_le_gpu{i}|{i}|H2D')]
    R['razao_zc_escreve_sobre_copia_D2H'] = [round(g(f'zc_escreve_gpu{i}|{i}|D2H') / g(f'copia_D2H_gpu{i}|{i}|D2H'), 3) for i in (0, 1) if g(f'zc_escreve_gpu{i}|{i}|D2H')]
    res[d.name] = R
(out/'resultado.json').write_text(json.dumps(res, indent=1, ensure_ascii=False) + '\n')
for k, v in res.items():
    print('==', k); print({a: b for a, b in v.items() if a != 'medianas'})
    for a, b in v['medianas'].items(): print('  ', a, b)
