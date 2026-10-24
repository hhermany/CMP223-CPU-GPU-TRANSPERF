import csv,json,sys,shutil,datetime,hashlib,tarfile
from pathlib import Path
from fluxo_etapa2 import run,pack,sha
root=Path.cwd(); records=json.loads((root/'runs/expanded-pilot-index.json').read_text())
assert len(records)==6
out=root/'runs'/('review-models-'+datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ'))
out.mkdir(); logs=out/'logs'; logs.mkdir(); inputs=out/'inputs'; inputs.mkdir()
shutil.copy(root/'analysis/modelos-piloto.R',out/'modelos-piloto.R')
for source in ['scripts/analisar_modelos_piloto.py','scripts/fluxo_etapa2.py','scripts/validar_campanha.py']:
 shutil.copy(root/source,out/Path(source).name)
shutil.copy(root/'runs/expanded-pilot-index.json',out/'index.json')
rows=[]
for r in records:
 folder=root/r['run']; state=json.loads((folder/'status.json').read_text())
 if state['status']!='ANALYSIS_COMPLETE_REVIEW_PENDING': raise RuntimeError(str(folder))
 archive=folder.with_suffix('.tar.gz')
 if sha(archive)!=Path(str(archive)+'.sha256').read_text().split()[0]: raise ValueError('Hash externo inválido')
 with tarfile.open(archive) as t:
  for line in t.extractfile(folder.name+'/package-checksums.sha256').read().decode().splitlines():
   digest,rel=line.split('  ',1)
   if hashlib.sha256(t.extractfile(folder.name+'/'+rel).read()).hexdigest()!=digest: raise ValueError('Hash interno inválido: '+rel)
 campaign=folder/state['campaigns'][0]; copy=inputs/campaign.name
 shutil.copytree(campaign,copy)
 run([sys.executable,str(root/'scripts/validar_campanha.py'),str(copy)],logs,'validate-'+campaign.name)
 src=folder/'source/benchmark'/('gpu_transfer_benchmark.cu' if r['node']=='poti2' else 'gpu_transfer_benchmark_hip.cpp')
 if 'static void completion_sync()' not in src.read_text(): raise ValueError('Protocolo antigo')
 shutil.copy(src,copy/'measurement-source.txt')
 rows.append(dict(node=r['node'],block=r['block'],run=r['run'],campaign=str(copy.relative_to(out))))
with (out/'campaign-index.csv').open('w') as f:
 w=csv.DictWriter(f,fieldnames=rows[0]); w.writeheader(); w.writerows(rows)
run(['Rscript','--vanilla',str(out/'modelos-piloto.R'),str(out/'campaign-index.csv'),str(out/'analysis')],logs,'R-control')
(out/'status.json').write_text(json.dumps({'status':'EXPLORATORY_MODELS_COMPLETE_REVIEW_PENDING','inputs':6,'protocol':'completion-sync-v2','script_sha256':sha(out/'modelos-piloto.R')},indent=2))
pack(out); print('REVIEW',out)
