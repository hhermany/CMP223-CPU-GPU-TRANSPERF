# Conferência final da Etapa 3 (29/11/2026)

Feita sobre o commit `f4bf69b` (branch `etapa3`, PCAD e GitHub iguais), o build 841833 (campanha 3, `AUDITORIA_NUMEROS_OK`), o teste da cópia limpa 841832 (`COPIA_LIMPA_REPRODUZ_OK`), o caderno renderizado no job 841835 (`CADERNO_OK`), o relatório compilado (0 referências indefinidas) e o deck de 8 slides. Fontes conferidas: `Projeto.pdf` (enunciado), e-mail do Lucas de 24/11, anotações das aulas, `docs/regras/`, `entrega-e3/CHECKLIST.md` e o registro do revisor (`~/cmp223-revisao/ACHADOS.md`).

Legenda: **✔** feito e conferido · **⏳** feito, aguardando revisão ou um passo final · **✗** falta · **👤** depende do Henrique.

## 1. O que falta, por dono

| Dono | O que falta | Prazo sugerido |
|---|---|---|
| 👤 Henrique | Escrever a interpretação nos campos "Interpretação do autor" do caderno (`entrega-e3/caderno/caderno-e3.Rmd`, 12 campos com perguntas-guia) | até 06/12 |
| 👤 Henrique | Assumir ou reescrever a seção 07 (Conclusões; hoje é rascunho de agente) e escrever o item 5 da seção 09 (Uso de IA: o que leu, conferiu e decidiu) | até 06/12 |
| 👤 Henrique | Parágrafo de interpretação na 05a (média, mediana e forma), hoje marcado `\rascunho` | até 06/12 |
| 👤 Henrique | Cortar o relatório para no máximo 15 páginas sem as referências (hoje o texto vai até a página 17) | até 08/12 |
| 👤 Henrique | Duas decisões da seção 5 (branch padrão do GitHub; onde enviar o pacote, por causa do tamanho) | esta semana |
| 👤 Henrique | Pedir ao Codex a revisão de tudo depois de 22/11 (texto pronto em `docs/PEDIDO-REVISAO-CODEX-20261128.md`) | já |
| 👤 Henrique | Trazer as anotações da Aula de 30/11 (encontro 25) | 30/11 |
| 👤 Henrique | Ensaiar com cronômetro (10 min, 8 slides) e decorar a cola da seção 6 | 10 a 13/12 |
| 👤 Henrique | Enviar ao Moodle (até 13/12, 23:59) e apresentar (14 ou 16/12) | 13/12 |
| Claude | Depois da Aula de 30/11: conferir a alocação de variação (Aula 25) e ajustar o relatório se a aula pedir | 30/11 |
| Claude | Corrigir o que a revisão do Codex apontar, citando o R-NNN no commit | contínuo |
| Claude | ✔ Slides: texto maior nas figuras dos slides 2 e 4, slide 7 em 14 pt, 6 itens de IA no slide 8 (29/11) | feito |
| Claude | Depois do seu texto: build, compilar o PDF, `report/relatorio.pdf` no Git, `empacotar_etapa3_final.sbatch` e conferir `PACOTE_OK` | 10 a 12/12 |
| Codex | Revisar os commits desde 22/11 (R-017 a R-020 estão corrigidos e esperam fechamento) | já |

## 2. Requisitos do enunciado para a Etapa 3 (`Projeto.pdf`, seções 4 e 5)

