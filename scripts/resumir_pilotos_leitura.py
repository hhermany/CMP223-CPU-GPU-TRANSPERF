"""Tabela descritiva reproduzível de um job por plataforma; sem inferência entre jobs."""
import csv,json,sys
from pathlib import Path
from fluxo_etapa2 import sha,save
from validar_campanha import validate
base,output=map(Path,sys.argv[1:]);output.mkdir(parents=True,exist_ok=True);paths=[]
for name in ['20261017T203356Z-3fadc5b9','20261017T203356Z-52ca6c3f','20261017T212216Z-9b508cac']:
    d=base/name;s=json.loads((d/'status.json').read_text());paths.append(d/s['campaigns'][0])
paths+=sorted((base/'review-coverage-20261017T210939Z/inputs').iterdir());records=[]
for p in paths:
    validate(p);m=json.loads((p/'manifest.json').read_text())
    with (p/'transfer.csv').open() as f:rows=list(csv.DictReader(f))
    rec={'node':m['hostname'],'campaign_id':m['campaign_id'],'csv_sha256':sha(p/'transfer.csv'),'N':m['parameters']['repetitions'],'J':1}
    for direction in ['H2D','D2H']:
        for mem in ['pageable','pinned']:
            data=[r for r in rows if int(r['bytes'])==268435456 and int(r['k'])==1 and r['direction']==direction and r['host_memory']==mem]
            assert len(data)==rec['N'];rec[direction+'_'+mem]=sum(int(r['bytes']) for r in data)/(sum(float(r['elapsed_ms']) for r in data)*1e6)
    records.append(rec)
assert len(records)==7
save(output/'table-provenance.json',{'scope':'descriptive only,256MiB,K1;one selected job per platform;sumB/sumT;no confidence intervals or hardware causal ranking','sources':records})
text='| Nó | N | H2D pageable | H2D pinned | D2H pageable | D2H pinned |\n|---|---:|---:|---:|---:|---:|\n'
for r in records:text+='| '+r['node']+' | '+str(r['N'])+' | '+' | '.join(f'{r[k]:.3f}' for k in ['H2D_pageable','H2D_pinned','D2H_pageable','D2H_pinned'])+' |\n'
(output/'table.md').write_text(text+'\nGB/s decimais;256MiB,K=1,ΣB/ΣT;J=1 por linha. Evidência exploratória, sem IC ou ranking causal.\n')
