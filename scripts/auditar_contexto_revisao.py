"""Resume snapshots arquivados; diferenças não são causas nem medições contínuas."""
import argparse,csv,json,re,hashlib
from pathlib import Path

def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def errors(x):
    if isinstance(x,dict):return int('error' in x)+sum(errors(v) for k,v in x.items() if k!='error')
    if isinstance(x,list):return sum(map(errors,x))
    return 0

def summarize(x):
    frequency=x.get('cpu_frequency',{});frequency=frequency if isinstance(frequency,dict) else {}
    numeric=[int(v['scaling_cur_freq']) for v in frequency.values() if isinstance(v,dict) and str(v.get('scaling_cur_freq','')).isdigit()]
    governors=sorted({v['scaling_governor'] for v in frequency.values() if isinstance(v,dict) and isinstance(v.get('scaling_governor'),str)})
    status=x.get('process_status','');status=status if isinstance(status,str) else ''
    allowed=re.search(r'^Mems_allowed_list:\s*(.+)$',status,re.M)
    temperatures=[]
    sensors=x.get('sensors',{});sensors=sensors if isinstance(sensors,dict) else {}
    for path,s in sensors.items():
        if not isinstance(s,dict):continue
        for field,v in s.get('temperatures',{}).items():
            temperatures.append(dict(sensor=s.get('name'),device=s.get('device'),path=path,field=field,**v))
    context={k:v for k,v in x.get('system_context',{}).items() if not k.startswith('/proc/') or k.startswith('/proc/sys/')}
    return dict(clocksource=x.get('clocksource'),collector_affinity=x.get('collector_affinity'),requested_binding=x.get('requested_benchmark_binding'),allowed_numa=allowed[1] if allowed else None,smt_active=x.get('smt_active'),governors=governors,frequency_sample_khz_min=min(numeric) if numeric else None,frequency_sample_khz_max=max(numeric) if numeric else None,temperatures=temperatures,context=context,unavailable_field_count=errors(x))

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--index',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();out=a.out;out.mkdir(parents=True,exist_ok=False)
    records=[];table=[]
    for row in csv.DictReader(a.index.open()):
        folder=a.index.parent/row['campaign'];record=dict(node=row['node'],run=row['run'],snapshots={});m=json.loads((folder/'manifest.json').read_text())
        record['manifest_sha256']=digest(folder/'manifest.json');record['benchmark_source_sha256']=digest(next(folder.glob('benchmark_source.*')))
        record['native_binary_metadata_present']=bool(m.get('native_binary'));record['timing_protocol']=m.get('parameters',{}).get('timing_protocol','inspect raw CSV/source')
        for side in ['before','after']:
            f=folder/('state-'+side+'.json')
            record['snapshots'][side]=dict(sha256=digest(f),**summarize(json.loads(f.read_text()))) if f.exists() else None
        before,after=[record['snapshots'][x] for x in ['before','after']]
        table.append(dict(node=row['node'],run=row['run'],snapshots='present' if before and after else 'not archived',clock_before=before['clocksource'] if before else 'unavailable',clock_after=after['clocksource'] if after else 'unavailable',allowed_numa=before['allowed_numa'] if before else 'unavailable',governors=','.join(before['governors']) if before else 'unavailable',frequency_snapshot_changed=before['frequency_sample_khz_min']!=after['frequency_sample_khz_min'] or before['frequency_sample_khz_max']!=after['frequency_sample_khz_max'] if before and after and before['frequency_sample_khz_min'] is not None and after['frequency_sample_khz_min'] is not None else 'unavailable',native_binary_metadata=record['native_binary_metadata_present']))
        records.append(record)
    result=dict(scope='Pre/post snapshots of collector/system; not continuous benchmark state, no causal attribution or stability guarantee',records=records)
    (out/'context-audit.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    with (out/'context-summary.csv').open('w') as f:
        w=csv.DictWriter(f,fieldnames=table[0],lineterminator='\n');w.writeheader();w.writerows(table)
    print(json.dumps(dict(campaigns=len(records),paired_snapshots=sum(all(r['snapshots'].values()) for r in records),native_binary_metadata=sum(r['native_binary_metadata_present'] for r in records))))

if __name__=='__main__':main()
