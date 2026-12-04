# Reprodutibilidade

Cada campanha deve resultar em um diretório identificado por host, contexto e data/hora UTC.

`benchmark_source` preserva o código-fonte efetivamente compilado — `.cu`
(NVIDIA/CUDA) ou `.cpp` (AMD/ROCm/HIP), conforme o acelerador detectado
automaticamente pelo job no nó alocado (ver `docs/historico/objeto-e-escopo.md`). A
estrutura do restante do diretório é idêntica para as duas variantes.

```text
campaigns/<campaign_id>/
├── transfer.csv
├── benchmark.stderr
├── benchmark_source.cu | benchmark_source.cpp
├── gpu_identity.txt
├── pcie_query.txt
├── gpu_topology.txt
├── cpu_topology.txt
├── memory.txt
├── swap.txt
├── numa.txt
├── virtualization.txt
├── slurm_environment.txt       # quando aplicável
├── command.txt
├── git_revision.txt
├── manifest.json
└── checksums.sha256
```

Além do diretório, será gerado:

```text
campaigns/<campaign_id>.tar.gz
```

O manifesto registra o que foi observado e as informações que não estavam disponíveis. O Git registra a evolução do código e da documentação; a campanha registra a execução concreta.
