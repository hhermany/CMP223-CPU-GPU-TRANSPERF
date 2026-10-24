"""Consolida somente versões diretamente registradas; mantém ausência explícita."""
import argparse,csv,hashlib,json,re
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--evidence',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.mkdir(parents=True,exist_ok=False)
records=[]
for rel in json.loads((a.evidence/'source-index.json').read_text()):
 c=a.evidence/rel;m=json.loads((c/'manifest.json').read_text());raw={}
 for name in ['gpu_identity.txt','nvcc_version.txt','hipcc_version.txt','nvidia_smi_version.txt','rocm_smi_version.txt','native-linked-libraries.txt']:
  f=c/name
  if f.is_file():raw[name]={'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'text':f.read_text(errors='replace')}
 cuda=raw.get('nvcc_version.txt',{}).get('text','');hip=raw.get('hipcc_version.txt',{}).get('text','');match=re.search(r'release\s+([0-9.]+)',cuda)
 hipmatch=re.search(r'HIP version:\s*([^\n]+)',hip)
 comp='nvcc '+match.group(1) if match else ('HIP '+hipmatch.group(1) if hipmatch else 'não registrado')
 driver='não extraído; ver logs brutos'
 ident=raw.get('gpu_identity.txt',{}).get('text','');rows=list(csv.reader(ident.splitlines()))
 queries=[x for x in m.get('commands',[]) if x.get('stdout_file')=='gpu_identity.txt' and x.get('returncode')==0 and any('driver_version' in v for v in x.get('command',[]))]
 def buskey(value):
  try:return tuple(int(x,16) for x in re.split('[:.]',value.strip().lower()))
  except ValueError:return None
 with (c/'transfer.csv').open() as f:identities={r['pci_bus_id'] for r in csv.DictReader(f)}
 assert len(identities)==1
 selected_bus=next(iter(identities));matched=[r for r in rows if len(r)>=4 and buskey(r[2])==buskey(selected_bus)]
 if queries and len(matched)==1:driver=matched[0][3].strip()
 records.append({'node':m['hostname'],'campaign':c.name,'compiler_observed':comp,'benchmark_bus_id':selected_bus,'nvidia_driver_observed':driver,'binary_sha256_recorded':m.get('native_binary',{}).get('sha256'),'ldd_recorded':any(x.get('stdout_file')=='native-linked-libraries.txt' and x.get('returncode')==0 for x in m.get('commands',[])),'source_files':raw})
(a.out/'software-provenance.json').write_text(json.dumps({'scope':'observed versions; not environment encapsulation','records':records},indent=2)+'\n')
lines=['# Software observado nos pilotos','', '| Nó | Compilador reportado | Driver NVIDIA reportado |','|---|---|---|']
for r in records:lines.append('| '+' | '.join(r[k].replace('|','/') for k in ['node','compiler_observed','nvidia_driver_observed'])+' |')
lines+=['','Hash nativo e ldd registrados: '+str(sum(bool(r["binary_sha256_recorded"]) and r["ldd_recorded"] for r in records))+'/'+str(len(records))+'. Não confundir manifesto com verificação independente do executável arquivado. O ldd não cobre bibliotecas carregadas via dlopen nem componentes estáticos.', '', 'Versão reportada não comprova uso de todas as bibliotecas daquele toolkit. Fontes textuais e hashes no JSON; não preencher versão ausente por nome de GPU ou partição. Ausência de driver NVIDIA em AMD não é falha do experimento. Runtime de análise Guix é separado do compilador/driver nativos da coleta.']
(a.out/'SOFTWARE-PILOTOS.md').write_text('\n'.join(lines)+'\n');print('\n'.join(lines))
