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
`sirius` para AMD/ROCm; `blaise`/`hype5`/`draco1-7` (partição `shared`) para NVIDIA Tesla. Falta apenas
reservar essas partições e rodar a campanha — inclui validar a compilação com `hipcc` no nó AMD real
antes da primeira campanha formal lá.
