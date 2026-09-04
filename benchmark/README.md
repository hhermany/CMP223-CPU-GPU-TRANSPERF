# Benchmark

O benchmark mede transferências bloqueantes H2D e D2H usando memória host pinned/page-locked.

## Compilação

```bash
nvcc -O3 -std=c++17 gpu_transfer_benchmark.cu -o gpu_transfer_benchmark
```

## Uso

```bash
./gpu_transfer_benchmark REPETITIONS WARMUP SEED BYTES [BYTES ...]
```

A saída CSV vai para stdout e os metadados da execução vão para stderr.
