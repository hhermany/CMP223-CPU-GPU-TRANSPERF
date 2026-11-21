#!/usr/bin/env python3
"""Contrato técnico dos derivados da E3. Não aprova distribuição, independência ou conclusão."""
import csv
import json
from pathlib import Path
import sys

out = Path(sys.argv[1])
meta = json.loads((out/'resumo-execucao.json').read_text())
assert meta['input_rows'] == 2121600 and meta['jobs'] == 442
assert meta['job_condition_rows'] == 70720 and meta['conditions'] == 1760
assert meta['host_contrasts'] == 8800
assert meta['paired_memory'] == 880 and meta['paired_k'] == 1320 and meta['paired_direction'] == 880
assert meta['removed_points'] == 0 and meta['technical_rejections'] == 0
assert meta['distribution_review'] == 'REQUIRED_HUMAN_REVIEW_NOT_AUTOMATICALLY_APPROVED'
expected = {'sumarios-e-ranking-descritivo.csv': 1760, 'diagnosticos-todas-1760-condicoes.csv': 1760,
            'memoria-diferencas-bloqueadas.csv': 880, 'fracionamento-diferencas-bloqueadas.csv': 1320,
            'direcao-diferencas-bloqueadas.csv': 880, 'hosts-contrastes-welch.csv': 8800,
            'hardware-ordem-e-controles.csv': 11}
for f, count in expected.items():
    with open(out/f) as stream:
        assert sum(1 for _ in csv.DictReader(stream)) == count, f
for name in ['tempos-absolutos-pequenas', 'tempos-absolutos-grandes', 'boxplots-jobs-pequenas', 'boxplots-jobs-grandes', 'blocking-memoria']:
    for extension in ('.png', '.pdf'):
        assert (out/(name+extension)).stat().st_size > 1000
assert (out/'diagnosticos-por-host.pdf').stat().st_size > 1000
assert (out/'qq-medias-de-job.pdf').stat().st_size > 1000
assert (out/'histogramas-sensibilidade-zoom.pdf').stat().st_size > 1000
assert (out/'caderno-etapa3-revisao.html').stat().st_size > 1000
html = (out/'caderno-etapa3-revisao.html').read_text()
assert html.count('data:image/png;base64,') >= 4, 'HTML sem figuras incorporadas'
if meta['atlas']:
    assert (out/'atlas-distribuicoes-160-condicoes.pdf').stat().st_size > 1000
print('TECHNICAL_OUTPUT_PASS; revisar graficos, distribuicoes e conclusoes antes de integrar ao relatorio')
