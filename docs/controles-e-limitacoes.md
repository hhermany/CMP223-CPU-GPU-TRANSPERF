# Controles e limitações

## Controles possíveis sem root

- manter o código e o comando constantes;
- usar memória pinned em todas as campanhas comparáveis;
- fixar tamanhos, repetições, aquecimento e seed;
- alternar a ordem H2D/D2H;
- executar uma GPU por job;
- registrar driver, CUDA/ROCm, GPU, PCIe exposto, CPU e memória visíveis;
- usar o mesmo esquema de colunas do CSV independente do fabricante do acelerador (NVIDIA/AMD), para comparabilidade direta entre campanhas;
- usar `$SCRATCH` no PCAD para arquivos temporários.

## Informações observadas

- GPU, UUID e PCI Bus ID;
- geração e largura PCIe expostas ao sistema convidado;
- CPU e NUMA visíveis;
- memória e swap;
- virtualização;
- contexto Slurm.

## Informações possivelmente indisponíveis

- slot físico e root port;
- topologia PCIe completa do host;
- placement físico de vCPU em pCPU;
- reserva de CPU/memória no hypervisor;
- carga de outras VMs ou jobs.

A ausência desses dados não impede a campanha. Ela deve ser registrada no manifesto e considerada na interpretação. Os resultados caracterizam a configuração observada pelo job, não necessariamente toda a topologia física do host.
