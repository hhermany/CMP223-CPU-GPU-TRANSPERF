# Campanha piloto PCAD — poti4

## Identificação

- Job Slurm: `819536`
- Data: `2026-09-06`
- Nó: `poti4`
- GPU: NVIDIA GeForce RTX 4070
- PCI bus ID: `0000:01:00.0`
- CUDA toolkit: 12.4.131
- Commit: `a3b661cc4a2dbc430af47d0269bec58838caf9cc`

## Configuração

- Direções: H2D e D2H
- Tamanhos: 1 KiB a 256 MiB
- Repetições: 10 por tamanho e direção
- Warmup: 2
- Total de medições: 200
- Status da operação: 200 `OK`
- Checksums: validados com `sha256sum -c checksums.sha256`

## Resultados agregados

| Tamanho | H2D média (GB/s) | D2H média (GB/s) |
|---:|---:|---:|
| 1 KiB | 0.301 | 0.301 |
| 4 KiB | 1.114 | 1.133 |
| 16 KiB | 3.209 | 3.821 |
| 64 KiB | 10.190 | 10.380 |
| 256 KiB | 17.737 | 18.832 |
| 1 MiB | 21.839 | 23.693 |
| 4 MiB | 23.297 | 25.223 |
| 16 MiB | 23.447 | 25.766 |
| 64 MiB | 23.866 | 25.408 |
| 256 MiB | 23.900 | 26.206 |

## Observações

- H2D estabilizou em aproximadamente 23.9 GB/s para tamanhos grandes.
- D2H estabilizou em aproximadamente 26.2 GB/s para tamanhos grandes.
- O preflight registrou `PASS`.
- O pacote de evidências foi gerado em `campaigns/pcad-poti4-job819536_20260906T200927Z.tar.gz`.
