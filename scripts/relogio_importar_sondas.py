#!/usr/bin/env python3
"""Importa para dados/diagnosticos/relogio-20261202/ a sonda do relógio que rodou nos jobs das campanhas de outubro
(campaigns/pcad-<host>-job<ID>_<início>/clock-probe.stdout; mesmo programa, benchmark/clock_resolution.cpp, no próprio
nó). Usada só para os hosts sem medida própria de 02/12; entrega-e3/R/relogio.R descarta a sonda antiga de um host assim
que a medida nova dele existir. Não altera os arquivos de origem. Uso: python3 scripts/relogio_importar_sondas.py"""
import re
from pathlib import Path

dest = Path('dados/diagnosticos/relogio-20261202'); dest.mkdir(parents=True, exist_ok=True)
for f in sorted(Path('campaigns').glob('pcad-*-job*/clock-probe.stdout')):
    m = re.match(r'pcad-(\w+)-job(\d+)_(\d{8}T\d{6}Z)', f.parent.name)
    linha = f.read_text().strip().splitlines()[0]
    host, job, utc = m.group(1), m.group(2), m.group(3)
    out = dest / f'{host}-{job}-sonda-campanha.txt'
    out.write_text(f'host={host} job={job} utc={utc} commit=campanha clocksource=nao_registrado cxx=nao_registrado '
                   f'fonte={f}\nrodada=1 {linha}\n')
    print('importado', out)
