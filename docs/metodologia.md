# Metodologia

A técnica principal é medição em sistema real.

O objeto de estudo são transferências entre RAM e memória da GPU. O benchmark
mede H2D e D2H usando memória host pinned/page-locked, sem executar kernel
computacional dentro da janela de medição.

Para cada tamanho e direção:

1. alocar memória host pinned com `cudaMallocHost`;
2. alocar memória device com `cudaMalloc`;
3. inicializar os buffers fora da região medida;
4. realizar aquecimentos não registrados;
5. sincronizar antes da observação;
6. iniciar o relógio monotônico;
7. executar uma chamada bloqueante `cudaMemcpy`;
8. parar o relógio após o retorno da chamada;
9. calcular o throughput efetivo;
10. registrar a observação;
11. verificar a integridade de D2H fora da janela cronometrada.

A sincronização anterior à medição evita associar trabalho pendente de uma
operação anterior à observação atual.

Não é adicionada uma chamada `cudaDeviceSynchronize()` dentro da janela
cronometrada.

A janela medida corresponde ao tempo de parede da chamada bloqueante
`cudaMemcpy`. Ela não inclui alocação, inicialização, aquecimento, sincronização
anterior, verificação, compactação ou coleta de metadados.

A direção executada primeiro alterna entre repetições.

A campanha piloto agrupou repetições por tamanho após uma randomização única da
lista de tamanhos. Antes da campanha formal, a ordem dos tamanhos será definida
de forma determinística pela seed e distribuída ao longo das repetições para
reduzir confusão entre tamanho e posição temporal na campanha.
