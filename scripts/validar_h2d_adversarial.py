#!/usr/bin/env python3
"""Diagnóstico funcional GPU com injeção de falhas; tempos NÃO são benchmark.

Gera uma variante de teste a partir da fonte v2 preservada. Compara o verificador
legado com um protótipo de padrão/sentinela distintos, fora da janela. Não altera
o instrumento de produção, não submete jobs e não aprova mistura de protocolos.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def generated_source(source, api):
    text = source.read_text()
    begin = text.index('static Measurement measure_copy_chunked(')
    end = text.index('static void print_row(', begin)
    function = text[begin:end]
    anchor = f'    completion_sync();\n    const auto start = std::chrono::steady_clock::now();'
    assert function.count(anchor) == 1
    function = function.replace(anchor,
        '    const char* fault = std::getenv("CMP223_TEST_FAULT");\n' + anchor)
    original = f'''        const {api}Error_t status = {api}Memcpy(
            dst_bytes + offset, src_bytes + offset, chunk_bytes, kind);'''
    replacement = f'''        // FAULT INJECTION ONLY: these timings must never enter performance data.
        const bool h2d_test = kind == {api}MemcpyHostToDevice && fault;
        const bool skip = h2d_test && (std::strcmp(fault,"skip-all")==0 ||
            (std::strcmp(fault,"skip-first")==0 && i==0));
        const std::size_t src_offset = h2d_test && std::strcmp(fault,"rotate")==0
            ? ((static_cast<std::size_t>(i)+1)%static_cast<std::size_t>(k))*chunk_bytes : offset;
        const {api}Error_t status = skip ? {api}Success : {api}Memcpy(
            dst_bytes + offset, src_bytes + src_offset, chunk_bytes, kind);'''
    assert function.count(original) == 1
    text = text[:begin] + function.replace(original, replacement) + text[end:]
    anchor = '            if (is_h2d) {\n'
    assert text.count(anchor) == 1
    pattern = f'''            if (is_h2d && std::getenv("CMP223_STRONG_INTEGRITY")) {{
                // v3 prototype: expected bytes vary with position and generation.
                auto* expected = static_cast<unsigned char*>(h_src);
                auto* sentinel = static_cast<unsigned char*>(h_dst);
                for (std::size_t pos=0; pos<bytes; ++pos) {{
                    unsigned long long z = pos + 0x9e3779b97f4a7c15ULL *
                        (1ULL + static_cast<unsigned long long>(repetition)*160ULL + condition_order);
                    z = (z ^ (z >> 30)) * 0xbf58476d1ce4e5b9ULL;
                    z = (z ^ (z >> 27)) * 0x94d049bb133111ebULL;
                    expected[pos] = static_cast<unsigned char>(z ^ (z >> 31));
                    sentinel[pos] = expected[pos] ^ 0xff;
                }}
                // Every sentinel byte differs from its expected byte. Outside timing.
                {api.upper()}_CHECK({api}Memcpy(d_buffer,h_dst,bytes,{api}MemcpyHostToDevice));
                {api.upper()}_CHECK({api}DeviceSynchronize());
            }}
'''
    return text.replace(anchor, pattern + anchor)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--backend', choices=['cuda', 'hip'], required=True)
    p.add_argument('--out', type=Path, required=True)
    a = p.parse_args()
    if not os.environ.get('SLURM_JOB_ID'):
        p.error('Executar em nó GPU alocado por Slurm; frontend não é permitido')
    a.out.mkdir(parents=True, exist_ok=False)
    root = Path(__file__).resolve().parents[1]
    suffix = '.cu' if a.backend == 'cuda' else '_hip.cpp'
    original = root / 'benchmark' / ('gpu_transfer_benchmark' + suffix)
    api = a.backend
    generated = a.out / ('diagnostic.cu' if api == 'cuda' else 'diagnostic.cpp')
    generated.write_text(generated_source(original, api))
    shutil.copy2(original, a.out / original.name)
    env = dict(os.environ)
    env.pop('CMP223_TRACE', None)
    env.pop('CMP223_STRONG_INTEGRITY', None)
    compiler = shutil.which('nvcc' if api == 'cuda' else 'hipcc')
    if not compiler:
        raise SystemExit('Compilador nativo não disponível no PATH do nó')
    commands = []
    version = subprocess.run([compiler, '--version'], capture_output=True, text=True)
    (a.out / 'compiler-version.txt').write_text(version.stdout + version.stderr)
    binary = a.out / 'diagnostic'
    cmd = [compiler, '-O2', '-std=c++17', str(generated), '-o', str(binary)]
    if api == 'cuda' and Path('/usr/bin/g++-11').exists():
        cmd.extend(['-ccbin', '/usr/bin/g++-11'])
    result = subprocess.run(cmd, capture_output=True, text=True, env=env)
    (a.out / 'compile.stdout').write_text(result.stdout)
    (a.out / 'compile.stderr').write_text(result.stderr)
    if result.returncode:
        raise SystemExit(result.returncode)
    for strong in (False, True):
        for memory in ('pageable', 'pinned'):
            for k in (1, 4, 16, 64):
                for fault in ('none', 'skip-all', 'skip-first', 'rotate'):
                    if fault == 'rotate' and k == 1:
                        continue  # Permuting a single chunk is the identity operation.
                    case = f"{'v3-prototype' if strong else 'legacy'}-{memory}-k{k}-{fault}"
                    case_env = dict(env)
                    if strong:
                        case_env['CMP223_STRONG_INTEGRITY'] = '1'
                    if fault != 'none':
                        case_env['CMP223_TEST_FAULT'] = fault
                    cmd = [str(binary), '1', '1', '26001', '--memory-modes', memory,
                           '--k-levels', str(k), '--sizes', '4096']
                    r = subprocess.run(cmd, capture_output=True, text=True, env=case_env)
                    (a.out / (case + '.stdout')).write_text(r.stdout)
                    (a.out / (case + '.stderr')).write_text(r.stderr)
                    expected = 4 if strong and fault != 'none' else 0
                    commands.append(dict(case=case, strong=strong, memory=memory, K=k, fault=fault,
                        command=cmd, returncode=r.returncode, expected_returncode=expected,
                        h2d_failed='stage=H2D_post_check' in r.stderr,
                        expected_outcome=r.returncode == expected and
                            (expected != 4 or 'stage=H2D_post_check' in r.stderr)))
    report = dict(schema_version=1, purpose='GPU functional fault injection; NO PERFORMANCE RESULTS',
        job_id=os.environ['SLURM_JOB_ID'], node=os.uname().nodename, backend=api,
        partition=os.environ.get('SLURM_JOB_PARTITION'), source_sha256=digest(original),
        generated_source_sha256=digest(generated), binary_sha256=digest(binary),
        cases=commands, all_expected_outcomes=all(c['expected_outcome'] for c in commands),
        legacy_false_acceptances=sum(not c['strong'] and c['fault'] != 'none' and c['returncode'] == 0 for c in commands),
        strong_detected_faults=sum(c['strong'] and c['fault'] != 'none' and c['returncode'] == 4 for c in commands),
        limitations=['Prototype on one GPU per backend; not universal correctness proof.',
            'Generated fault-injected source is never valid for performance measurements.',
            'Sentinel/pattern preparation changes cache and device state; new protocol needs comparability study.',
            'Production benchmark remains v2. Formal collection not approved.'],
        files={f.name:digest(f) for f in sorted(a.out.iterdir()) if f.is_file() and f != binary})
    (a.out / 'result.json').write_text(json.dumps(report, indent=2, ensure_ascii=False) + '\n')
    print(json.dumps({k:report[k] for k in ('job_id','node','backend','all_expected_outcomes','legacy_false_acceptances','strong_detected_faults')}))
    raise SystemExit(0 if report['all_expected_outcomes'] else 1)


if __name__ == '__main__':
    main()
