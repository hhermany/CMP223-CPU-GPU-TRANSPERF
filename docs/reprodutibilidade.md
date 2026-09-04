# Reprodutibilidade

Cada campanha deve resultar em um diretório identificado por host, contexto e data/hora UTC.

```text
campaigns/<campaign_id>/
├── transfer.csv
├── benchmark.stderr
├── benchmark_source.cu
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
