# Métricas e gráficos: revisão do checklist recebido

Fonte: `Check-list-good-graphics-tableau-en.pdf`, uma página, recebida em 26/10/2026. Texto e página renderizada conferidos. O documento avalia apresentação gráfica; não escolhe métricas ou quantidade de jobs.

## Respostas do benchmark

| Resposta | Definição | Uso e unidade de replicação |
|---|---|---|
| Latência até conclusão | Tempo do host entre início das K chamadas e fim da sincronização final | Principal: média interna/job e média com pesos iguais entre jobs, por condição; ms ou µs |
| Banda efetiva agregada das janelas | Soma de B/soma dos tempos de cópia | Derivada; GB/s decimal; identificar que aquecimento/preparação não entram no denominador |
| Dispersão | Desvio, CV, quantis, mínimo/máximo e distribuição | Descritiva; distinguir dentro e entre jobs |
| Precisão | Semi-amplitude do IC/média | Individual95%/5%; usar J−1 graus de liberdade para médias de jobs, sob os pressupostos |
| Custo experimental | Duração total Slurm e solicitações das APIs | Planejamento de recursos; não é latência da cópia, tráfego PCIe físico ou custo monetário |
| Integridade | Status e detecção dos casos de falha especificados | Critério funcional; testes adversariais fora da base de desempenho |

Média de taxas B/T, B/média(T) e mediana não são intercambiáveis. A linha de CSV GBps não deve ser automaticamente promediada e rotulada como taxa agregada. Comparar pinned/pageable ou K com razões/diferenças exige incerteza do contraste; contar pares em que um é menor é apenas resultado descritivo. ICs individuais que se sobrepõem não constituem um teste das diferenças.

## Aplicação do checklist

| Item recebido | Aplicação neste trabalho | Evidência/critério |
|---|---|---|
| Gráfico adequado à natureza dos dados | Histograma/ECDF para distribuição; pontos/ordem para extremos e deriva; fatores em eixos apropriados | Histograma não substitui sequência; efeito médio não é distribuição |
| Construção/interpolação explícita | Barras são contagens/massas; pontos de sequência apenas unidos em ordem; ajuste identificado separadamente | Nenhuma curva desenhada para fazer os dados caberem |
| IC visível ou fornecido | Nova figura de uma condição comum tem média e IC95% entre jobs; J3/J2/J3 identificados | `media-ic-1KiB.csv`; limites t condicionais, sem promoção à coleta formal |
| Classes adequadas | Sturges6 classes para o exemplo Draco; FD449 mostra instabilidade de bins com N30; ECDF acompanha o companion | Limites/contagens exportados; sem remoção do extremo0,600964ms |
| Histograma0–1 | Altura é massa da classe, soma1 | Não chamar densidade de probabilidade por classe; larguras iguais no exemplo |
| Legibilidade tela/P&B | Arial, paleta azul/laranja/cinza, símbolos de ponto diferentes, poucas séries | Legendas e unidades; evitar depender só de cor |
| Eixos/escalas/origem | Quantidade e unidade; barras partem de0; repetição começa em1 por ser índice | Se usar log B ou T, explicitar e não introduzir quebra escondida |
| Mesma escala para comparação | Grupos comparados no mesmo painel usam escala comum | Evitar comparar alturas de painéis com limites diferentes sem indicação |
| Menos de6 curvas | Quatro séries no gráfico de sequência, três na média com IC | Legenda nomeia direção/memória ou host/J |
| Médias acompanhadas de erro | IC95% entre médias de jobs no novo gráfico; min–max do companion continua identificado como amplitude observada | Não trocar min–max ou DP por “IC” |
| Contexto e texto | Título/nota identificam host, B/M/D/K, N/J, protocolo e caráter preliminar | Texto comenta extremos, precisão, confusões e alcance, não só reconta a figura |

## Figura de média e IC acrescentada

Condição comum v3:1KiB/pageable/D2H/K1; N30 por job. CidiaJ3=7,3995µs±1,6171µs; SaudeJ2=8,3597µs±1,2990µs; SiriusJ3=40,4690µs±0,6523µs. As barras de erro representam `t(.975,J−1) × sd(médias_job)/√J`. Os poucos jobs não permitem validar normalidade/independência; os intervalos são condicionais. Hardware, CPU, driver e backend diferem: a figura não isola efeito causal do modelo de GPU ou da API.

O gráfico é nativo/editável, gerado pela API do Artifact Tool a partir dos valores reconstruídos dos CSVs. Os ICs são representados por segmentos verticais cujos pontos inferior, central e superior são calculados da tabela e conferidos nos caches numéricos do PPTX. Esses pontos são limites/estimativa, não observações adicionais. A opção errorBars do SDK foi rejeitada na revisão porque desaparecia na exportação; não entregamos uma média sem a incerteza prometida. O histograma, a sequência e a contagem de condições precisas mantêm os valores reais já conferidos. Não foram criados pontos sintéticos ou temporizações para melhorar a aparência.
