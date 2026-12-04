#!/usr/bin/env python3
"""Verifica um pacote extraído da entrega da Etapa 2 usando só a biblioteca padrão.

Confere todos os SHA256 de bundle-checksums.sha256; a apresentação apontada em historico/PROJETO.json
(hash, 10 slides, tempo das notas); recalcula, a partir de condicoes.csv e mediana-condicoes.csv
da campanha formal, as condições na meta por host e compara com resumo.json e mediana-resumo.json;
confere os dados da figura de enlace contra condicoes.csv; o registro formal (442 jobs completos,
cada um com SHA256 de pacote); e os totais no caderno literário renderizado.
Uso: verificar_pacote_etapa2.py --root <pacote extraído> --out <diretório de saída>
"""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import re
import zipfile

FORMAL = 'manuscript/etapa3-formal/analise-final-20261030T0200Z'


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def main():
    a = argparse.ArgumentParser(description=__doc__); a.add_argument('--root', type=Path, required=True)
    a.add_argument('--out', type=Path, required=True); a = a.parse_args()
    root = a.root.resolve(); checks = {}
    lines = (root/'bundle-checksums.sha256').read_text().splitlines()
    bad = [l.split('  ', 1)[1] for l in lines if sha(root/l.split('  ', 1)[1]) != l.split('  ', 1)[0]]
    checks['checksums'] = dict(files=len(lines), mismatches=bad)
    proj = json.loads((root/'historico/PROJETO.json').read_text()); deck = root/proj['presentation']['path']
    z = zipfile.ZipFile(deck)
    slides = re.findall(r'<p:sldId ', z.read('ppt/presentation.xml').decode())
    secs = sum(int(re.search(r'TEMPO SUGERIDO: (\d+)s', z.read(f'ppt/notesSlides/notesSlide{i}.xml').decode()).group(1)) for i in range(1, 11))
    checks['presentation'] = dict(path=proj['presentation']['path'], sha256_ok=sha(deck) == proj['presentation']['sha256'],
                                  zip_ok=z.testzip() is None, slides=len(slides), seconds=secs)
    cond = list(csv.DictReader(open(root/FORMAL/'condicoes.csv'))); med = list(csv.DictReader(open(root/FORMAL/'mediana-condicoes.csv')))
    mean = {d['node']: d['conditions_meeting_target'] for d in json.loads((root/FORMAL/'resumo.json').read_text())['platforms'] if 'J_needed_worst' in d}
    medr = {d['node']: d['meta_mediana'] for d in json.loads((root/FORMAL/'mediana-resumo.json').read_text())}
    calc_mean = {n: sum(float(r['h_rel']) <= 0.05 for r in cond if r['node'] == n) for n in mean}
    calc_med = {n: sum(float(r['h_rel_median']) <= 0.05 for r in med if r['node'] == n) for n in medr}
    checks['formal_targets'] = dict(mean_total=sum(calc_mean.values()), median_total=sum(calc_med.values()), cells=len(cond),
                                    mean_matches_summary=calc_mean == mean, median_matches_summary=calc_med == medr)
    sat = {(r['node'], r['memory'], r['direction']): 268435456 / (float(r['mean_ms']) * 1e6) for r in cond if r['bytes'] == '268435456' and r['k'] == '1'}
    fig = list(csv.DictReader(open(root/'presentation/etapa2/figuras/enlace-banda-hosts.csv')))
    checks['figure_link_data'] = dict(rows=len(fig), max_abs_diff_gbps=max(abs(float(r['gbps']) - sat[(r['node'], r['memory'], r['direction'])]) for r in fig))
    reg = [json.loads(l) for l in (root/FORMAL/'registro-formal.jsonl').read_text().splitlines()]
    checks['formal_registry'] = dict(jobs=len(reg), complete=sum(e['status'] == 'COMPLETO' for e in reg),
                                     with_archive_sha256=sum(bool(e.get('archive_sha256')) for e in reg))
    page = (root/'manuscript/etapa3-formal/caderno/caderno-etapa3-formal.html').read_text()
    checks['notebook'] = dict(states_totals=f"{checks['formal_targets']['mean_total']} de 1760" in re.sub(r'<[^>]+>', '', page))
    ok = (not bad and checks['presentation']['sha256_ok'] and checks['presentation']['zip_ok'] and checks['presentation']['slides'] == 10
          and checks['formal_targets']['mean_matches_summary'] and checks['formal_targets']['median_matches_summary']
          and checks['figure_link_data']['max_abs_diff_gbps'] < 1e-3 and checks['formal_registry']['complete'] == checks['formal_registry']['jobs'] == 442
          and checks['notebook']['states_totals'])
    result = dict(status='PASS' if ok else 'FAIL', scope='Verificação do pacote extraído com biblioteca padrão; '
                  'a reprodução a partir dos brutos por job está no pacote de dados (scripts/reproduzir_formal_de_brutos.py)', checks=checks)
    a.out.mkdir(parents=True, exist_ok=True); (a.out/'validation.json').write_text(json.dumps(result, indent=2, ensure_ascii=False) + '\n')
    print(json.dumps(result, ensure_ascii=False))
    raise SystemExit(0 if ok else 1)


if __name__ == '__main__':
    main()
