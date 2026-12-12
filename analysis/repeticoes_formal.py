#!/usr/bin/env python3
"""Distribuição das repetições, ordem, aleatorização e controles do ambiente na campanha formal (biblioteca padrão).

Lê os 442 pacotes da campanha formal (SHA256 de pacote e CSV conferidos) e grava em <out>:
- histograma-repeticoes.csv: por host, histograma de r = tempo da repetição / mediana do job naquela condição,
  em classes de log10(r) de largura 0,002 (~0,5%) entre 0,95 e 1,10, mais as classes extremas; contagem e probabilidade.
- caudas-repeticoes.csv: por host, fração de repetições com r > 1,5, > 3, > 10 e r < 1/1,5.
- inflacao-media.csv: por host e condição, média entre jobs de (média do job / mediana do job): quanto picos
  isolados deslocam a média, o motivo de a mediana por job ser o estimando secundário.
- ordem-repeticao.csv: por host, média de log(r) por faixa de posição na ordem embaralhada (16 posições por faixa)
  e por número da repetição (1 a 30): efeito de ordem, aquecimento ou deriva dentro do job.
- aleatorizacao.csv: por host, se cada repetição é uma permutação de 1..160 e a fração de ordens distintas.
- controles-por-job.csv e controles-hosts.csv: estado do ambiente lido antes do job (state-before.json e
  gpu_identity.txt): SMT, governor, driver de frequência, boost/turbo, NUMA balancing, THP, ASPM, clocksource,
  modo de persistência e P-state da GPU medida; temperatura, clock e potência da GPU ao fim do job (só por job).
  Só leitura; nada disso foi alterado (sem root no PCAD).
Uso: repeticoes_formal.py --formal <snapshot> --out <dir>
"""
import argparse
import csv
import hashlib
import io
import json
import math
from pathlib import Path
import statistics as st
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comum_campanha import membros, registro  # noqa: E402

LARG = 0.002
EDGES = [round(-0.022 + i * LARG, 3) for i in range(33)]  # log10 r de -0,022 (r ≈ 0,95) a 0,042 (r ≈ 1,10); ~0,5% por classe
ESTADO = {'smt_active': None, 'clocksource': None,
          'numa_balancing': '/proc/sys/kernel/numa_balancing', 'thp_enabled': '/sys/kernel/mm/transparent_hugepage/enabled',
          'thp_defrag': '/sys/kernel/mm/transparent_hugepage/defrag', 'boost': '/sys/devices/system/cpu/cpufreq/boost',
          'intel_no_turbo': '/sys/devices/system/cpu/intel_pstate/no_turbo', 'intel_pstate': '/sys/devices/system/cpu/intel_pstate/status',
          'aspm_policy': '/sys/module/pcie_aspm/parameters/policy'}


