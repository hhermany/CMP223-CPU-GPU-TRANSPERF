"""Reconstrói ambiente observado dos pilotos incluídos, sem inferir hardware ausente."""
import argparse,csv,json,re,shutil
from pathlib import Path
from fluxo_etapa2 import sha,save
from validar_campanha import validate
p=argparse.ArgumentParser();g=p.add_mutually_exclusive_group(required=True);g.add_argument('--base',type=Path);g.add_argument('--index',type=Path);p.add_argument('--out',type=Path,required=True);p.add_argument('--copy-inputs',action='store_true');p.add_argument('--manuscript',type=Path);p.add_argument('--expected-platforms',type=int);a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
paths=[]
if a.index:
 paths=[a.index.parent/x for x in json.loads(a.index.read_text())]
else:
 for name in ('20261017T203356Z-3fadc5b9','20261017T203356Z-52ca6c3f','20261017T212216Z-9b508cac'):
  folder=a.base/name;state=json.loads((folder/'status.json').read_text());paths.append(folder/state['campaigns'][0])
 paths+=sorted((a.base/'review-coverage-20261017T210939Z/inputs').iterdir())
if a.copy_inputs:
 copied=[]
 for c in paths:
  target=a.out/'inputs'/c.name;shutil.copytree(c,target);copied.append(target)
 paths=copied
 save(a.out/'source-index.json',[str(x.relative_to(a.out)) for x in paths])
records=[]
for c in paths:
 validate(c);m=json.loads((c/'manifest.json').read_text())
 with (c/'transfer.csv').open() as f:rows=list(csv.DictReader(f))
 identities={(r['gpu_name'],r['pci_bus_id'].lower()) for r in rows};assert len(identities)==1
 gpu,bus=identities.pop();cpu=c/'cpu_topology.txt';text=cpu.read_text() if cpu.exists() else ''
 def field(name):
  match=re.search(r'^'+re.escape(name)+r':\s*(.+)$',text,re.M);return match.group(1).strip() if match else 'indisponível'
 links=[x for x in m.get('pcie_confirmed',[]) if x.get('bus_id','').lower()==bus]
 link=links[0] if len(links)==1 else {}
 if a.expected_platforms is not None:
  from analisar_contexto_pcie import observed_link
  link=observed_link(c,m,bus)
 records.append({'node':m['hostname'],'campaign':m['campaign_id'],'cpu':field('Model name'),
   'gpu_reported':gpu,'gpu_bus_id':bus,'architecture':m.get('platform_visible',{}).get('architecture','indisponível'),
   'kernel':m.get('platform_visible',{}).get('kernel','indisponível'),
   'observed_link':str(link.get('current_link_speed','indisponível'))+' x'+str(link.get('current_link_width','?')),
   'numa_reported':field('NUMA node(s)'),
   'hashes':{'manifest':sha(c/'manifest.json'),'transfer':sha(c/'transfer.csv'),'cpu_topology':sha(cpu) if cpu.exists() else None}})
 if a.expected_platforms is not None:
  records[-1]['link_source']=link.get('source','indisponível')
  records[-1]['hashes']['pcie_query']=sha(c/'pcie_query.txt') if (c/'pcie_query.txt').exists() else None
assert records and len({r['node'] for r in records})==len(records)
status='OBSERVED_PILOTS_NOT_COMPLETE_ELEVEN_PLATFORM_COVERAGE'
if a.expected_platforms is not None:
 assert len(records)==a.expected_platforms
 if a.expected_platforms==11:
  assert {re.sub(r'\d+$','',r['node']) for r in records}=={'beagle','blaise','cidia','draco','grace','hype','lunaris','poti','saude','sirius','tupi'}
 status='OBSERVED_PILOT_TECHNICAL_COVERAGE_VERIFIED_NOT_PRECISION_APPROVAL'
save(a.out/'ambientes-provenance.json',{'status':status,'sources':records})
lines=['# Ambientes observados nos pilotos incluídos','',
 '| Nó físico | CPU reportada | GPU reportada pelo benchmark | BusID | Kernel | Link observado pós-bateria | NUMA visíveis |',
 '|---|---|---|---|---|---|---:|']
for r in records:lines.append('| '+' | '.join(str(r[k]).replace('|','/') for k in ('node','cpu','gpu_reported','gpu_bus_id','kernel','observed_link','numa_reported'))+' |')
lines+=['','Dados observados, não configuração presumida nem garantia de constância. GPU genérica permanece com o nome reportado; não completar o modelo por adivinhação. NUMA visíveis não prova posicionamento dos buffers; valor −1 no sysfs não significa nóNUMA válido. Esta tabela descreve somente os ambientes listados e, sozinha, não comprova cobertura uniforme dos nove modelos da Etapa 1. Manifesto, CPU topology e CSV são identificados por hash no JSON companheiro.','',
         'Um piloto selecionado por nó para descrição do ambiente; esta tabela não determina J nem converte partições em réplicas. Drivers/compiladores completos permanecem nos logs e inventários das campanhas; versões não extraídas aqui não são presumidas.']
(a.out/'AMBIENTES-PILOTOS.md').write_text('\n'.join(lines)+'\n')
if a.expected_platforms is not None:
 lines=[x.replace('Esta tabela descreve somente os ambientes listados e, sozinha, não comprova cobertura uniforme dos nove modelos da Etapa 1.',f'A tabela verificou {a.expected_platforms} configurações host incluídas; cobertura técnica não aprova precisão estatística nem campanha uniforme nos nove modelos.') for x in lines]
 (a.out/'AMBIENTES-PILOTOS.md').write_text('\n'.join(lines)+'\n')
print('\n'.join(lines))

if a.manuscript:
 text=a.manuscript.read_text();start='<!-- BEGIN OBSERVED ENVIRONMENTS -->';end='<!-- END OBSERVED ENVIRONMENTS -->'
 generated=start+'\n'+('\n'.join(lines).replace('# Ambientes observados nos pilotos incluídos','### Ambientes observados nos pilotos incluídos',1))+'\n'+end
 if start in text:
  first,rest=text.split(start,1);_,last=rest.split(end,1);text=first+generated+last
 else:text=text.replace('## 3. Desenho experimental e medição',generated+'\n\n## 3. Desenho experimental e medição')
 a.manuscript.write_text(text)
