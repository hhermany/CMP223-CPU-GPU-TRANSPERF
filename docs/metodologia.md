# Metodologia

A técnica principal é medição em sistema real. A escolha decorre da disponibilidade de GPUs e da necessidade de observar o throughput efetivo do caminho host–GPU.

Para cada tamanho e direção:

1. alocar memória host pinned com `cudaMallocHost`;
2. alocar memória device com `cudaMalloc`;
3. inicializar o buffer fora da região medida;
4. executar aquecimentos não registrados;
5. iniciar o relógio monotônico;
6. executar uma chamada bloqueante `cudaMemcpy`;
7. parar o relógio após o retorno da chamada;
8. calcular o throughput;
9. registrar a observação;
10. verificar a integridade da saída nas cópias D2H.

A sincronização anterior à medição impede que trabalho pendente de uma operação anterior seja associado à observação atual. A chamada medida permanece sem uma sincronização adicional dentro da janela, pois o objetivo é medir o custo da chamada bloqueante utilizada.
