# Apresentação da Etapa 2 (09 e 11/11/2026): roteiro de 10 slides, cerca de 9 minutos

Rascunho de 02/11/2026. O deck sai deste roteiro na quinta, 05/11, no modelo visual das Etapas 1 e 2, com as figuras de
`report/figuras/`. Cada número vem do relatório (`report/sections/`) ou de `docs/historico/AVALIACAO-ETAPA2-20261102.md`.

| # | Slide | Figura ou tabela | Tempo |
|---:|---|---|---:|
| 1 | Pergunta e objeto | — | 40 s |
| 2 | Projeto experimental e campanhas | tabela de fatores | 60 s |
| 3 | Precisão: a meta foi atingida | `fig-precisao` | 45 s |
| 4 | Resposta em uma tabela | Tabela de resposta (5 fatores) | 60 s |
| 5 | O modelo prevê onde a banda satura | `fig-meia-banda` | 60 s |
| 6 | O sistema importa mais que a GPU | `fig-mesma-gpu` | 60 s |
| 7 | Memória fixada e afinidade NUMA | `fig-pinned-mapa` + número do Grace2 | 60 s |
| 8 | Investigação do Cidia | tabela de hipóteses | 60 s |
| 9 | Dificuldades e o que mudou | 4 linhas da tabela de dificuldades | 45 s |
| 10 | O que falta e reprodutibilidade | — | 30 s |

## Falas

1. **Pergunta.** "Quanto custa copiar dados entre a RAM e a GPU, e do que isso depende? Medi o tempo de cópia visto
   pelo host em onze configurações do PCAD, variando volume, tipo de memória, direção e número de chamadas."
2. **Projeto.** Fatorial de 160 condições, 30 repetições por job em ordem embaralhada. O job é a unidade amostral. Um
   piloto de 220 jobs dimensionou os 442 jobs da formal. Em seguida, quatro campanhas pequenas com plano registrado antes.
3. **Precisão.** "A meta da proposta, IC95% de até 5% da média, foi atingida em 1.750 das 1.760 combinações."
4. **Resposta.** Uma linha por fator. O volume explica 82% da variação; cada chamada custa de 3,4 a 19 µs; a memória
   fixada ganha até 2,9× (NVIDIA) e 6,2× (AMD), mas perde em H2D pequenos nas NVIDIA; a direção importa com memória
   paginável.
5. **Meia banda.** "Com dois números por máquina, o custo fixo e a banda do enlace, o modelo prevê a partir de que
   volume a cópia aproveita o enlace: de 27 KiB a 1,1 MiB. Em 21 de 22 casos, o observado fica entre 0,79 e 1,25 vez
   o previsto."
6. **Sistema.** A mesma GTX 1080 Ti dá 3,2 ou 12 GB/s. RTX 4070, RTX 4090 e L40S, no mesmo Gen4, dão de 23,9 a
   26,3 GB/s. O mesmo chip custa 3,7 ou 8,4 µs por cópia conforme o host.
7. **Memória fixada e NUMA.** Nos volumes grandes, o ganho da fixada depende do host. No Grace2, com memória
   paginável, a CPU no soquete errado deixou a cópia D2H 2,2 vezes mais lenta. "Isso apareceu numa figura, não numa
   regra: por isso está declarado como exploratório."
8. **Cidia.** "Enlace Gen3 ×16, mas só 46% do nominal. Investiguei com hipóteses registradas antes: não é defeito de
   placa nem de slot (as duas GPUs dão o mesmo), o enlace não cai, não há erros de transmissão, e a afinidade NUMA
   explica só 8%. O IOMMU está ativo, mas também em máquinas que chegam a 89% do nominal." **Limite, a título
   informativo:** "como usuário, o `lspci -vvv` responde *access denied*; MaxPayload e MaxReadReq, que podem limitar o
   DMA, só um administrador lê. Fica como pedido aos administradores do PCAD." Não apresentar como pedido formal ao
   professor; o autor decide depois se conversa com ele.
9. **Dificuldades.** Erro no custo por repetição (corrigido, N = 30 mantido); jobs encerrados por tempo não se
   registravam (corrigido e testado); CPU 0 fixa no soquete errado (medido à parte); Poti2 fora do ar.
10. **Falta e reprodutibilidade.** Hype5 e Poti2 nas complementares, IOMMU nos hosts restantes, DOI. "Um script
   reconstrói todos os resultados do relatório a partir dos dados brutos do Git, e eles saem idênticos."

## Perguntas prováveis e respostas curtas

- *Por que a média e não a mediana?* As duas foram calculadas; a mediana atinge a meta em 1.753 combinações.
- *Por que não fixar a frequência?* Sem root no PCAD: foi lida antes e depois de cada job e não variou.
- *O IOMMU é a causa do Cidia?* Não dá para afirmar: está ativo também em hosts rápidos. Falta a leitura administrativa.
- *O NUMA invalida a formal?* Não. É uma condição registrada e medida: pequena com memória fixada (salvo os 8% do
  Cidia), grande só na paginável D2H do Grace2.
