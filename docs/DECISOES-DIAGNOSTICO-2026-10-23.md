# Decisões após diagnóstico de estado — 23/10/2026

Os 24 braços/baterias foram concluídos. Três blocos por plataforma; contrastes exploratórios individuais. Percentuais positivos indicam maior latência. Não aprovar equivalência/overhead zero por ausência de significância.

| Plataforma | Contraste | Condições | Mínimo % | Máximo % | IC individuais excluem zero |
|---|---|---:|---:|---:|---:|
| lunaris | binding_observed | 32 | -22.907 | 0.630 | 3 |
| lunaris | binding_unobserved | 32 | -22.944 | 1.360 | 0 |
| lunaris | observer_bound | 32 | -4.082 | 1.748 | 1 |
| lunaris | observer_unbound | 32 | -3.966 | 6.788 | 1 |
| poti2 | binding_observed | 32 | -0.654 | 4.014 | 3 |
| poti2 | binding_unobserved | 32 | -0.633 | 1.481 | 5 |
| poti2 | observer_bound | 32 | -1.420 | 1.597 | 1 |
| poti2 | observer_unbound | 32 | -2.528 | 1.801 | 0 |

Contagem de intervalos não é decisão por teste múltiplo e não seleciona quais dados remover. binding = primeira CPU permitida; observer = amostragem periódica de estado. O efeito de binding observado não se transporta automaticamente à política NUMA próxima da GPU.

## Encaminhamento científico

1. Manter observador periódico e trace fora da janela principal. Registrar snapshots pre/post e diagnosticar separadamente; não alegar custo nulo.
2. Não adotar primeira CPU permitida como política universal. Selecionar CPU e memória segundo topologia real exige novo piloto do protocolo se mudar a política.
3. Preservar a questão de desempenho sob ordem randomizada. Associação com predecessor não equivale a última operação de GPU; investigar prospectivamente antes de qualquer conclusão causal.
4. Não transportar J9/J20 das médias anteriores para outra política/estimando. Três jobs dão planejamento incerto; documentar precisão e sensibilidade antes de liberar decisão formal.
5. Cobertura técnica9/11 não basta para dimensionar todas as plataformas: sete possuem somente piloto de coberturaJ1. Nenhum resultado foi excluído.
