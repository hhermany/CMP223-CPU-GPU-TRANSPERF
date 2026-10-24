"""Inventário e diagnóstico fora da janela medida, exclusivamente em Slurm.

Não altera clocks, governor, store, drivers nem afinidade. Preserva ausência de
permissão como resultado. Arquiva dependências ELF disponíveis para auditoria;
o arquivo não promete relocação nem substituição do kernel/driver.
"""
import argparse, datetime, hashlib, json, os, platform, re, shutil, subprocess, tarfile, time
from pathlib import Path

def digest(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for b in iter(lambda:f.read(1048576),b''): h.update(b)
    return h.hexdigest()

def main():
    a=argparse.ArgumentParser(); a.add_argument('--out',required=True); a.add_argument('--r-env'); args=a.parse_args()
    if not os.getenv('SLURM_JOB_ID'): raise SystemExit('Alocação Slurm obrigatória')
    out=Path(args.out).resolve(); out.mkdir(parents=True,exist_ok=False)
    records=[]
    def run(cmd,label,timeout=45):
        rec={'argv':cmd,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'monotonic_ns':time.monotonic_ns()}
        print('COMMAND',json.dumps(cmd),flush=True)
        try:
            p=subprocess.run(cmd,capture_output=True,timeout=timeout)
            rec['returncode']=p.returncode; stdout=p.stdout; stderr=p.stderr
        except (OSError,subprocess.TimeoutExpired) as e:
            rec['error']=str(e); stdout=b''; stderr=str(e).encode()
        (out/(label+'.stdout')).write_bytes(stdout); (out/(label+'.stderr')).write_bytes(stderr)
        rec['end_monotonic_ns']=time.monotonic_ns(); records.append(rec)
        return stdout.decode(errors='replace')
    facts={'hostname':platform.node(),'architecture':platform.machine(),'kernel':platform.release(),
           'affinity':sorted(os.sched_getaffinity(0)), 'slurm':{k:v for k,v in os.environ.items() if k.startswith('SLURM_')},
           'python_clock':{n:vars(time.get_clock_info(n)) for n in ('monotonic','perf_counter','time')},
           'scope':'preflight fora da janela medida; não estabelece causalidade térmica'}
    for cmd,label in [(['lscpu','-e'],'cpu'),(['numactl','--hardware'],'numa-hardware'),(['numactl','--show'],'numa-policy'),
       (['nvidia-smi','-q'],'nvidia'),(['rocm-smi','--showallinfo'],'amd'),(['lspci','-nnk'],'pci'),
       (['findmnt','-T','/gnu/store'],'store-mount'),(['df','-h','/gnu/store',str(Path.home())],'space'),
       (['quota','-s'],'quota'),(['uname','-a'],'uname'),(['guix','--version'],'guix'),
       (['getconf','GNU_LIBC_VERSION'],'libc'),(['scontrol','show','job',os.environ['SLURM_JOB_ID']],'allocation')]: run(cmd,label)
    sysfs={}
    paths=list(Path('/sys/devices/system/cpu').glob('cpu[0-9]*/cpufreq/*'))
    paths += list(Path('/sys/class/thermal').glob('thermal_zone*/temp'))
    paths += list(Path('/sys/class/hwmon').glob('hwmon*/temp*_input'))
    paths += [Path('/sys/devices/system/cpu/smt/active'),Path('/sys/devices/system/clocksource/clocksource0/current_clocksource')]
    for p in paths:
        if p.is_file():
            try: sysfs[str(p)]=p.read_text().strip()
            except OSError as e: sysfs[str(p)]={'error':str(e)}
    facts['sysfs']=sysfs
    facts['status_self']=Path('/proc/self/status').read_text()
    facts['numa_maps_self']=Path('/proc/self/numa_maps').read_text()
    cpp=out/'clock.cpp'
    cpp.write_text('''#include <chrono>
#include <time.h>
#include <iostream>
#include <algorithm>
#include <vector>
int main(){ using C=std::chrono::steady_clock; timespec r; clock_getres(CLOCK_MONOTONIC,&r);
std::vector<long long> d; d.reserve(200000); auto p=C::now(); int zero=0,negative=0;
for(int i=0;i<200000;i++){auto n=C::now(); auto x=std::chrono::duration_cast<std::chrono::nanoseconds>(n-p).count(); p=n;
if(x>0)d.push_back(x);else if(x==0)zero++;else negative++;} std::sort(d.begin(),d.end());
std::cout<<"is_steady="<<C::is_steady<<" clock_getres_ns="<<r.tv_sec*1000000000LL+r.tv_nsec<<" zero="<<zero<<" negative="<<negative;
if(!d.empty())std::cout<<" min_positive_ns="<<d.front()<<" median_positive_ns="<<d[d.size()/2]<<" p99_positive_ns="<<d[d.size()*99/100]; std::cout<<"\\n";}
''')
    run(['g++','-O2','-std=c++17',str(cpp),'-o',str(out/'clock')],'compile-clock')
    run([str(out/'clock')],'clock-probe')
    # Native closure: resolved runtime files, exact bytes and provenance.
    targets=[]
    r=shutil.which('R'); rs=shutil.which('Rscript')
    if r: targets.append(Path(r).resolve())
    if rs: targets.append(Path(rs).resolve())
    if rs:
        home=run([rs,'--vanilla','-e','cat(R.home())'],'R-home').strip()
        if home and Path(home).is_dir(): targets += [p for p in Path(home).rglob('*') if p.is_file() and (p.suffix=='.so' or p.name=='R')]
    if args.r_env:
        targets += list(Path(args.r_env).rglob('*.so'))
        targets += [p for p in Path(args.r_env).rglob('pandoc') if p.is_file()]
    closure={}; pending=list(dict.fromkeys(targets)); seen=set()
    while pending:
        p=pending.pop(); p=p.resolve()
        if p in seen: continue
        seen.add(p)
        try:
            with p.open('rb') as f: magic=f.read(4)
            if magic!=b'\x7fELF': continue
        except OSError: continue
        txt=run(['ldd',str(p)],'ldd-'+str(len(seen)))
        closure[str(p)]={'sha256':digest(p),'size':p.stat().st_size,'ldd':txt}
        for name in re.findall(r'(?:=>\s+)?(/[^\s()]+)',txt):
            q=Path(name)
            if q.is_file() and q.resolve() not in seen: pending.append(q)
    (out/'native-closure.json').write_text(json.dumps(closure,indent=2))
    with tarfile.open(out/'native-runtime-files.tar.gz','w:gz') as t:
        for p in sorted(closure): t.add(p,arcname=p.lstrip('/'),recursive=False)
    facts['closure_limitations']=['Native ELF audit bundle, not relocatable environment','kernel/GPU drivers/firmware/hardware remain external','ldd may miss dynamically dlopen-ed dependencies','ARM needs separate native R environment']
    (out/'facts.json').write_text(json.dumps(facts,indent=2)); (out/'commands.json').write_text(json.dumps(records,indent=2))
    (out/'checksums.sha256').write_text(''.join(digest(p)+'  '+str(p.relative_to(out))+'\n' for p in sorted(out.rglob('*')) if p.is_file() and p.name!='checksums.sha256'))
    with tarfile.open(str(out)+'.tar.gz','w:gz') as t: t.add(out,arcname=out.name)
    Path(str(out)+'.tar.gz.sha256').write_text(digest(str(out)+'.tar.gz')+'  '+out.name+'.tar.gz\n')
    print('DIAGNOSTIC_COMPLETE',out,flush=True)

if __name__=='__main__': main()
