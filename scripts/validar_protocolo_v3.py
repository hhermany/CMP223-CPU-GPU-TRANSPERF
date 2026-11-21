#!/usr/bin/env python3
"""GPU functional validation of clean v3; diagnostic timings are never benchmarks."""
import argparse
import csv
import hashlib
import io
import json
import os
from pathlib import Path
import shutil
import subprocess


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def inject(source, api):
    start = source.index('static Measurement measure_copy_chunked(')
    end = source.index('static void prepare_pattern(', start)
    fn = source[start:end]
    anchor = '    completion_sync();\n    const auto start = std::chrono::steady_clock::now();'
    assert fn.count(anchor) == 1
    fn = fn.replace(anchor, '    const char* fault = std::getenv("CMP223_TEST_FAULT");\n'
        '    const char* direction = std::getenv("CMP223_TEST_DIRECTION");\n' + anchor)
    anchor = f'''        const {api}Error_t status = {api}Memcpy(
            dst_bytes + offset, src_bytes + offset, chunk_bytes, kind);'''
    assert fn.count(anchor) == 1
    fn = fn.replace(anchor, f'''        const bool target = fault && direction &&
            ((kind == {api}MemcpyHostToDevice && std::strcmp(direction,"H2D")==0) ||
             (kind == {api}MemcpyDeviceToHost && std::strcmp(direction,"D2H")==0));
        const bool skip = target && (std::strcmp(fault,"skip-all")==0 ||
            (std::strcmp(fault,"skip-first")==0 && i==0));
        const std::size_t from = target && std::strcmp(fault,"rotate")==0
            ? ((static_cast<std::size_t>(i)+1)%static_cast<std::size_t>(k))*chunk_bytes : offset;
        const {api}Error_t status = skip ? {api}Success : {api}Memcpy(
            dst_bytes + offset, src_bytes + from, chunk_bytes, kind);''')
    return source[:start] + fn + source[end:]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--backend', choices=['cuda', 'hip'], required=True)
    p.add_argument('--out', type=Path, required=True)
    a = p.parse_args()
    if not os.environ.get('SLURM_JOB_ID'):
        p.error('Requires a Slurm GPU allocation')
    a.out.mkdir(parents=True, exist_ok=False)
    root = Path(__file__).resolve().parents[1]
    name = 'gpu_transfer_benchmark.cu' if a.backend == 'cuda' else 'gpu_transfer_benchmark_hip.cpp'
    source = root/'benchmark/v3'/name
    shutil.copy2(source, a.out/name)
    faulty = a.out/('faulty.cu' if a.backend == 'cuda' else 'faulty.cpp')
    faulty.write_text(inject(source.read_text(), a.backend))
    env = dict(os.environ)
    for key in ['CMP223_TRACE','CMP223_TEST_FAULT','CMP223_TEST_DIRECTION']:
        env.pop(key, None)
    compiler = shutil.which('nvcc' if a.backend == 'cuda' else 'hipcc')
    if not compiler:
        raise RuntimeError('Native compiler unavailable')
    records = []
    def run(cmd, label, environment=env):
        result = subprocess.run(cmd, capture_output=True, text=True, env=environment)
        (a.out/(label+'.stdout')).write_text(result.stdout)
        (a.out/(label+'.stderr')).write_text(result.stderr)
        return result
    run([compiler,'--version'],'compiler')
    for src, binary in [(source,a.out/'production'),(faulty,a.out/'diagnostic')]:
        cmd=[compiler,'-O3','-std=c++17',str(src),'-o',str(binary)]
        if a.backend=='cuda' and Path('/usr/bin/g++-11').exists():
            cmd.extend(['-ccbin','/usr/bin/g++-11'])
        result=run(cmd,'compile-'+binary.name)
        if result.returncode:
            raise RuntimeError(result.stderr)
    # Four-size grid includes minimum/maximum and repeats generations/seeds.
    for warmup in [0,5]:
        for seed in [2602601,2602602]:
            label=f'production-w{warmup}-s{seed}'
            cmd=[str(a.out/'production'),'2',str(warmup),str(seed),'--memory-modes','pageable','pinned',
                '--k-levels','1','4','16','64','--sizes','1024','4096','1048576','268435456']
            result=run(cmd,label)
            rows=list(csv.DictReader(io.StringIO(result.stdout)))
            passed=result.returncode==0 and len(rows)==128 and all(r['integrity_status']=='PASS' for r in rows)
            records.append(dict(case=label,command=cmd,returncode=result.returncode,rows=len(rows),passed=passed))
    # v3.1/v3.2: passadas de aquecimento num arquivo separado; GPU escolhida pelo endereço PCI; endereço inválido.
    grid=['--memory-modes','pageable','pinned','--k-levels','1','4','16','64','--sizes','1024','4096','1048576','268435456']
    warm=a.out/'warmup-rounds.csv'
    cmd=[str(a.out/'production'),'2','5','2602601','--warmup-rounds','2','--warmup-out',str(warm)]+grid
    result=run(cmd,'production-warmup-rounds')
    rows=list(csv.DictReader(io.StringIO(result.stdout)))
    wrows=list(csv.DictReader(warm.open())) if warm.exists() else []
    passed=(result.returncode==0 and len(rows)==128 and all(r['integrity_status']=='PASS' and int(r['repetition'])>=1 for r in rows)
            and len(wrows)==128 and all(r['integrity_status']=='PASS' and int(r['repetition'])<=0 for r in wrows))
    records.append(dict(case='production-warmup-rounds',command=cmd,returncode=result.returncode,rows=len(rows),warmup_rows=len(wrows),passed=passed))
    bus=[l.split('=',1)[1] for l in (a.out/'production-w0-s2602601.stderr').read_text().splitlines() if l.startswith('pci_bus_id=')][0]
    cmd=[str(a.out/'production'),'2','5','2602601','--pci-bus-id',bus]+grid
    result=run(cmd,'production-pci-bus-id')
    rows=list(csv.DictReader(io.StringIO(result.stdout)))
    passed=(result.returncode==0 and len(rows)==128 and all(r['integrity_status']=='PASS' and r['pci_bus_id']==bus for r in rows)
            and ('device_selection=pci-bus-id:'+bus) in result.stderr)
    records.append(dict(case='production-pci-bus-id',command=cmd,returncode=result.returncode,rows=len(rows),pci_bus_id=bus,passed=passed))
    cmd=[str(a.out/'production'),'2','5','2602601','--pci-bus-id','0000:ff:1f.7']+grid
    result=run(cmd,'production-pci-bus-id-invalid')
    passed=result.returncode!=0 and not list(csv.DictReader(io.StringIO(result.stdout)))
    records.append(dict(case='production-pci-bus-id-invalid',command=cmd,returncode=result.returncode,passed=passed))
    for warmup in [0,5]:
        for size in [1024,4096,1048576]:
            for direction in ['H2D','D2H']:
                for memory in ['pageable','pinned']:
                    for k in [1,4,16,64]:
                        for fault in ['skip-all','skip-first','rotate']:
                            if fault=='rotate' and k==1:
                                continue
                            label=f'w{warmup}-b{size}-{direction}-{memory}-k{k}-{fault}'
                            case_env=dict(env,CMP223_TEST_FAULT=fault,CMP223_TEST_DIRECTION=direction)
                            cmd=[str(a.out/'diagnostic'),'2',str(warmup),'2602603','--memory-modes',memory,
                                 '--k-levels',str(k),'--sizes',str(size)]
                            result=run(cmd,label,case_env)
                            marker='stage=H2D_post_check' if direction=='H2D' else 'direction=D2H'
                            records.append(dict(case=label,command=cmd,returncode=result.returncode,
                                passed=result.returncode==4 and marker in result.stderr))
    report=dict(protocol='completion-sync-v3-integrity',purpose='functional validation; no performance inference',
        job_id=os.environ['SLURM_JOB_ID'],node=os.uname().nodename,backend=a.backend,
        source_sha256=sha(source),clean_binary_sha256=sha(a.out/'production'),cases=records,
        all_passed=all(r['passed'] for r in records),fault_cases=len(records)-7,
        production_control_cases=7,production_control_observations=4*128+2*128+128,
        limitations=['Two GPUs do not prove correctness on every target/runtime.',
                    'Protocol preparation differs from v2; no pooling or equivalence claim.',
                    'No independence or final sample size approval.'])
    report['files']={p.name:sha(p) for p in a.out.iterdir() if p.is_file() and p.name not in ['production','diagnostic']}
    (a.out/'result.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:report[k] for k in ['job_id','node','all_passed','fault_cases','production_control_observations']}))
    raise SystemExit(0 if report['all_passed'] else 1)


if __name__=='__main__':
    main()
