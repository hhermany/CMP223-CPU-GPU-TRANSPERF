# Etapa 1 — Proposta do Trabalho Final

## Tema

Medição Experimental do Custo de Transferência de Dados entre RAM e GPURAM.

## Objeto

Custo do serviço de transferência entre a memória principal (RAM) e a memória de GPUs discretas (GPURAM), medido por microbenchmark em plataformas reais do PCAD/GPPD-UFRGS.

H2D (RAM → GPURAM) é o objeto principal. D2H é medido de forma complementar.

## Técnica

Medição experimental em sistema real por microbenchmark com cópias bloqueantes CUDA ou HIP.

A janela cronometrada contém somente as chamadas de cópia. Alocação, inicialização, warm-up, validação e kernels computacionais ficam fora da medição.

## Fatores do desenho

O desenho fatorial completo possui quatro fatores primários:

- B — tamanho total transferido;
- M — memória host: pageable ou pinned/page-locked;
- D — direção: H2D ou D2H;
- K — granularidade: número de chamadas usado para transferir o mesmo volume B.

O produto dos níveis resulta em 160 condições por plataforma e por replicação.

## Métricas

- tempo de transferência;
- throughput efetivo;
- utilização contextual da capacidade de referência do enlace PCIe;
- tempo e throughput D2H como medidas complementares.

Somente transferências válidas alimentam as métricas de desempenho.

## Plataformas

A campanha utiliza as plataformas GPU disponíveis no PCAD, abrangendo NVIDIA/CUDA e AMD/HIP.

Características como GPU, PCIe, CPU, NUMA, software e estado térmico são registradas para contextualização quando observáveis; não são tratadas automaticamente como fatores causais.

## Replicação

Um novo piloto do desenho completo será executado em cada plataforma com 10 observações por condição.

O número de replicações da campanha formal será definido antes da coleta para uma meta de IC95% com erro relativo de até 5%.

## Reprodutibilidade

A execução preserva condição experimental, seed, revisão Git, ambiente, nó/GPU, comandos, logs, dados brutos, manifestos e checksums.

Os artefatos canônicos desta entrega estão em:

- `proposal/etapa1/` — PDF e fontes LaTeX da proposta;
- `presentation/etapa1/` — PPTX e PDF da apresentação.
