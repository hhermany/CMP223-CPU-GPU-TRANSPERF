#!/usr/bin/env python3
"""Gera o projeto experimental da campanha de afinidade NUMA (CMP223-E3-NUMA): plano JSON e tabela CSV.

Pergunta: a CPU do processo de medição no nó NUMA da GPU muda o tempo de cópia, em relação à CPU 0 usada
até a campanha formal? Fator A = afinidade, 2 níveis: 'local' (primeira CPU do nó NUMA da GPU) e 'cpu0'.
Hosts: os 4 do estudo em que a GPU está no nó NUMA 1 (nvidia-smi topo -m e numa_node nos registros dos
jobs formais). J = 10 jobs por host, 5 por nível, em ordem sorteada por host com semente registrada (o job
é a unidade de amostragem; a ordem aleatória evita confundir o nível com deriva no tempo). Dentro de cada
job, o fatorial B x M x D x K e a ordem embaralhada por repetição são os mesmos da campanha formal.
Uso: gerar_projeto_numa.py <repo>
"""
import csv
import json
from pathlib import Path
import random
import sys

SEED = 20261102
J_POR_NIVEL = 5
HOSTS = {  # partição, backend, validação e grupo de semente da campanha formal; bus e nó NUMA dos registros formais
    'cidia': dict(partition='cidia', backend='cuda', validation_node='cidia', seed_group=1, gpu_bus_id='0000:af:00.0', gpu_numa_node=1),
    'hype5': dict(partition='hype', backend='cuda', validation_node='cidia', seed_group=10, gpu_bus_id='0000:83:00.0', gpu_numa_node=1),
    'draco3': dict(partition='shared', backend='cuda', validation_node='cidia', seed_group=4, gpu_bus_id='0000:42:00.0', gpu_numa_node=1),
    'grace2': dict(partition='grace', backend='cuda', validation_node='cidia', seed_group=8, gpu_bus_id='0012:01:00.0', gpu_numa_node=1),
}
PLANO = 'workflow/numa-afinidade-20261102.json'
TABELA = 'workflow/numa-afinidade-20261102-projeto.csv'


def main():
    repo = Path(sys.argv[1])
    base = json.loads((repo/'workflow/replicacao-temporal-20261101.json').read_text())
    niveis = {}
    for h, cfg in HOSTS.items():
        v = ['local'] * J_POR_NIVEL + ['cpu0'] * J_POR_NIVEL
        random.Random(SEED + cfg['seed_group']).shuffle(v)
        niveis[h] = v
    plano = dict(
        schema_version=1, phase='numa', formal_authorized=False, diagnostics=True,
        campaign='CMP223-E3-NUMA', title='Afinidade NUMA: CPU no nó da GPU contra CPU 0, 10 jobs por host nos 4 hosts com GPU no nó 1',
        label_prefix='numa', job_prefix='cmp223-n-', registry='registro-numa.jsonl',
        authority='Pedido de Henrique em 02/11/2026: revisão crítica pelos critérios da disciplina (ERAD 2020: detectar a configuração NUMA e fixar uma política)',
        question='A CPU do processo de medição no nó NUMA da GPU muda o tempo de cópia, em relação à CPU 0 usada até a campanha formal, nos hosts em que a GPU está no nó NUMA 1?',
        motivation='Na campanha formal o worker fixou o processo na primeira CPU permitida (CPU 0, nó NUMA 0). Em cidia, hype5, draco3 e grace2 a GPU está no nó NUMA 1; os buffers do host ficaram, provavelmente, no nó 0, e as cópias atravessaram a ligação entre sockets.',
        protocol=base['protocol'], N=base['N'], warmup=base['warmup'], B_bytes=base['B_bytes'],
        controls=dict(base['controls'], cpu='fator do experimento: CPU no nó NUMA da GPU (local) ou CPU 0 (cpu0), conferido em /sys e registrado no result.json'),
        platforms=HOSTS, validation_snapshot=base['validation_snapshot'],
        J_per_platform={h: 2 * J_POR_NIVEL for h in HOSTS},
        numa_design=dict(factor='afinidade da CPU do processo de medição', levels=niveis, seed=SEED,
                         generator='scripts/gerar_projeto_numa.py: random.Random(seed + seed_group).shuffle de 5 local + 5 cpu0 por host',
                         table=TABELA),
        seed_base=3210000, seed_rule='seed_base + índice + 100*seed_group; faixa distinta de todas as campanhas anteriores',
        prediction_registered_before_collection=dict(
            expected='Direção esperada, sem valor numérico: nos três hosts Intel de dois sockets (cidia, hype5, draco3), tempo igual ou menor com a CPU no nó da GPU, com efeito maior em memória fixada e volumes grandes, porque o DMA da GPU lê e grava a memória do host pelo socket a que a GPU está ligada; no grace2 (Grace, ligação NVLink-C2C entre os chips), efeito menor.',
            decision_rule='Efeito relevante num host se a razão geométrica mediana tempo(cpu0)/tempo(local) nas condições pinned com B >= 4 MiB for > 1,05 ou < 0,95 e o IC95% excluir 1 na maioria dessas condições. Com 160 condições por host, cerca de 8 ICs devem excluir 1 só por acaso; relatar a contagem, não condições isoladas.',
            consequence='A campanha formal não é refeita nem corrigida. Se o efeito for relevante, o relatório declara a afinidade como fator do ambiente, limita as comparações entre hosts que a envolvem e recomenda a afinidade local.'),
        evaluation='analysis/numa_afinidade.py: razão geométrica e IC95% de Welch sobre o log das médias de job, por host e condição; resumo por host, M, D e faixa de B; conferência da colocação da memória pela diferença de numa_hit por nó (numastat) antes/depois de cada job. Sem remover jobs.',
        walltime=dict(seconds_by_node={h: base['walltime']['seconds_by_node'][h] for h in HOSTS}, reason='Mesmos tetos da campanha formal',
                      timeouts='TEMPO_ESGOTADO registrado; não conta como completo'),
        stop_rule='J = 10 por host; sem parada antecipada')
    (repo/PLANO).write_text(json.dumps(plano, indent=1, ensure_ascii=False) + '\n')
    with open(repo/TABELA, 'w', newline='') as fh:
        w = csv.writer(fh); w.writerow(['host', 'indice_job', 'afinidade', 'semente_job', 'gpu_bus_id', 'gpu_numa_node'])
        for h, cfg in HOSTS.items():
            for i, nv in enumerate(niveis[h], 1):
                w.writerow([h, i, nv, plano['seed_base'] + i + 100 * cfg['seed_group'], cfg['gpu_bus_id'], cfg['gpu_numa_node']])
    print(json.dumps(niveis))


if __name__ == '__main__':
    main()
