# Metodologia

A técnica principal é medição em sistema real.

O objeto de estudo são transferências entre RAM e memória da GPU. O benchmark
mede H2D e D2H sob dois fatores adicionais controlados pelo protocolo — modo
de memória host (M: pageable ou pinned/page-locked) e granularidade (K: em
quantas sub-chamadas a transferência de `B` bytes é dividida) — ver
`docs/metricas.md`, seção "Fatores e características", para a definição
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

A direção executada primeiro alterna entre repetições.

A ordem do cruzamento completo (tamanho × modo de memória × K) é randomizada
de forma determinística pela seed, a cada repetição, e portanto distribuída
ao longo da campanha (implementado em `benchmark/gpu_transfer_benchmark.cu` e
replicado identicamente em `benchmark/gpu_transfer_benchmark_hip.cpp`; M e K
adicionados nesse sorteio a partir da rodada 12, quando os dois fatores foram
implementados). Isso reduz a confusão entre condição experimental e posição
temporal na campanha — o mesmo raciocínio que já se aplicava só a tamanho
antes de M e K existirem. A campanha piloto original (histórico, antes desta
correção) havia agrupado repetições por tamanho após uma única randomização
da lista de tamanhos — ver `docs/desenho-experimental.md` para o registro
dessa limitação do piloto.

## Correspondência de API entre as variantes CUDA e HIP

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

Nenhuma outra decisão de desenho (ordem dos tamanhos, alternância H2D/D2H,
janela cronometrada, verificação de integridade, esquema de colunas do CSV)
difere entre as duas variantes.
