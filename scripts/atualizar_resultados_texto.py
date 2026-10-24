"""Anexa resultados gerados e figuras ao texto sem reescrever a discussão humana."""
import argparse,shutil,json,csv
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--analysis',type=Path,required=True);a=p.parse_args()
root=Path(__file__).resolve().parents[1];manuscript=root/'manuscript/etapa2-parcial.md';fig=root/'manuscript/figures';fig.mkdir(exist_ok=True)
status=json.loads((a.analysis/'status.json').read_text());assert status['status']=='EXPLORATORY_BETWEEN_JOBS_COMPLETE_REVIEW_PENDING'
for node in ('poti2','lunaris'):shutil.copy2(a.analysis/'analysis'/f'{node}-between-jobs.png',fig/f'{node}-between-jobs.png')
marker='<!-- BEGIN GENERATED PILOT RESULTS -->';s=manuscript.read_text().split(marker)[0].rstrip()
results=(a.analysis/'analysis/RESULTADOS-GERADOS.md').read_text().replace('# Resultados entre jobs — pilotos','## Apêndice: resultados reconstruídos entre jobs',1)
images='\n\n'.join(f'![Latência por job em {node}, pilotos K=1](figures/{node}-between-jobs.png)' for node in ('poti2','lunaris'))
cv=list(csv.DictReader((a.analysis/'analysis/whole-job-holdout.csv').open()))
model_lines=[]
for node in ('lunaris','poti2'):
 values={}
 for model in ('additive','interactions'):
  x=[float(r['median_absolute_relative_error'])*100 for r in cv if r['node']==node and r['model']==model]
  values[model]=f'{min(x):.2f}–{max(x):.2f}%'
 model_lines.append(f"{node}: interações {values['interactions']}; aditivo {values['additive']}")
extra='''

### Leitura dos modelos complementares

Erros relativos medianos nos jobs retidos: '''+'; '.join(model_lines)+'''. Comparar esses erros junto dos diagnósticos, sem seleção automática por significância. O alvo é log da média aritmética por job/condição, diferente da média do log de análises anteriores. O resultado sustenta examinar interações neste desenho; não valida pressupostos de independência, mecanismo causal ou generalização para outros nós. Não foram usados p-valores para escolher um resultado significativo.

As curvas dos jobs se sobrepõem em várias condições K=1, mas a escala logarítmica e a média por job podem ocultar mudanças dentro da execução. Por isso, devem ser lidas junto das sequências e distribuições, sem interpretar sobreposição visual como equivalência. A queda de latência em64KiB no lunaris é uma observação nos pilotos; sua causa não foi identificada.
'''
manuscript.write_text(s+'\n\n'+marker+'\n'+results+extra+'\n\n'+images+'\n<!-- END GENERATED PILOT RESULTS -->\n')
print(manuscript)
