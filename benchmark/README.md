# Benchmark

O benchmark mede transferências bloqueantes H2D e D2H, desenho fatorial B x M x
D x K (ver `docs/desenho-experimental.md`): tamanho da transferência (B),
memória host pageable ou pinned/page-locked (M), direção H2D/D2H (D) e
granularidade — em quantas chamadas de cópia o mesmo total B é dividido (K).

Duas variantes de código-fonte implementam exatamente o mesmo protocolo experimental
(mesma interface de linha de comando, mesmo esquema de colunas no CSV de saída),
uma por fabricante de acelerador:

| Fonte | Fabricante | API | Binário esperado por `scripts/coletar_campanha.py` |
|---|---|---|---|
| `gpu_transfer_benchmark.cu` | NVIDIA | CUDA (`cudaMemcpy`) | `gpu_transfer_benchmark` |
| `gpu_transfer_benchmark_hip.cpp` | AMD | ROCm/HIP (`hipMemcpy`) | `gpu_transfer_benchmark_hip` |

A escolha de qual fonte compilar/executar em cada nó do PCAD é feita automaticamente
pelo job Slurm (`jobs/pcad_transfer_formal.slurm`), que detecta `nvcc` ou `hipcc`
no `PATH` do nó alocado sem exigir intervenção manual — ver `docs/metodologia.md`.

## Compilação

NVIDIA/CUDA:

```bash
nvcc -O3 -std=c++17 gpu_transfer_benchmark.cu -o gpu_transfer_benchmark
```

AMD/ROCm:

```bash
hipcc -O3 -std=c++17 gpu_transfer_benchmark_hip.cpp -o gpu_transfer_benchmark_hip
```

## Uso

Idêntico para as duas variantes:

```bash
./gpu_transfer_benchmark REPETITIONS WARMUP SEED \
    [--memory-modes MODE [MODE ...]] [--k-levels K [K ...]] \
    [--sizes] BYTES [BYTES ...]
./gpu_transfer_benchmark_hip REPETITIONS WARMUP SEED \
    [--memory-modes MODE [MODE ...]] [--k-levels K [K ...]] \
    [--sizes] BYTES [BYTES ...]
```

`--memory-modes` aceita `pageable` e/ou `pinned` (default: `pinned`, igual ao
comportamento anterior a este desenho). `--k-levels` aceita um ou mais
inteiros positivos (default: `1`, igual ao comportamento anterior). Toda
combinação (bytes, k) deve ser exatamente divisível — o benchmark recusa
rodar (exit 2) se algum par (bytes, k) tiver resto, em vez de fatiar de forma
desigual ou pular condições em silêncio.

**`--sizes` é opcional, mas use-a sempre que `--memory-modes` ou
`--k-levels` também forem usadas.** Sem ela, um tamanho é simplesmente
qualquer valor depois de SEED que não seja reconhecido como flag — o que
funciona sem ambiguidade quando não há nenhuma flag antes dos tamanhos, mas
fica ambíguo se `--k-levels` vier logo antes deles: como as duas coisas são
só listas de inteiros positivos, o parser não sabe onde `--k-levels` termina
e onde os tamanhos começam, e acaba absorvendo os tamanhos como se fossem
mais níveis de k — sem nenhuma mensagem de erro (o benchmark só sai com
código 2, silenciosamente, porque nenhum tamanho sobrou para medir).
`scripts/coletar_campanha.py` sempre passa `--sizes` explicitamente por esse
motivo, desde a rodada 14.

A saída CSV vai para stdout e os metadados da execução vão para stderr. O
esquema de colunas do CSV (`gpu_name,pci_bus_id,host_memory,bytes,k,direction,
repetition,order_in_repetition,elapsed_ms,GBps,operation_status,
integrity_status`) é idêntico entre as duas variantes — isso é o que permite
que `scripts/coletar_campanha.py` e `analysis/analisar_campanhas.py`
processem campanhas NVIDIA e AMD sem nenhuma alteração, bastando apontar
`--benchmark` para o binário correspondente.

**Nota de compatibilidade:** CSVs de campanhas coletadas antes deste desenho
(colunas `...,host_memory,bytes,direction,...`, sem coluna `k`, e
`host_memory` sempre `pinned`) usam um esquema mais antigo, com uma coluna a
menos. Eles não devem ser misturados com CSVs do novo esquema na mesma
análise sem uma conversão explícita — ver `analysis/analisar_campanhas.py`.

## Verificação pendente (AMD/ROCm)

O código de `gpu_transfer_benchmark_hip.cpp` foi escrito espelhando exatamente
a lógica já validada em `gpu_transfer_benchmark.cu` (mesma ordem de operações,
mesma janela cronometrada, mesma verificação de integridade), usando a
correspondência de API HIP/CUDA documentada no cabeçalho do arquivo. Ele ainda
**não foi compilado nem executado em hardware AMD real** — não há GPU AMD
disponível no ambiente onde este código foi escrito. Antes da primeira
campanha de validação em um nó AMD do PCAD:

1. Compilar com `hipcc` no nó alocado e verificar que não há erro de compilação.
2. Rodar um smoke test curto (ex.: `repetitions=1 warmup=0`, poucos tamanhos),
   igual ao já feito para CUDA em `reproducibility/pcad-poti4-smoke-test-2026-09-05.md`,
   e registrar o resultado em `reproducibility/`.
3. Conferir se `hipDeviceGetPCIBusId` retorna um identificador no formato
   esperado pelo preflight (`scripts/gpu_transfer_preflight_rocm.sh`).
