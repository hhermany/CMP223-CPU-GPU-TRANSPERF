# Metodologia

A técnica principal é medição em sistema real.

O objeto de estudo são transferências entre RAM e memória da GPU. O benchmark
mede H2D e D2H sob dois fatores adicionais controlados pelo protocolo — modo
de memória host (M: pageable ou pinned/page-locked) e granularidade (K: em
quantas sub-chamadas a transferência de `B` bytes é dividida) — ver
`docs/historico/metricas.md`, seção "Fatores e características", para a definição
formal de M e K como fatores do desenho B×M×D×K. Nenhuma variante executa
kernel computacional dentro da janela de medição.

Para cada combinação de tamanho (B), modo de memória (M), direção (D) e
granularidade (K):

1. alocar memória host conforme o modo M da condição — pageable (`malloc`/`new`) ou pinned via `cudaMallocHost` (NVIDIA/CUDA) ou `hipHostMalloc` (AMD/ROCm);
2. alocar memória device com `cudaMalloc` ou `hipMalloc`;
3. inicializar os buffers fora da região medida;
4. realizar aquecimentos não registrados;
5. sincronizar antes da observação;
6. iniciar o relógio monotônico;
7. executar as `K` sub-chamadas bloqueantes `cudaMemcpy`/`hipMemcpy` que, somadas, transferem os `B` bytes da condição (para `K=1`, uma única chamada com o buffer inteiro — caso idêntico ao protocolo original antes da rodada 12);
8. parar o relógio após o retorno da última sub-chamada;
9. calcular o throughput efetivo como `B` dividido pelo tempo total das `K` sub-chamadas (nunca `K·B`/tempo — o numerador é sempre o total de bytes útil transferido, não multiplicado pelo número de sub-chamadas);
10. registrar a observação;
11. verificar a integridade de D2H fora da janela cronometrada.

A sincronização anterior à medição evita associar trabalho pendente de uma
operação anterior à observação atual.

Não é adicionada uma chamada `cudaDeviceSynchronize()`/`hipDeviceSynchronize()`
dentro da janela cronometrada.

A janela medida corresponde ao tempo de parede da chamada bloqueante
`cudaMemcpy`/`hipMemcpy`. Ela não inclui alocação, inicialização, aquecimento,
sincronização anterior, verificação, compactação ou coleta de metadados.

A ordem do cruzamento completo (tamanho × modo de memória × K × direção) é
randomizada de forma determinística pela seed, a cada repetição, e portanto
distribuída ao longo da campanha (implementado em
`benchmark/gpu_transfer_benchmark.cu` e replicado identicamente em
`benchmark/gpu_transfer_benchmark_hip.cpp`; M e K adicionados nesse sorteio a
partir da rodada 12, quando os dois fatores foram implementados; D — a
direção — adicionada a partir de 2026-09-10). Isso reduz a confusão entre
condição experimental e posição temporal na campanha — o mesmo raciocínio que
já se aplicava só a tamanho antes de M e K existirem.

**Correção de 2026-09-10 (auditoria de Henrique): a direção agora é sorteada
junto, não mais alternada.** Até a rodada 18, a ordem sorteada cobria só
(tamanho × modo de memória × K); a direção executada primeiro dentro de cada
repetição alternava deterministicamente pela paridade da repetição (repetição
ímpar: H2D primeiro; par: D2H primeiro) — não era um sorteio. Como o projeto
trata D como um fator manipulado do desenho fatorial, na mesma categoria de
B, M e K (ver `docs/historico/metricas.md`, "Fatores e características"), um fator
manipulado cuja ordem de apresentação segue um padrão fixo em vez de um
sorteio é inconsistente com essa classificação — Henrique identificou isso
revisando o código à luz da aula de DoE de 09/09/2026. A correção trata cada
direção como uma condição própria (H2D e D2H passam a ser duas entradas
distintas no cruzamento sorteado, cada uma com sua própria alocação de
buffers), em vez de um par medido dentro da mesma alocação — o que também
elimina a distinção `h2d_first`/`d2h_first` do código. A cópia H2D não
cronometrada que já existia antes de cada condição (para garantir conteúdo
conhecido em uma eventual medição D2H) é reaproveitada sem alteração para
toda condição, D2H ou H2D — ela já era necessária e agora serve de prefill
uniforme para as duas direções.

