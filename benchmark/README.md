# Benchmark

O benchmark mede transferências bloqueantes H2D e D2H usando memória host pinned/page-locked.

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
./gpu_transfer_benchmark REPETITIONS WARMUP SEED BYTES [BYTES ...]
./gpu_transfer_benchmark_hip REPETITIONS WARMUP SEED BYTES [BYTES ...]
```

A saída CSV vai para stdout e os metadados da execução vão para stderr. O
esquema de colunas do CSV é idêntico entre as duas variantes — isso é o que
permite que `scripts/coletar_campanha.py` e `analysis/analisar_campanhas.py`
processem campanhas NVIDIA e AMD sem nenhuma alteração, bastando apontar
`--benchmark` para o binário correspondente.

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
