import csv,datetime,hashlib,json,os,shutil,sys,tarfile
from pathlib import Path
from fluxo_etapa2 import pack,run,sha
assert os.getenv('SLURM_JOB_ID') and len(sys.argv)==2
root=Path.cwd(); index=Path(sys.argv[1]);records=json.loads(index.read_text())
assert records and len({r['node'] for r in records})==len(records)
out=root/'runs'/('review-coverage-'+datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ'))
out.mkdir(); (out/'inputs').mkdir();(out/'logs').mkdir();shutil.copy(index,out/'index.json');shutil.copy(__file__,out/'revisar_cobertura.py')
results=[]
for r in records:
    folder=root/r['run']; archive=folder.with_suffix('.tar.gz')
    assert sha(archive)==Path(str(archive)+'.sha256').read_text().split()[0]
    with tarfile.open(archive) as t:
        lines=t.extractfile(folder.name+'/package-checksums.sha256').read().decode().splitlines()
        for line in lines:
            digest,rel=line.split('  ',1)
            assert hashlib.sha256(t.extractfile(folder.name+'/'+rel).read()).hexdigest()==digest,rel
    state=json.loads((folder/'status.json').read_text());assert state['status']=='ANALYSIS_COMPLETE_REVIEW_PENDING'
    c=folder/state['campaigns'][0];dest=out/'inputs'/c.name;shutil.copytree(c,dest)
    run([sys.executable,str(root/'scripts/validar_campanha.py'),str(dest)],out/'logs','validate-'+r['node'])
    m=json.loads((dest/'manifest.json').read_text());assert m['hostname']==r['node']
    assert m['parameters']['repetitions']==10
    with (dest/'transfer.csv').open() as f:data=list(csv.DictReader(f))
    assert len(data)==1600
    results.append(dict(node=r['node'],run=r['run'],rows=len(data),conditions=160,repetitions=10,
        GPU=';'.join(sorted({z['gpu_name'] for z in data})),PCI_bus=';'.join(sorted({z['pci_bus_id'] for z in data})),
        archive_sha256=sha(archive),verified_files=len(lines),scientific_status='first pilot; not formal sizing'))
with (out/'verified-campaigns.csv').open('w') as f:
    w=csv.DictWriter(f,fieldnames=results[0]);w.writeheader();w.writerows(results)
(out/'status.json').write_text(json.dumps({'status':'FULL_FACTORIAL_PILOTS_VERIFIED','rows':1600*len(records),'platforms':len(records),'formal':False},indent=2))
pack(out); print('REVIEW',out,flush=True)