A campanha piloto original (histórico, antes da correção de M/K/D) havia
agrupado repetições por tamanho após uma única randomização da lista de
tamanhos — ver `docs/historico/desenho-experimental.md` para o registro dessa
limitação do piloto.

## Ordem registrada e réplicas (não confundir com pseudo-repetição)

Cada linha do CSV registra sua posição no sorteio daquela repetição na
coluna `condition_order` (1..C, C = número de condições por repetição —
ver `docs/historico/metricas.md`, "Notação: níveis, condições e repetições"). Essa
coluna existe para permitir, na análise, verificar se há deriva sistemática
ao longo de uma repetição (ex.: aquecimento térmico progressivo do
hardware, throttling) — algo que o sorteio de ORDEM já protege de virar viés
sistemático ligado a uma condição específica, mas que só fica visível para
inspeção (gráfico de sequência, autocorrelação) se a ordem realmente usada
for registrada, não só sorteada. Antes desta rodada essa coluna se chamava
`order_in_repetition` e só distinguia posição 1 ou 2 dentro do par H2D/D2H
de uma mesma condição (bytes, memory_mode, k) — sem sentido depois que
direção passou a ser sorteada junto (ver acima); o nome novo, `condition_order`,
reflete que ela agora numera a posição de uma condição completa (B,M,D,K)
dentro do sorteio de C condições da repetição.

**Precisão de vocabulário, também levantada na auditoria de 2026-09-10:**
as `repetitions` deste projeto (repetições de todo o cruzamento B×M×D×K,
sorteadas de novo a cada vez, dentro do mesmo processo/alocação Slurm) são
tratadas como **réplicas/blocos** de um mesmo processo de coleta, não como
"repetições independentes" no sentido estatístico forte (observações
obtidas por processos totalmente distintos — outro job, outra alocação,
possivelmente outro momento). Chamá-las de "repetições independentes" sem
essa ressalva seria uma pseudo-repetição — o mesmo problema que a aula de
DoE de 09/09/2026 ilustrou com o exemplo de temperatura medida repetidas
vezes ao longo de uma evolução temporal, sem controlar o que muda entre uma
medição e a próxima. A coluna `condition_order` (e a coluna `repetition` já
existente) dão à análise a informação necessária para investigar essa
questão diretamente nos dados (deriva dentro de uma repetição, e entre
repetições), em vez de presumir independência sem checar.

O protocolo acima é executado de forma idêntica pelas duas variantes de
benchmark; apenas os nomes de função da API do fabricante mudam:

| Operação | CUDA (NVIDIA) | HIP (AMD) |
|---|---|---|
| Alocação de memória host pinned | `cudaMallocHost` | `hipHostMalloc` |
| Alocação de memória de dispositivo | `cudaMalloc` | `hipMalloc` |
| Cópia bloqueante (operação medida) | `cudaMemcpy` | `hipMemcpy` |
| Sincronização | `cudaDeviceSynchronize` | `hipDeviceSynchronize` |
| Identidade do dispositivo | `cudaGetDeviceProperties` | `hipGetDeviceProperties` |
| PCI Bus ID do dispositivo | `cudaDeviceGetPCIBusId` | `hipDeviceGetPCIBusId` |
| Liberação de memória | `cudaFree` / `cudaFreeHost` | `hipFree` / `hipHostFree` |

Nenhuma outra decisão de desenho (randomização das condições — incluindo
direção, desde 2026-09-10 —, janela cronometrada, verificação de
integridade, esquema de colunas do CSV) difere entre as duas variantes.
