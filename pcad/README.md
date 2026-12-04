> Entrada atual: `historico/PROJETO.json` e `benchmark/v3/`. Este documento preserva o fluxo histórico v2. O gerador antigo exige `--allow-historical-v2` explícito nesta cópia; isso não aprova campanha formal.

# Execução no PCAD

A execução é feita via Slurm. O job:

1. recebe uma GPU e um nó (`--gres=gpu:1` reserva a GPU; `--exclusive`, a
   partir de 2026-09-08, reserva o nó inteiro — necessário em 2 das 9
   partições usadas neste projeto, ver `docs/historico/controles-e-limitacoes.md`),
   partição indicada em `--partition`;
2. usa `$SCRATCH` para arquivos temporários;
3. detecta automaticamente, sem intervenção manual, se o nó tem `nvcc` (NVIDIA/CUDA) ou `hipcc`
   (AMD/ROCm) no `PATH`, e compila o benchmark correspondente no próprio nó alocado — nunca compilar numa
   máquina e rodar noutra;
4. executa o preflight correspondente ao acelerador detectado e a coleta;
5. copia a campanha para `campaigns/` no diretório do projeto, mesmo em caso de falha parcial;
6. preserva o contexto Slurm.

O acesso root não é necessário para o benchmark. Se a topologia física do host não estiver visível, o manifesto deve registrar a limitação.

## Máquinas NVIDIA vs. AMD/Tesla

As 5 máquinas NVIDIA "consumer" do laboratório, a máquina AMD/ROCm (`lunaris`) e duas das três máquinas
NVIDIA "Tesla" (`hype5`, `draco1`) já têm campanha de validação executada (ver
`analysis/resultados-comparativos.md`).

O inventário completo de partições por fabricante/classe de GPU (incluindo qual partição é AMD e qual é
NVIDIA "Tesla" — são coisas diferentes, Tesla é uma linha da própria NVIDIA) está em
`docs/historico/inventario-maquinas.md`, levantado via `sinfo -N -o "%N %P %G"` em 2026-09-07. Resumo: `lunaris`/
`sirius` para AMD/ROCm; `blaise`/`hype5`/`draco1-7` (partição `shared`) para NVIDIA Tesla.

**AMD (`lunaris`): campanha de validação concluída** (2026-09-07). Sequência completa: smoke test (job 819607,
compilação `hipcc`/preflight/piloto N=10 com sucesso) → decisão de N=50 (piloto mostrou CoV de pior caso
14,26%, bem acima do observado nas máquinas NVIDIA — justificativa completa em `docs/historico/metricas.md`, seção
"Número de repetições") → campanha de validação (job 819647, N=50, submetida com o comando abaixo). Resultado:
1000 medições, todas `operation_status=OK`, 19/20 condições dentro da meta de precisão de 5% (pior caso
5,47%), maior eficiência de PCIe de pico entre as 6 máquinas já medidas (~87%) — ver
`analysis/resultados-comparativos.md`.

**Comando usado para submeter a campanha de validação AMD** (via o gerador, não editar `jobs/*.slurm`
manualmente — reutilizável para qualquer campanha futura, bastando trocar `--partition`/`--label`):

```bash
python3 pcad/executar_campanha_pcad.py submit \
  --partition lunaris \
  --label lunaris-formal \
  --repetitions 50 \
  --warmup 5 \
  --seed 22301 \
  --sizes 1024 4096 16384 65536 262144 1048576 4194304 16777216 67108864 268435456 \
  --time 00:30:00
```

A entrada `"lunaris": "pcad-lunaris-job819647_20260907T160453Z"` já está no dicionário
`FORMAL_CAMPAIGNS` de `analysis/analisar_campanhas.py` — o script calcula automaticamente a precisão real
(IC95%) atingida por `(bytes, direção)` usando o `t` de Student correto para N=50 (df=49).

**Tesla (`hype5`, `draco1`): campanhas de validação concluídas** (2026-09-07), mesmo procedimento do AMD, sem
nenhum bug encontrado em nenhuma das duas máquinas:

- **`hype5`** (Tesla K80, partição `hype`, nó específico via `--nodelist=hype5`): smoke test manual
  (compilação/preflight/benchmark sem `sbatch`) → piloto (job 819658, N=10, pior caso CoV=14,25%,
  n=41,57 projetado) → decisão de N=50 (mesma magnitude do piloto AMD) → campanha de validação (job 819665,
  N=50). Resultado: 1000 medições, todas `operation_status=OK`, 20/20 condições dentro da meta de
  precisão de 5% (pior caso 3,50%).
- **`draco1`** (Tesla K20m, partição `shared`, nó específico via `--nodelist=draco1`): smoke test manual
  → piloto (job 819679, N=10, pior caso CoV=15,58%, n=49,65 projetado — o maior entre as 8 máquinas já
  pilotadas) → decisão de N=60 (maior que AMD/`hype5`, por causa da maior variabilidade do piloto) →
  campanha de validação (job 819680, N=60). Resultado: 1200 medições, todas `operation_status=OK`, 20/20
  condições dentro da meta de precisão de 5% (pior caso 3,24%).

**Comando usado para submeter as campanhas de validação Tesla** (mesmo gerador, trocando `--partition`,
`--nodelist` e `--repetitions`):

```bash
python3 pcad/executar_campanha_pcad.py submit \
  --partition hype \
  --nodelist hype5 \
  --label hype5-formal \
  --repetitions 50 \
  --warmup 5 \
  --seed 22301 \
  --sizes 1024 4096 16384 65536 262144 1048576 4194304 16777216 67108864 268435456 \
  --time 00:30:00

python3 pcad/executar_campanha_pcad.py submit \
  --partition shared \
  --nodelist draco1 \
  --label draco1-formal \
  --repetitions 60 \
  --warmup 5 \
  --seed 22301 \
  --sizes 1024 4096 16384 65536 262144 1048576 4194304 16777216 67108864 268435456 \
  --time 00:40:00
```

As entradas `"hype5": "pcad-hype5-job819665_20260907T174254Z"` e `"draco1":
"pcad-draco1-job819680_20260907T175249Z"` já estão no dicionário `FORMAL_CAMPAIGNS` de
`analysis/analisar_campanhas.py`, junto com o valor de `t` de Student para `df=59` (N=60).

`blaise` (Tesla P100, "a opção mais forte tecnicamente" segundo o inventário): único fabricante/classe
ainda sem campanha de validação. Piloto concluído (N=10, job 819682, 200 medições, todas
`operation_status=OK`, GPU identificada de forma única — `Tesla P100-SXM2-16GB`, bus `0000:05:00.0`):
pior caso bytes=65536/H2D, CoV=11,85%, projetando n=28,73 para 5% de precisão (`scripts/dimensionar_n.py`,
ver `docs/historico/metricas.md`). N decidido: **40**. Falta rodar a campanha de validação em si:

```bash
python3 pcad/executar_campanha_pcad.py submit \
  --partition blaise \
  --label blaise-formal \
  --repetitions 40 \
  --warmup 5 \
  --seed 22301 \
  --sizes 1024 4096 16384 65536 262144 1048576 4194304 16777216 67108864 268435456 \
  --time 00:30:00
```

Depois de concluída, adicionar a entrada ao dicionário `FORMAL_CAMPAIGNS` de
`analysis/analisar_campanhas.py` (mesmo padrão já usado para `lunaris`/`hype5`/`draco1`) e reexecutar o
script para obter a verificação de precisão real (IC95%).
