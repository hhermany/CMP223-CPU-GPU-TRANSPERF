# Metodologia

A técnica principal é medição em sistema real.

O objeto principal é a transferência H2D entre RAM e memória da GPU usando memória host pinned/page-locked.

D2H é coletada como caracterização complementar.

Para cada tamanho:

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
11. verificar a integridade nas transferências D2H.

A sincronização anterior à medição evita associar trabalho pendente de uma operação anterior à observação atual.

Não é adicionada uma chamada `cudaDeviceSynchronize()` dentro da janela cronometrada.

A janela medida corresponde à chamada bloqueante `cudaMemcpy`.

Os níveis de tamanho são randomizados uma vez por campanha com seed registrada.

Todas as repetições de um determinado tamanho são concluídas antes do próximo nível.

A direção executada primeiro alterna entre repetições.