| Requisito ou critério (peso) | Estado | Evidência |
|---|---|---|
| Req. 1: descrição detalhada do ambiente, ferramentas e métodos (DESC 2) | ✔ | relatório 3 e 4; tabela dos 11 hosts do pior para o melhor enlace; tabela dos fatores; diagrama D1 |
| Req. 2: resultados finais com gráficos, tabelas, métricas, comparações (RESUL 6) | ✔ | F10 (tempo dos 11 hosts em 3 tamanhos, IC95%, cada job como ponto), F5, F8, ranking das 160 condições (A1, A10), diferenças G1 a G3 |
| Req. 3: discussão crítica, interpretação, validação, limitações (DISC 2) | ⏳👤 | seção 06 e 06a existem; a interpretação é do autor (05a e caderno) |
| Req. 5: conclusões e recomendações com implicações práticas (CONCL 4) | ⏳👤 | seção 07 é rascunho de agente: o autor assume ou reescreve |
| REPRO 4: cadernos, scripts, código | ✔ | `construir.sbatch` (um comando), cópia limpa 841832 reproduz, pack Guix e sbatch no Git, pacote testado (PACOTE_OK 841385) |
| DOE 4: código que produz o projeto | ✔ | `analysis/projeto_experimental.R`, sementes registradas, 160 condições sorteadas a cada repetição, J por host por piloto |
| LIT 4: análise com interpretação humana | ⏳👤 | caderno completo com 12 campos para o autor; sem esse texto o critério fica fraco (foi 4 na E2) |
| BOAS 4: controle experimental | ✔ | verificação R1/R2 no próprio job (57 de 485 reprovados e repostos), nó exclusivo, CPU fixada, estado do host gravado, aquecimento à parte |
| DSBOX 4: ferramentas modernas de ciência de dados | ✔ | R/tidyverse em `entrega-e3/R/`, RMarkdown, Guix, Slurm |
| ARTE 4: visualizações | ✔ | `docs/regras/auditoria-eixos.md`: zero na origem, grandeza medida no eixo, ordem do enlace, IC; F2z é a única exceção, declarada |
| STAT 4: sumários, comparação de alternativas | ✔ | histograma antes da média, média e mediana com COV e SIQR, IC t por job, Welch com Holm, diferença no mesmo job |
| MODEL 2: modelos lineares | ⏳ | `R/modelo.R` (WLS, IC, resíduos M1 a M4, predição, interação com o host, alocação de variação); Aula 25 a confirmar em 30/11 |
| REV 4: contextualização e introdução | ✔ | seções 1 e 2 (Hockney, Jain, Kalibera, Georges, Hoefler, Pinto) |
| FORM 2: template ACM | ⏳👤 | acmsmall compila sem erro; ainda há 2 marcas `\rascunho` (05a e 09), que somem com o texto do autor |
| RELAT 6: qualidade geral | ⏳👤 | depende do corte para 15 páginas e do texto do autor |
| APRES 4: apresentação | ⏳ | 8 slides na identidade da E2, take away no 1º e no último, slide de dificuldades; falta ensaio cronometrado |
| OPIN 10 | 👤 | domínio na sabatina: seção 6 |
| Relatório no template ACM Primary Article 2.14, `sample-acmsmall` | ✔ | `report/relatorio.tex` |
| Uso de IA documentado no relatório **e na apresentação**, com os 6 itens | ⏳ | relatório: seção 9 com os 6 itens (falta o item 5 do autor); slide 8 com os 6 itens em uma linha cada (29/11) |
| Entrega: um .tgz com a integralidade do diretório de trabalho | ⏳ | `scripts/empacotar_etapa3_final.sbatch` (git archive do commit, hashes, reexecução, conferência das citações); ver decisões D2 e D3 |

## 3. Feedback do Lucas sobre a Etapa 2 (e-mail de 24/11 e sabatina)

| O que ele apontou | O que foi feito na E3 | Estado |
|---|---|---|
| DIFF 0: esperava um slide de dificuldades | slide 7 "Dificuldades e soluções" (problema → solução → arquivo) e seção 06a | ✔ |
| REPRO 6: pack Guix e script Slurm citados nos slides não estavam no pacote | pacote = `git archive` do commit inteiro (6.509 arquivos no teste 841385, contra 52 na E2), com `reproducibility/guix-pack-832008/`, os 35 `.sbatch`, dados brutos e o pack de 502 MB; `conferir_citacoes_pacote.py` reprova o pacote se faltar um arquivo citado | ✔ (refazer no fim) |
| LITERAL 4: slides citam RMarkdown, mas o .Rmd não estava | `entrega-e3/caderno/caderno-e3.Rmd` no Git e no pacote, renderizado pelo build; 9 `.Rmd` no total | ✔ arquivo · ⏳👤 interpretação |
| PRES 6: fonte pequena, informação densa | 8 slides, texto entre 14 e 20 pt em todos (slide 7 passou de 13 e 11 para 14 pt em 29/11); figuras dos slides 2 e 4 refeitas em versão de slide com letra maior (D1s, F10s) | ✔ |
| PRES 6: afirmações sem respaldo no repositório | cada dificuldade e cada número do slide aponta para um arquivo; números do relatório só por macro (`AUDITORIA_NUMEROS_OK`) | ✔ |
| "Por que tem uma linha horizontal em 1?" (era razão 1×) | nenhuma razão em eixo nem linha em 1 (conferido nos scripts de figura); comparações por diferença | ✔ |
| "Qual é a placa que copia mais rápido?" | resposta no slide 1, 4 e 8 e na cola (seção 6) | ✔ · 👤 decorar |
| "Relaxe na apresentação" | ensaio cronometrado | 👤 |
| O GitHub mostrava o `main`, parado em 11/09 | **ainda mostra**: `origin/main` = 11/09, 0 `.Rmd`, sem pack Guix | ✗ (decisão D1) |
| README com o passo a passo | README da raiz atualizado em 29/11 para a E3 (onde está cada peça, os três comandos) | ✔ |
| Pedido de reavaliação da E2 (pacote sem o caderno) | o professor respondeu que avalia a entrega da E3 e não reconsidera a E2; por isso a E3 garante tudo no pacote | ✔ registrado em `docs/regras/norte-etapa2.md` |

