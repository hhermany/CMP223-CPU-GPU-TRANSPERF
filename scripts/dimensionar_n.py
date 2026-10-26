#!/usr/bin/env python3
"""Projeção exploratória da Eq. 2 da Etapa 1 sobre latência de UM piloto.

Requer CSV, manifest, stderr e fonte arquivados na mesma campanha. O auditor
confere o fatorial e a validade técnica antes de calcular. A projeção usa o
n observado e não decide J/jobs, independência nem aprovação formal.
"""
import argparse
import json
from pathlib import Path
from auditar_continuidade import audit_campaign, T975

def analyze(path):
 parent=path.parent
 manifest=json.loads((parent/'manifest.json').read_text())
 n=manifest['parameters']['repetitions']
 if n not in T975:
  raise ValueError(f'n={n} não tem quantil t auditado neste utilitário. Usar qt(0.975,n-1) no fluxo R e registrar a versão; não reutilizar df=9.')
 sources=list(parent.glob('benchmark_source.*'))
 if len(sources)!=1:raise ValueError('Exige exatamente uma fonte de benchmark arquivada')
 record,rows=audit_campaign(parent.name.removeprefix('0-'),path.read_bytes(),
  (parent/'manifest.json').read_bytes(),(parent/'benchmark.stderr').read_bytes(),
  sources[0].read_bytes(),[str(path)])
 if record['technical_errors']:raise ValueError('Validação técnica falhou: '+','.join(record['technical_errors']))
 worst=max(rows,key=lambda r:r['stage1_conditional_n_projection'])
 return dict(status='EXPLORATORY_IID_PROJECTION_NOT_APPROVED',formal_authorized=False,
  response='elapsed_ms',projection_unit='observations_per_condition_NOT_JOBS',
  pilot_n=n,degrees_of_freedom=n-1,t_critical_975=T975[n],
  confidence_level=.95,target_relative_halfwidth=.05,
  automatic_margin=None,planned_formal_jobs=None,
  campaign_audit=record,resultados=rows,pior_caso=worst,
  max_conditional_observations_projection=worst['stage1_conditional_n_projection'],
  assumptions='Independência e distribuição adequada das unidades amostrais; não demonstradas pelo PASS técnico. Projetar jobs exige definir N, estimando e variância entre jobs.')

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--piloto-csv',type=Path,required=True)
 p.add_argument('--output',type=Path);p.add_argument('--margem-pct',type=float,default=None,help='Opção legada; margem não nula é recusada para evitar decisão automática.')
 a=p.parse_args()
 if a.margem_pct not in (None,0):p.error('Margem automática de 20% foi retirada; registrar sensibilidade e justificativa no planejamento R.')
 try:result=analyze(a.piloto_csv)
 except (ValueError,KeyError,OSError) as e:p.exit(2,str(e)+'\n')
 if a.output:
  a.output.parent.mkdir(parents=True,exist_ok=True)
  a.output.write_text(json.dumps(result,ensure_ascii=False,indent=2,allow_nan=False)+'\n')
 print(json.dumps({k:result[k] for k in ['status','response','projection_unit','pilot_n','degrees_of_freedom','t_critical_975','max_conditional_observations_projection','planned_formal_jobs','formal_authorized']},indent=2,ensure_ascii=False))

if __name__=='__main__':main()
