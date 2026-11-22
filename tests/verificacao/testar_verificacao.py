#!/usr/bin/env python3
"""Prova da verificação dos jobs (scripts/verificar_medidas.py) com dados sintéticos de propriedade conhecida.

Cada caso fabrica um transfer.csv com 160 condições × 30 repetições, com semente fixa, e confere a decisão:
  limpo                       -> aprovado
  tendência em todas          -> reprovado por R1
  tendência em  5% (abaixo)   -> aprovado        (o limite de 10% vale)
  tendência em 20% (acima)    -> reprovado por R1
  dependência (AR(1), φ=0,8)  -> reprovado por R1
  média +50% contra 6 jobs    -> reprovado por R2
  média +50% contra 4 jobs    -> R2 não se aplica (menos de 5 anteriores)
  média +50% em 5% das cond.  -> aprovado        (o limite de 10% vale)
  job bom com 1 ruim entre os 6 anteriores -> aprovado (quartis resistem a um job ruim)
  100 jobs limpos            -> no máximo 2 reprovados por engano (taxa de reprovação falsa)
  limiares das regras iguais aos registrados no plano da campanha
Uso: python3 tests/verificacao/testar_verificacao.py   (da raiz do repositório; sem GPU, sem Slurm, sem pacotes)
"""
import csv
import json
import math
import random
import sys
import tempfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ / 'scripts'))
import verificar_medidas as vm  # noqa: E402

N = 30
COND = [(m, b, d, k) for m in ('pageable', 'pinned') for b in (1024, 65536, 1 << 20, 1 << 24, 1 << 28)
        for d in ('H2D', 'D2H') for k in range(1, 9)]  # 160 condições, como na campanha
TMP = Path(tempfile.mkdtemp())


def job(nome, semente, tendencia=0.0, frac_tend=0.0, phi=0.0, deslocamento=0.0, frac_desl=0.0):
    """transfer.csv sintético. Tempo base por condição, ruído log-normal de 3% (COV típico medido)."""
    rng = random.Random(semente)
    f = TMP / f'{nome}.csv'
    with open(f, 'w', newline='') as h:
        w = csv.writer(h); w.writerow(['host_memory', 'bytes', 'direction', 'k', 'repetition', 'elapsed_ms', 'operation_status'])
        for i, (m, b, d, k) in enumerate(COND):
            base = 0.01 + b / 12e6 * (1.6 if m == 'pageable' else 1.0)
            com_tend = i < round(frac_tend * len(COND))
            com_desl = i < round(frac_desl * len(COND))
            e = 0.0
            for r in range(1, N + 1):
                e = phi * e + math.sqrt(1 - phi ** 2) * rng.gauss(0, 0.03)
                t = base * math.exp(e)
                if com_tend:
                    t *= 1 + tendencia * (r - 1) / (N - 1)
                if com_desl:
                    t *= 1 + deslocamento
                w.writerow([m, b, d, k, r, f'{t:.9f}', 'OK'])
    return f


falhas = 0
def caso(nome, cond, v):
    global falhas
    resumo = {k: v[k] for k in ('R1_frac', 'R2_frac', 'R2_anteriores', 'reprovado')}
    print(('PASS ' if cond else 'FAIL ') + nome + '  ' + json.dumps(resumo))
    falhas += not cond

anteriores = [job(f'ant{i}', 100 + i) for i in range(6)]

v = vm.verificar(job('limpo', 1), anteriores)
caso('limpo -> aprovado', not v['reprovado'] and v['R1_frac'] <= 0.05, v)
v = vm.verificar(job('tend_todas', 2, tendencia=0.3, frac_tend=1.0), anteriores[:0])
caso('tendência em todas as condições -> reprovado por R1', v['R1'] and v['reprovado'], v)
v = vm.verificar(job('tend_5', 3, tendencia=0.3, frac_tend=0.05))
caso('tendência em 5% das condições -> aprovado', not v['R1'] and not v['reprovado'], v)
v = vm.verificar(job('tend_20', 4, tendencia=0.3, frac_tend=0.20))
caso('tendência em 20% das condições -> reprovado por R1', v['R1'] and v['reprovado'], v)
v = vm.verificar(job('ar1', 5, phi=0.8))
caso('dependência entre repetições seguidas (AR(1) φ=0,8) -> reprovado por R1', v['R1'] and v['reprovado'], v)
v = vm.verificar(job('desl', 6, deslocamento=0.5, frac_desl=1.0), anteriores)
caso('média +50% contra 6 jobs anteriores -> reprovado por R2', v['R2'] and not v['R1'] and v['reprovado'], v)
v = vm.verificar(job('desl4', 6, deslocamento=0.5, frac_desl=1.0), anteriores[:4])
caso('mesmo job contra só 4 anteriores -> R2 não se aplica', v['R2_frac'] is None and not v['reprovado'], v)
v = vm.verificar(job('desl_5', 7, deslocamento=0.5, frac_desl=0.05), anteriores)
caso('média +50% em 5% das condições -> aprovado', not v['R2'] and not v['reprovado'], v)
v = vm.verificar(job('bom', 8), anteriores[:5] + [job('ant_ruim', 9, deslocamento=0.5, frac_desl=1.0)])
caso('job bom com um job ruim entre os anteriores -> aprovado', not v['reprovado'], v)

# Taxa de reprovação falsa: 100 jobs limpos, com semente fixa, contra 6 anteriores limpos.
falsos = sum(vm.verificar(job(f'limpo{i}', 1000 + i), anteriores)['reprovado'] for i in range(100))
print(('PASS ' if falsos <= 2 else 'FAIL ') + f'100 jobs limpos: {falsos} reprovados por engano (aceito até 2)'); falhas += falsos > 2

plano = json.loads((RAIZ / 'workflow/piloto-aquecimento-20261122.json').read_text())['verificacao']
ok = (vm.LIMITE_R1 == 0.10 and vm.LIMITE_R2 == 0.10 and vm.MIN_ANTERIORES == 5 and vm.N_CRIT[30] == 0.467
      and plano['versao'] == vm.VERSAO and '10%' in plano['R1'] and '0,467' in plano['R1'] and '5 ou mais' in plano['R2'])
print(('PASS ' if ok else 'FAIL ') + 'limiares do código iguais aos registrados no plano'); falhas += not ok

print('\nTESTE_VERIFICACAO_OK' if not falhas else f'\nTESTE_VERIFICACAO_FALHOU ({falhas})')
sys.exit(falhas)