## 4. Pedidos do Henrique ao longo do trabalho

| Pedido | Estado | Onde |
|---|---|---|
| Todo número sai do pipeline; nada digitado | ✔ | `numeros.R` (389 macros), auditoria no build, cobre corpo e complementar |
| Eixos desde zero; grandeza medida; tamanho como categoria | ✔ | `auditoria-eixos.md`; caderno corrigido em 29/11 (tema comum, histograma desde zero) |
| Sem razão: diferença B − A no mesmo job | ✔ | `R/contrastes.R`, relatório 5.6 a 5.8, slide 6 |
| "Diferença não detectada", nunca "empate" | ✔ | nenhuma ocorrência de "empate" no relatório |
| Os mesmos 11 hosts, na ordem do enlace | ✔ | `hardware-ordem-e-controles.csv` em todas as figuras |
| Slides na identidade da E1/E2, no máximo 8, pergunta de pesquisa | ✔ | deck refeito sobre o da E2; o rejeitado de 21/11 está guardado |
| Relatório com no máximo 15 páginas sem as referências | ✗👤 | texto até a página 17 |
| Registrar os achados com evidência, estado e onde aparecem | ✔ | `docs/ACHADOS-E3.md` (A1 a A13, B1 a B18), seção 10 do caderno, Projeto |
| Responder por que há dois picos | ⏳ | `R/picos.R`, relatório 05a e Figura P1, caderno 5b (A13); aguarda revisão |
| Verificação de cada job no workload, sem IA e sem olho | ✔ | R1/R2, gráficos do job, reposição, testes sintéticos |
| Caderno final | ⏳👤 | completo em 29/11; falta o texto do autor |
| Tudo no Git, sem perder trabalho | ✔ | nenhum dado apagado; jobs reprovados guardados; deck rejeitado guardado |
| Cópia limpa reproduz | ✔ | 841832 |
| Commits sem linhas de coautoria de agente | ✔ | |

## 5. Decisões que precisam do Henrique (com a minha recomendação)

- **D1. O GitHub ainda mostra o `main` de 11/09.** O `main` não é ancestral do `etapa3`, então não dá para avançá-lo sem merge. **Recomendo mudar o branch padrão para `etapa3`** em GitHub → Settings → Branches (30 segundos, não mexe em nenhum commit). Posso fazer isso pelo navegador, se você autorizar.
- **D2. Tamanho do pacote.** O teste de 26/11 gerou 150 MB (principal), 727 MB (dados brutos) e 502 MB (pack Guix). **Recomendo conferir o limite de upload no Moodle**: se o principal não couber, enviar ao Moodle um .tgz com o diretório sem `dados/` e sem o pack, e pôr dados e pack no File Center da RNP (anotação da Aula 13: "Etapa 3 deve ser upada também para o File center da RNP"), com o link e os SHA-256 no README.
- **D3. Histórico do Git no pacote.** O pacote usa `git archive`, que não leva a pasta `.git` (980 MB). O enunciado pede "a integralidade do diretório de trabalho ... com versionamento". **Recomendo acrescentar um `git bundle` do branch `etapa3`** junto dos dados, na RNP, e deixar o link do GitHub no README.
- **P3. Texto pequeno nos slides.** O texto das figuras dos slides 2 e 4 é pequeno no projetor, e o slide 7 usa 13 e 11 pt (a regra é corpo ≥ 14 pt). **Recomendo** gerar versões de slide das figuras com texto maior (já existem F1s, G1s e outras no mesmo padrão) e cortar texto do slide 7 para caber em 14 pt.
- **P4. Uso de IA na apresentação.** O enunciado pede a declaração "no relatório final e nas apresentações". **Recomendo** uma faixa no slide 8 com os 6 itens em uma linha cada, sem slide novo.
- **P5. Figura dos dois picos no corpo.** Custa cerca de meia página. **Recomendo manter no corpo**, porque responde a uma pergunta direta do professor; o corte sai da Discussão e das Conclusões.

