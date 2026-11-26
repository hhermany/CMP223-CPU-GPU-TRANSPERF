# Anotações das aulas × entrega da E3: o que se aplica, onde está e o que falta

Leitura de todas as anotações do autor (pasta "Anotacoes importantes das Aulas", feita em 26/11/2026), do
`Feedback Lucas.docx` (E1) e do e-mail de 24/11. Cada linha foi conferida na peça, não no texto sobre a peça.
A anotação de 18/11 está duplicada (`AULA 18-11` e `AULA 18-11_2`, mesmo conteúdo). Não há anotação de 23/11 nem
de 25/11.

| Anotação (data) | O que pede | Na entrega | Conferido em | Situação |
|---|---|---|---|---|
| E1, feedback oral | É um benchmark: comparar o medido com o que a placa anuncia ("diz x16 ... tu não chega"); lanes, placa e tamanho são o que importa | F5 sem linha de referência até 26/11 | `entrega-e3/R/banda.R` | **Corrigido em 26/11:** tracejado com o teto PCIe de cada host na F5 |
| 14/10 | Gramática dos gráficos: ticks controlados; linhas ao fundo e pontos na frente; toda cor com legenda; legível para qualquer pessoa; facetas só quando ajudam | Linhas antes dos pontos; legenda de cor no topo | F5, F10, G1–G3 | ok. Falta conferir os ticks das figuras novas da campanha 3 |
| 14/10 | O gráfico traz um discurso | Frase que a turma deve tirar, escrita antes de cada figura (regra "Escolha da figura") | `graficos-e-estatistica.md` | ok |
| 16/11 | Take away; os gráficos sustentam a conclusão; 10 min, 6 a 8 slides | Take away por faixa (`nFaixasLider`); gerador com 8 slides | `gerar_slides_e3.py` | slides ainda não gerados com a campanha 3 |
| 16/11 | Tabela dos nós do PCAD do pior para o melhor hardware (lanes, geração, fatores controlados e observados); gráficos na mesma ordem | `tabela-hosts`, `tabela-fatores`; ordem do enlace em todas as figuras | F1, F5, F10 | ok |
| 16/11 | Histograma (forma) antes da média; tipo da variável, significado do total, forma | F2, F2z, F2c; decisão média × mediana pelos três critérios | relatório 5.1 | ok |
| 16/11 | Não usar desvio padrão nos gráficos; toda média com incerteza (IC) | Nenhuma barra de desvio padrão; IC95% em toda média | `grep` nos scripts de figura | ok |
| 16/11 | COV; quantis; sequence plot sempre | COV e SIQR na Tabela de dispersão; gráfico de sequência na verificação de cada job | `dispersao.R`, `verificacao-V2-seq.png` | ok |
| 16/11 | Vale a pena usar a configuração média? | Respondido com dados: não | relatório 5.1, `configuracao-media.R` | ok |
| 16/11 | Boxplot | F3, ao lado do histograma | relatório 5.1 | ok |
| 18/11 | Para concluir com rigor: blocking; diferença com IC; IC cruzando zero = diferença não detectada | G1–G3 (diferença no mesmo job com IC); texto "diferença não detectada" | `contrastes.R` | ok |
| 18/11 | `geom_jitter` para comparar as máquinas; mostrar os experimentos | Média de cada job como ponto em F10/F8 | `competicao.R` | ok (item 23, pronta para revisão) |
| 18/11 | Gerar no workflow os gráficos em R que validam cada experimento | V1–V3 em cada job, com a decisão R1/R2 | item 25 | ok |
| 18/11 | Ver a aula de comparação de hardware (dica do professor) | Aula 21 (comparar alternativas, blocking) aplicada nos contrastes e no ranking | `graficos-e-estatistica.md` | ok |
| Aula 13 | Proveniência: cada figura diz de que experimento vem | Legenda das figuras sem nome da campanha até 26/11 | `entrega-e3/R/tema.R` | **Corrigido em 26/11:** toda legenda termina com "Dados: <campanha>" |
| Aula 13 | Registrar o hardware de cada nó; pinning/NUMA; stdout e stderr por experimento; tudo gerado por script; zip com hash | Preflight e registro por job; afinidade medida à parte; pacotes selados com sha256 | `coleta-e-controle.md` | ok |
| Aula 13 | Etapa 3 também no File Center da RNP (até 50 GB por arquivo) | Não feito | — | **decisão do autor** (o pacote de dados brutos pode ir para lá) |
| Aulas 1, 5 e 9 | Entrega em Git + .tgz com tudo; Guix; DoE detalhado; sementes; interação entre fatores | Pacote com conferência das citações; Guix; plano com sementes; interação host × (K, B) testada (Aula 25) | `empacotar_etapa3_final.sbatch`, `modelo.R` | pacote final ainda não gerado |
| Aula 6 | Pinning de processos; NUMA | CPU fixa; efeito NUMA medido | relatório 3.2 | ok |

## Anotações de 23/11 (encontro 23, Aula 23) e 25/11 (encontro 24, Aula 24), recebidas em 26/11

| Anotação (data) | O que pede | Na entrega | Situação |
|---|---|---|---|
| 23/11 | y em função de x, sem inverter | `lm(tempo ~ k + bytes)` | ok |
| 23/11 | Gráficos com eixos em zero | M3 a M6 a partir de zero; M1 e M2 são resíduos (centrados em zero) | ok |
| 23/11 | `+` acrescenta explicação, `*` é interação; dizer no relatório quais fatores "conversam" | Interações de dois fatores no pipeline (`modelo-interacoes-dois-fatores.csv`); as três maiores citadas na Seção 5 (`nAlocInteracoesTop`); interação host × (K, B) testada | **feito em 26/11** |
| 23/11 | Modelo simples, fácil de explicar | t = c0 + αK + B/β; dois regimes só na memória pageable, quando o teste F e o AIC pedem | ok |
| 23/11 | Mostrar como o IC sai do R (slide 24) | Caderno 7b: `summary(fit)` e `confint(fit)` num host | **feito em 26/11** |
| 23/11 | Heterocedasticidade: marcar o "bom" e o "ruim" e achar o motivo | Peso 1/t² e gráfico escala-locação (M4); o motivo fica para a interpretação do autor com os dados reais | pergunta-guia ao autor |
| 25/11 | Usar o modelo para prever | Intervalo de predição; M5 e M6 | **feito em 26/11** |
| 25/11 | Resíduo com forma = modelo inadequado, falta de controle ou fator não incorporado | Pergunta-guia no caderno 7b; ligação com os dois regimes da pageable e a afinidade NUMA | pergunta-guia ao autor |
| 25/11 | Resíduos pela ordem, um gráfico por máquina (11) | M3 com um painel por host | ok |
| 25/11 | `plot()` dá os 4 gráficos de uma vez | Caderno 7b: `plot(fit)` | **feito em 26/11** |
| 25/11 | Gráfico do slide 20 (IC e predição) para os 11 hosts | M5 (tempo × B, 1 a 256 MiB) e M6 (tempo × K, 1 KiB), um painel por host, no material complementar e no caderno | **feito em 26/11** |
| 25/11 | Plotar tudo antes (amostrar se for muito) | Gráficos de verificação de cada job com todas as medidas | ok |
| 25/11 | Extrapolação pode errar | Texto: o modelo só vale de 1 KiB a 256 MiB e de K = 1 a 64 | ok |
| 23/11 | Aula de 02/12 é remota | — | registrado |