def classe(lr):
    if lr < EDGES[0]:
        return 0
    if lr >= EDGES[-1]:
        return len(EDGES)
    return 1 + int((lr - EDGES[0]) // LARG)


def valor(v):
    if isinstance(v, dict):
        return 'indisponível'
    v = str(v).strip()
    if '[' in v and ']' in v:
        return v[v.index('[') + 1:v.index(']')]
    return v


def main():
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument('--formal', type=Path, required=True); a.add_argument('--out', type=Path, required=True)
    a = a.parse_args(); a.out.mkdir(parents=True, exist_ok=True)
    hist, caudas, infl, ordem, rep, alea, ctrl = {}, {}, {}, {}, {}, {}, []
    reg = sorted((e for e in registro(a.formal) if e['status'] == 'COMPLETO'), key=lambda e: e['started_utc'])
    for e in reg:
        h = e['node']
        m = membros(a.formal, e, ['/transfer.csv', '/state-before.json', '/gpu_identity.txt'])
        data = m['/transfer.csv']
        if hashlib.sha256(data).hexdigest() != e['csv_sha256']:
            raise ValueError('CSV diverge do registro: ' + e['archive'])
        rows = list(csv.DictReader(io.StringIO(data.decode())))
        cel = {}
        for r in rows:
            cel.setdefault((int(r['bytes']), r['host_memory'], r['direction'], int(r['k'])), []).append(r)
        H = hist.setdefault(h, [0] * (len(EDGES) + 1)); C = caudas.setdefault(h, [0, 0, 0, 0, 0])
        for c, rs in cel.items():
            t = [float(r['elapsed_ms']) for r in rs]; med = st.median(t)
            infl.setdefault((h,) + c, []).append(st.fmean(t) / med)
            for r, x in zip(rs, t):
                q = x / med; lr = math.log10(q)
                H[classe(lr)] += 1
                C[0] += 1; C[1] += q > 1.5; C[2] += q > 3; C[3] += q > 10; C[4] += q < 1 / 1.5
                o = ordem.setdefault((h, (int(r['condition_order']) - 1) // 16), [0, 0.0]); o[0] += 1; o[1] += math.log(q)
                p = rep.setdefault((h, int(r['repetition'])), [0, 0.0]); p[0] += 1; p[1] += math.log(q)
        perms = {}
        for r in rows:
            perms.setdefault(int(r['repetition']), []).append(int(r['condition_order']))
        A = alea.setdefault(h, dict(jobs=0, repeticoes=0, permutacoes_validas=0, ordens=set()))
        A['jobs'] += 1
        for k, v in perms.items():
            A['repeticoes'] += 1; A['permutacoes_validas'] += sorted(v) == list(range(1, 161))
        for k in sorted(perms):  # ordem das condições em cada repetição, como tupla de (B, M, D, K) na sequência
            A['ordens'].add(hash(tuple((r['bytes'], r['host_memory'], r['direction'], r['k']) for r in sorted(
                (r for r in rows if int(r['repetition']) == k), key=lambda r: int(r['condition_order'])))))
        s = json.loads(m['/state-before.json']); ctx = s.get('system_context', {})
        cpu0 = s.get('cpu_frequency', {}).get('cpu0', {})
        linha = dict(node=h, job=e['slurm_job_id'], index=e['index'], started_utc=e['started_utc'],
                     smt_active=valor(s.get('smt_active', '')), clocksource=valor(s.get('clocksource', '')),
                     governor_cpu0=valor(cpu0.get('scaling_governor', 'indisponível')), scaling_driver=valor(cpu0.get('scaling_driver', 'indisponível')),
                     freq_max_cpu0_khz=valor(cpu0.get('scaling_max_freq', '')), freq_hw_max_cpu0_khz=valor(cpu0.get('cpuinfo_max_freq', '')))
        for k, path in ESTADO.items():
            if path:
                linha[k] = valor(ctx.get(path, 'indisponível'))
        bus = rows[0]['pci_bus_id'].upper()[-7:]
        gi = [l.split(',') for l in m.get('/gpu_identity.txt', b'').decode(errors='replace').splitlines() if bus in l.upper()]
        linha['gpu_pstate'] = gi[0][4].strip() if gi and len(gi[0]) > 5 else 'indisponível (AMD ou sem registro)'
        linha['gpu_persistence_mode'] = gi[0][5].strip() if gi and len(gi[0]) > 5 else 'indisponível (AMD ou sem registro)'
        # Temperatura, clock e potência da GPU medida, lidos uma vez ao fim do job (nvidia-smi); não durante as cópias.
        linha['gpu_temp_c_fim'] = gi[0][6].strip() if gi and len(gi[0]) > 8 else ''
        linha['gpu_clock_mhz_fim'] = gi[0][7].strip().replace(' MHz', '') if gi and len(gi[0]) > 8 else ''
        linha['gpu_potencia_w_fim'] = gi[0][8].strip().replace(' W', '') if gi and len(gi[0]) > 8 else ''
        ctrl.append(linha)

    def grava(nome, linhas):
        with open(a.out/nome, 'w', newline='') as fh:
            w = csv.DictWriter(fh, fieldnames=list(linhas[0])); w.writeheader(); w.writerows(linhas)
    lin = []
    for h, H in sorted(hist.items()):
        n = sum(H)
        for i, c in enumerate(H):
            lo = None if i == 0 else 10 ** EDGES[i - 1]; hi = None if i == len(EDGES) else 10 ** EDGES[i]
            lin.append(dict(node=h, classe=i, r_inf=lo, r_sup=hi, contagem=c, probabilidade=c / n))
    grava('histograma-repeticoes.csv', lin)
    grava('caudas-repeticoes.csv', [dict(node=h, repeticoes=C[0], frac_r_maior_1_5=C[1] / C[0], frac_r_maior_3=C[2] / C[0],
                                         frac_r_maior_10=C[3] / C[0], frac_r_menor_0_67=C[4] / C[0]) for h, C in sorted(caudas.items())])
    grava('inflacao-media.csv', [dict(node=k[0], bytes=k[1], memory=k[2], direction=k[3], k=k[4], jobs=len(v),
                                      media_sobre_mediana=st.fmean(v), max_job=max(v)) for k, v in sorted(infl.items())])
    grava('ordem-repeticao.csv', [dict(node=k[0], eixo='posicao_na_ordem', faixa=f'{16 * k[1] + 1}-{16 * k[1] + 16}', n=v[0], media_log_r=v[1] / v[0])
                                  for k, v in sorted(ordem.items())] +
          [dict(node=k[0], eixo='repeticao', faixa=str(k[1]), n=v[0], media_log_r=v[1] / v[0]) for k, v in sorted(rep.items())])
    grava('aleatorizacao.csv', [dict(node=h, jobs=A['jobs'], repeticoes=A['repeticoes'], permutacoes_validas=A['permutacoes_validas'],
                                     ordens_distintas=len(A['ordens']), fracao_ordens_distintas=len(A['ordens']) / A['repeticoes'])
                                for h, A in sorted(alea.items())])
    grava('controles-por-job.csv', ctrl)
    agg = []
    for h in sorted({c['node'] for c in ctrl}):
        cs = [c for c in ctrl if c['node'] == h]
        d = dict(node=h, jobs=len(cs))
        for k in cs[0]:
            if k not in ('node', 'job', 'index', 'started_utc', 'gpu_temp_c_fim', 'gpu_clock_mhz_fim', 'gpu_potencia_w_fim'):
                vals = sorted({str(c[k]) for c in cs})
                d[k] = vals[0] if len(vals) == 1 else 'VARIA: ' + ' | '.join(vals)
        agg.append(d)
    grava('controles-hosts.csv', agg)
    for d in agg:
        print(d)
    print(open(a.out/'caudas-repeticoes.csv').read()); print(open(a.out/'aleatorizacao.csv').read())


if __name__ == '__main__':
    main()
