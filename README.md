# CMP223 — Transferência RAM–GPU

Projeto de análise de desempenho para medir o custo de transferir dados entre a memória do host (RAM) e a memória da GPU (GPURAM).

## Escopo atual

A campanha principal é um microbenchmark de transferências H2D e D2H. Nenhum kernel é executado no benchmark principal.

- H2D: host → device, RAM → memória da GPU.
- D2H: device → host, memória da GPU → RAM.
- Memória host: pinned/page-locked, alocada com `cudaMallocHost`.
- Métrica principal: throughput efetivo em GB/s.
- Plataforma inicial: NVIDIA GeForce RTX 3060 na VM `Sisyphus`.
- Extensão: outras GPUs e configurações PCIe somente quando houver acesso e evidência medida.

## Estrutura

```text
proposal/       proposta da Etapa 1
presentation/   apresentação
benchmark/      código e instruções do benchmark
campaigns/      campanhas coletadas, cada uma em seu diretório
analysis/       análises posteriores e figuras
reproducibility/manifestos, ambiente e proveniência
docs/           documentação metodológica
pcad/           scripts para execução via Slurm/PCAD
references/     referências consultadas
```

## Execução local

Compilação:

```bash
nvcc -O3 -std=c++17 benchmark/gpu_transfer_benchmark.cu \
  -o benchmark/gpu_transfer_benchmark
```

### Exemplo de campanha piloto

Os parâmetros abaixo correspondem a uma execução piloto e não constituem automaticamente o desenho da campanha formal.

```bash
python3 scripts/coletar_campanha.py \
  --project-root "$PWD" \
  --benchmark ./benchmark/gpu_transfer_benchmark \
  --benchmark-source ./benchmark/gpu_transfer_benchmark.cu \
  --label local \
  --repetitions 30 \
  --warmup 5 \
  --seed 22301 \
  --sizes 1024 4096 16384 65536 262144 1048576 4194304 16777216 67108864 268435456
```

Tamanhos, repetições, aquecimentos e seed da campanha formal deverão ser definidos e justificados antes da coleta utilizada para as conclusões finais.

## PCAD

A execução no PCAD será feita por Slurm. O job deve compilar e executar no nó alocado, usando `$SCRATCH` para arquivos temporários e copiando os artefatos da campanha para `campaigns/` no diretório do projeto ao final.

O usuário não precisa de acesso root para executar o benchmark. Informações não visíveis dentro da VM devem ser registradas como limitações, nunca inferidas.

## Reprodutibilidade

Cada campanha deve preservar:

- CSV bruto;
- stderr do benchmark;
- comando completo;
- commit Git, quando disponível;
- identidade da GPU;
- driver e CUDA;
- PCIe exposto;
- CPU/NUMA visíveis;
- memória e swap;
- ambiente Slurm, quando aplicável;
- manifesto JSON;
- checksums;
- arquivo `.tar.gz`.
