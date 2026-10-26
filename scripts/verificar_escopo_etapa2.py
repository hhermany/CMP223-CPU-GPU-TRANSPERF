#!/usr/bin/env python3
"""Confere o escopo completo contra o PPTX/PDF entregues, sem acessar o cluster.

Não é validador de um job individual. --proposta recebe uma proposta de
cobertura global com coverage_platforms, não o plano de uma alocação Slurm.
"""
import argparse
import hashlib
import json
from pathlib import Path
import xml.etree.ElementTree as ET
from zipfile import ZipFile

def validate(scope, repo, proposal=None):
 errors=[]
 for source in scope['canonical_sources']:
  p=repo/source['path']
  if not p.is_file() or hashlib.sha256(p.read_bytes()).hexdigest()!=source['sha256']:
   errors.append('Artefato canônico ausente ou diferente: '+source['path'])
 ppt=repo/'presentation/etapa1/CMP223-Etapa1-PPT.pptx'
 if errors:return errors
 with ZipFile(ppt) as z:
  texts={str(e.text).strip().lower() for e in ET.fromstring(z.read('ppt/slides/slide4.xml')).iter('{http://schemas.openxmlformats.org/drawingml/2006/main}t')}
 platforms=scope['platforms'];aliases={p['stage1_name'] for p in platforms}
 # A lista abaixo é um índice das onze linhas da tabela entregue, cuja
 # identidade de bytes já foi conferida. Modelos repetidos não removem linhas.
 promised={'beagle','saude','cidia','poti','tupi','grace','lunaris','sirius','hype5','draco','blaise'}
 if not promised<=texts:errors.append('A tabela da Etapa 1 não corresponde ao índice auditado')
 if aliases!=promised or len(platforms)!=len(promised):errors.append('Escopo deve preservar as onze plataformas da Etapa 1')
 if any(p.get('required') is not True for p in platforms):errors.append('Plataforma obrigatória marcada como excluída')
 if len({p['target_node'] for p in platforms})!=11:errors.append('Mapeamento de nós duplicado ou incompleto')
 if proposal is not None:
  offered=set(proposal.get('coverage_platforms',[]));required={p['target_node'] for p in platforms}
  if offered!=required:errors.append('Cobertura global divergente; faltam='+','.join(sorted(required-offered))+'; extras='+','.join(sorted(offered-required)))
 return errors

def main():
 ap=argparse.ArgumentParser(description=__doc__)
 ap.add_argument('--repo',type=Path,required=True);ap.add_argument('--escopo',type=Path,required=True)
 ap.add_argument('--proposta',type=Path);a=ap.parse_args()
 scope=json.loads(a.escopo.read_text());proposal=json.loads(a.proposta.read_text()) if a.proposta else None
 errors=validate(scope,a.repo,proposal)
 print(json.dumps(dict(status='FAIL' if errors else 'PASS',errors=errors,formal_authorized=False),ensure_ascii=False,indent=2))
 raise SystemExit(bool(errors))

if __name__=='__main__':main()