## 6. Cola dos achados para a apresentação (decorar)

Base: campanha 3 (22 a 24/11), jobs aprovados. Cada número sai de `entrega-e3/tabelas/` (arquivo entre parênteses).

### A resposta que faltou na E2: qual placa copia mais rápido?

"**Depende do tamanho da cópia.** Com memória pinned, da CPU para a GPU, numa chamada: **Poti2 de 1 KiB a 64 KiB** (3,60 µs em 1 KiB), **Tupi4 em 256 KiB**, **Grace2 de 1 MiB a 16 MiB** (49,2 µs em 1 MiB) e **Sirius de 64 MiB a 256 MiB** (9,59 ms em 256 MiB, 28,0 GB/s)." (`ranking-host-condicao.csv`)

- **Por quê:** em cópias pequenas manda o custo fixo de cada chamada; em grandes, a largura do enlace (Gen4 ×16).
- **As AMD são o extremo:** Lunaris e Sirius são as mais lentas em 1 KiB (cerca de 41 µs) e as mais rápidas em 256 MiB.
- **Se perguntarem da outra direção:** da GPU para a CPU, com pinned, de 1 MiB a 256 MiB quem lidera é a Lunaris.
- **Nas 160 condições:** Poti2 é 1ª em 86, Grace2 em 23, Lunaris em 23, Tupi4 em 16 e Sirius em 12. Beagle, Draco3, Blaise, Cidia, Hype5 e Saude não lideram nenhuma (`lideres.csv`).
- **O 1º se distingue do 2º?** Em 134 das 160 condições, sim; nas outras 26 a diferença não foi detectada (não é empate) (`decisoes-ranking.csv`).

### Slide por slide: a frase e o número

| Slide | Frase | Número para ter na ponta da língua |
|---|---|---|
| 1 | A pergunta é a da proposta; a resposta direta é "depende do tamanho". | as quatro faixas acima |
| 2 | 11 máquinas, 160 condições sorteadas a cada repetição, 30 vezes por job; a réplica é o job. | de 9 a 115 jobs aprovados por máquina, dimensionados por piloto |
| 3 | Cada job é conferido no próprio nó, por conta, não por olho nem por IA. | 57 de 485 reprovados (11,8%) e repostos; meta de ±5% em 1.751 de 1.760 combinações |
| 4 | O líder muda com o tamanho. | Poti2 3,60 µs em 1 KiB; Sirius 9,59 ms em 256 MiB |
| 5 | Os resíduos tinham forma: o problema era do modelo, não do experimento; faltava o tamanho de cada pedaço B/K. | modelo com o pedaço: erro menor em 21 de 22 combinações |
| 6 | Pinned compensa no grande; dividir no pequeno custa caro. | pinned economiza de 2,63 a 49,5 ms em 256 MiB (CPU→GPU); até 16 KiB nas NVIDIA a pageable é mais rápida por 0,16 a 1,51 µs; dividir 1 KiB em 64 chamadas custa de 207 µs a 1,31 ms a mais |
| 7 | Seis dificuldades, cada uma com a solução e o arquivo. | |
| 8 | Meça na sua máquina e escolha pelo tamanho; tudo sai de um comando. | `sbatch entrega-e3/construir.sbatch` |

### Perguntas prováveis e a resposta curta

