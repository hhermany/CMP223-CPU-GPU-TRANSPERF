# Execução no PCAD

A execução é feita via Slurm. O job:

1. recebe uma GPU e um nó (`--gres=gpu:1`, partição indicada em `--partition`);
2. usa `$SCRATCH` para arquivos temporários;
3. detecta automaticamente, sem intervenção manual, se o nó tem `nvcc` (NVIDIA/CUDA) ou `hipcc`
   (AMD/ROCm) no `PATH`, e compila o benchmark correspondente no próprio nó alocado — nunca compilar numa
   máquina e rodar noutra;
4. executa o preflight correspondente ao acelerador detectado e a coleta;
5. copia a campanha para `campaigns/` no diretório do projeto, mesmo em caso de falha parcial;
6. preserva o contexto Slurm.

O acesso root não é necessário para o benchmark. Se a topologia física do host não estiver visível, o manifesto deve registrar a limitação.

## Máquinas NVIDIA vs. AMD/Tesla

As 5 máquinas NVIDIA "consumer" do laboratório já têm campanha formal executada (ver
`analysis/resultados-comparativos.md`). A extensão a AMD/ROCm está implementada no código (benchmark,
preflight, detecção automática no job), mas ainda não foi executada em hardware real.

O inventário completo de partições por fabricante/classe de GPU (incluindo qual partição é AMD e qual é
NVIDIA "Tesla" — são coisas diferentes, Tesla é uma linha da própria NVIDIA) está em
`docs/inventario-maquinas.md`, levantado via `sinfo -N -o "%N %P %G"` em 2026-09-07. Resumo: `lunaris`/
`sirius` para AMD/ROCm; `blaise`/`hype5`/`draco1-7` (partição `shared`) para NVIDIA Tesla.

**AMD (`lunaris`): campanha formal concluída** (2026-09-07). Sequência completa: smoke test (job 819607,
compilação `hipcc`/preflight/piloto N=10 com sucesso) → decisão de N=50 (piloto mostrou CoV de pior caso
14,26%, bem acima do observado nas máquinas NVIDIA — justificativa completa em `docs/metricas.md`, seção
"Número de repetições") → campanha formal (job 819647, N=50, submetida com o comando abaixo). Resultado:
1000 medições, todas `operation_status=OK`, 19/20 condições dentro da meta de precisão de 5% (pior caso
5,47%), maior eficiência de PCIe de pico entre as 6 máquinas já medidas (~87%) — ver
`analysis/resultados-comparativos.md`.

**Comando usado para submeter a campanha formal AMD** (via o gerador, não editar `jobs/*.slurm`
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

Nós "Tesla" (`blaise`, `hype5`, `draco1-7`): ainda sem piloto ou campanha formal executados — único
fabricante/classe pendente no inventário. O procedimento é o mesmo: piloto curto (N≈10) → decidir N via
`docs/metricas.md` → submeter com este mesmo gerador, trocando `--partition` e `--repetitions`.