- **"Por que o eixo começa em zero?"** Porque com a origem fora do zero a diferença entre máquinas parece maior ou menor do que é (Aula 19, Jain).
- **"Por que não usou razão?"** Uma razão muda de conclusão conforme a referência (Aula 2, jogos de razão); por isso as comparações são por diferença no mesmo job (Aula 21, blocking).
- **"Por que média e não mediana?"** O total importa (o tempo de cópia soma), e o histograma veio antes. A mediana vai ao lado: o líder é o mesmo nas duas em 157 de 160 condições.
- **"E os jobs reprovados?"** Ficam guardados, não são apagados. Com todos os jobs, o líder é o mesmo em 159 de 160 condições.
- **"Por que algumas distribuições têm dois picos?"** 250 de 1.760 combinações têm dois picos. Em 96, o pico depende da cópia feita logo antes no mesmo job (por exemplo, Tupi4 em 64 KiB, pageable, GPU→CPU, fica 3,2 µs mais rápida depois de uma cópia de 16 MiB ou mais); em 30, cada job fica num pico; em 10, o tempo deriva ao longo do job. Em 114 não achei associação, 59 delas no Hype5. A ordem é sorteada, então a média não tem viés; a causa física não foi testada (`picos-condicoes.csv`, A13).
- **"Por que a Beagle é tão lenta, se tem a mesma GPU da Saude?"** A GPU medida está num slot de 8 lanes Gen2: 3,2 contra 12,0 GB/s. A outra GPU do mesmo nó, num slot de 16, entrega 6,22 (B13).
- **"E a Cidia?"** Entrega 7,3 GB/s em Gen3 ×16. Placa, slot, enlace e afinidade foram descartados; um kernel lendo a memória do host chega a 11,7 GB/s pelo mesmo enlace, então o limite está no motor de cópia. O resto só com os administradores (B11).
- **"Poti2 e Tupi4 caíram de 24 para 18,7 GB/s entre as campanhas?"** Sim. O A/B no mesmo job, com as duas versões do benchmark, deu o mesmo resultado (18,9 e 18,77 GB/s): a causa é o nó, não o código (A6).
- **"O modelo t = c0 + αK + B/β funciona?"** Nas NVIDIA, com pinned, prevê os jobs que não entraram no ajuste com erro mediano de até 9,9%; nas AMD, de 11% a 21%. O que falta é o tamanho do pedaço: o teste registrado confirmou o salto previsto em 2 de 4 hosts NVIDIA, abaixo do critério de 3, então a causa fica "compatível, não confirmada" (A2, A4).
- **"Por que prender o processo numa CPU?"** No Grace2, a cópia pageable GPU→CPU de 256 MiB leva 11,2 ms com a CPU do nó NUMA da GPU e 24,5 ms com a CPU 0 (A10).
- **"Usou IA?"** Sim, Claude Code e ChatGPT/Codex, em autonomia supervisionada: cada resultado em commit, nenhum número sem script, e a interpretação e as decisões são minhas (seção 9 do relatório).

## 7. Trabalho de 29/11 à noite

- **Slides (P3, P4):** versões de slide das figuras com letra maior (`D1s-desenho-slide.png` refeita, `F10s-tempo-3-tamanhos-slide.png` nova, em `entrega-e3/R/diagrama_doe.R` e `competicao.R`); slide 7 em 14 pt; slide 8 com os 6 itens de uso de IA. Deck gerado de novo a partir do build 841913; `validate.py` sem erro.
- **Seção 08 do relatório:** passou a apontar o caderno da E3 (`entrega-e3/caderno/caderno-e3.Rmd`) e os comandos de reprodução; antes apontava só os cadernos da campanha de 28/10.
- **Ensaio do pacote (job do `scripts/ensaio_tamanho_pacote.sbatch`):** pacote principal sem `dados/` = 145 MB; sem `dados/`, `manuscript/` (material da E2 e das calibrações) e `reproducibility/evidence-archives` = 43 MB; histórico do Git (`git bundle` do `etapa3`) = 895 MB, verificado. Os dados brutos (727 MB) e o pack Guix (502 MB) já saem em arquivos separados. Para a decisão D2/D3: se o Moodle aceitar 145 MB, o principal vai inteiro; se não, o principal enxuto (43 MB) vai ao Moodle e o resto (dados, pack, histórico e as duas pastas) à RNP, com o link e os SHA-256 no README.
- **Apoio ao autor:** `docs/PERGUNTAS-GUIA-AUTOR.md` (perguntas e números para 05a, 07, 09 e o caderno) e `docs/PROPOSTA-CORTE-15-PAGINAS.md` (cinco movimentos para o complementar, cerca de 2,3 páginas; o relatório tem 19 páginas e as referências começam na 18).

## 8. O modelo do experimento (30/11, Aula 25)

- Pedido do professor na aula de 30/11: construir o modelo do experimento, explicá-lo e pô-lo na conclusão. Feito: `entrega-e3/R/modelo_final.R`, seção 5.7 "O modelo do experimento", resumo, Figura M9, M8 no complementar, caderno 7b, slide 5 e a frase do modelo no slide 8 (take away).
- Coerência: a seção 07 (rascunho de agente, a ser assumida pelo autor) passou a citar o modelo final no primeiro parágrafo e na recomendação de estimativa de custo; antes citava o modelo de três parâmetros.
- AIC: com o segundo regime de banda na comparação, a contagem das seis classes é feita contra os modelos mais simples, e o regime de banda é julgado à parte pela parcimônia (ganho de previsão desprezível). Corrigido em 30/11 depois de o build 842183 mostrar a contagem trocada.
- Revisão pedida ao Codex: `docs/PEDIDO-REVISAO-CODEX-MODELO-20261130.md`.
