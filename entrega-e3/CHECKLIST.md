# Entrega da Etapa 3: checklist (documento de retomada)

Prazo: Moodle até 13/12/2026. Apresentação: 14 ou 16/12, 10 minutos, 8 slides.

**Estado em 13/12/2026 (noite):** R-030 fechado. O relatório não tem mais nenhum `\rascunho` e o caderno não tem mais
nenhum `[REVISAR]`: o autor aprovou os campos "Interpretação do autor" do caderno (13/12) e declarou concordar com as
Seções 7 (conclusões e recomendações) e 8 (lições de método) do relatório (13/12). Os slides da E3 saíram do Git até a
versão final (commit bce7b1d); o PPT final volta ao repositório e ao pacote antes da entrega. As linhas de R-030 abaixo
são o registro histórico.

**Para retomar o trabalho, leia este arquivo e `CONFERENCIA-FINAL.md` (conferência completa de 29/11: enunciado, feedback do Lucas, pedidos do autor, pendências por dono e a cola dos achados para a apresentação).** Ele diz o que já está pronto, o que falta, em que ordem e com que
base (aula ou feedback). Cada lote fechado também ganha uma entrada datada em `docs/CADERNO-ETAPA3-PILOTO-P20.md`.

Tudo o que vai para a entrega fica nesta pasta. Tudo o que é de dados é gerado por um comando:

- `sbatch entrega-e3/construir.sbatch [dir-campanha]`: tudo, a partir dos dados brutos;
- `sbatch entrega-e3/complementos.sbatch [dir-campanha]`: só os itens 12 a 19, sobre uma verificação já feita;
- `sbatch entrega-e3/testar-copia-limpa.sbatch`: clona o Git numa pasta nova, roda tudo e compara as tabelas.

Um item só ganha ✔ quando a peça final existe nesta pasta e foi conferida. Não vale ter só um texto sobre ela.

## Peças

| # | Peça | Base | Arquivo | Estado |
|---|---|---|---|---|
| 1 | Gráfico central: ranking dos 11 hosts, tempo desde zero, IC95%, ordem de hardware | Feedback E2; Aula 19 | `figuras/F1-ranking-pinned-H2D-K1.pdf`, atlas `figuras/A1-ranking-todas-condicoes.pdf` | ✔ campanha 3, build 841833 · no corpo como F10 (item 33) |
| 2 | Tabelas do ambiente: hosts do pior para o melhor enlace; fatores controlados, observados e não controlados | Anotação de aula | `tabelas/tabela-hosts.tex`, `tabelas/tabela-fatores.tex` | ✔ campanha 3, build 841833 |
| 3 | Média ou mediana: histogramas + 3 critérios + decisão | Aula 20 | `figuras/F2-histogramas-media-mediana.pdf`, `tabelas/decisao-media-mediana.tex` | ✔ campanha 3, build 843000 · parágrafo de 05a redigido pelo construtor (03/12), marcado `\rascunho` para o autor reescrever |
| 4 | Causa das distribuições com dois picos | Aula 22; feedback E2 | — | pronta para revisão (2ff43c7, build 841831): `R/picos.R`, 05a, P1/P2 |
| 5 | Ficha de cada host: 1 KiB, 256 MiB, modelo t = c0 + α·K + B/β, ganho do pinned por blocking | Aula 21 | `tabelas/ficha-hosts.tex` | ✔ · modelo revisto com as Aulas 23 e 24 (`R/modelo.R`: WLS, IC, resíduos M1 a M4, Cook, predição); Aula 25 aplicada e a confirmar depois de 30/11 · pronta para revisão |
| 6 | Precisão por host só com jobs aprovados (meta ±5%) | Aula 21 | `tabelas/precisao-por-host.csv` | ✔ campanha 3, build 841833 · meta em 1.751 de 1.760 |
| 7 | Verificação das medidas: gráficos V1-V4 e taxa de rejeição | Aula 22 | `dados/<campanha>/verificacao-*.png` | ✔ campanha 3, build 841833 · verificação dentro do job: 57 de 485 reprovados e repostos |
| 8 | Caderno final Rmd (código + interpretação do Henrique) | Critério LIT | — | pronta para revisão: `caderno/caderno-e3.Rmd` completo (seções 1 a 10) · campos "Interpretação do autor", take away, recomendações e limitações redigidos pelo construtor (03/12) aprovados pelo autor em 13/12 (marcas `[REVISAR]` retiradas) |
| 9 | Relatório ACM: resposta da E3 integrada, compila sem erro, conciso e completo, **sem limite de páginas** (09/12; a meta de 15 páginas foi retirada) | Critérios RESUL, RELAT, FORM, DISC, CONCL | `report/relatorio.tex` + `report/material-complementar.tex` | pronta para revisão (03/12): corpo em 15 páginas (referências começam no topo da página 16), compila sem referência indefinida; o que saiu foi para o material complementar (23 páginas), sem perda: Holm e G1b, detalhe do pedaço, modelo de 3 parâmetros com os 5 testes e o uso, confiança no ranking, P1, aquecimento, direção por host, configuração média, administração do PCAD. PDF em `report/relatorio.pdf` e `report/material-complementar.pdf` |
| 10 | Slides: refazer com a identidade visual da E1/E2 e a pergunta de pesquisa | Crítica do Henrique, 21/11 | `slides/` | refeitos sobre o deck da E2; 29/11: figuras de slide com letra maior (D1s, F10s), slide 7 em 14 pt, 6 itens de IA no slide 8 · pronta para revisão |
| 11 | Pacote .tgz final conferido numa cópia limpa | Entrega | `scripts/empacotar_etapa3_final.sbatch` | ✔ PACOTE_OK (job 843012, commit 0a5c77d): hashes, dados brutos, citações e PDF incluídos; **o build inteiro refeito no pacote extraído deu as 58 tabelas idênticas** · o pacote final sai depois que o autor tirar as marcas (a trava falha com marcas) |
| 12 | COV, quartis e SIQR junto de toda média e mediana | Aula 20 | `tabelas/tabela-dispersao.tex`, `tabelas/dispersao-host-condicao.csv`, `tabelas/dispersao-por-host.csv` | ✔ campanha 3, build 841833 |
| 13 | Boxplot por host (ao lado do histograma, não no lugar) | Anotação de aula; Aula 20 | `figuras/F3-boxplot-hosts.pdf` | ✔ campanha 3, build 841833 |
| 14 | "Vale a pena usar average configuration?" Resposta com os dados: não | Anotação de aula 16/11 | `tabelas/configuracao-media.tex`, `tabelas/configuracao-media-resumo.csv` | ✔ campanha 3, build 841833 |
| 15 | Aquecimento: efeito na 1ª repetição e sensibilidade sem ela | Aula 22 | `figuras/F4-aquecimento-por-repeticao.pdf`, `tabelas/decisao-aquecimento.csv` | ✔ campanha 3, build 841833 |
| 17 | Comparações por diferença no mesmo job (blocking), nunca por razão: memória, direção e K | Aula 21; feedback E2 (sem razão no eixo) | `R/contrastes.R` → `figuras/G1-*`, `G2-*`, `G3-*`, `tabelas/contraste-*.csv` | ✔ campanha 3, build 841833 · no relatório (seções 5.6 a 5.8) e no caderno (6b) |
| 18 | Seção de dificuldades e soluções no relatório | Critério DIFF (nota 0 na E2) | `report/sections/06a-dificuldades.tex` | ✔ |
| 19 | Caderno final renderizado (código + espaço para a interpretação do Henrique) | Critérios LIT e DSBOX | `caderno/caderno-e3.html` | ✔ renderizado no build (`CADERNO_OK`, build 843000) · textos do autor: ver item 8 |
| 20 | Reprodução numa cópia limpa do Git, com um comando | Critério REPRO (nota 6 na E2) | `testar-copia-limpa.sbatch` | ✔ coberto também pela validação do pacote (job 843012: build refeito no pacote extraído, 58 tabelas idênticas); cópia limpa do Git: job 841832 (28/11) |
| 21 | Robustez do ranking: influência de um job, dependência entre jobs, lista das falhas de precisão | Aulas 21 e 22 | `R/robustez.R` → `tabelas/robustez-*.csv`, `tabelas/precisao-falhas.csv` | ✔ campanha 3, build 841833 · no relatório (5.1) e no caderno (4b) |
| 22 | Histogramas sem compressão pelos extremos (janela do quantil 0,5% ao 99,5%, contagem fora) e sensibilidade a 20 e 80 classes | Aula 19 (largura de classe); Aula 20 | `figuras/F2-*`, `figuras/F2c-*` | ✔ campanha 3, build 841833 |
| 23 | Ranking com os experimentos visíveis: média de cada job como ponto (`geom_jitter`), junto da média e do IC | Anotação de aula de 18/11 | `figuras/F1-*` | pronta para revisão · F10 no corpo (seção 5.1) mostra cada job como ponto, com média, IC95% e 1º grupo (Welch, Holm nos 55 pares); atlas A10 com os 10 tamanhos; commit dc5c2e3 |
| 24 | Declaração de uso de IA com os 6 itens do enunciado, no relatório e na apresentação | `Projeto.pdf`, seção 5.3 | `report/`, `slides/` | rascunho escrito pelo Claude (03/12), marcado em azul (`\rascunho`) para o autor revisar: item 5 (verificação humana) e item 6 atualizado; slide 8 com os 6 itens |
| 25 | Gráficos em R gerados no próprio workflow para validar cada experimento: sequência, lag, histograma, QQ e perfil por repetição, com a decisão R1/R2 na figura | Anotação de aula de 18/11; Aula 22 | `analysis/graficos_verificacao_job.R`, chamado por `scripts/executar_piloto_v3.py` (plano com `verificacao.graficos`) | pronta para revisão · testado no PCAD (jobs 839508 e 839509) |
| 16 | Campanha 2: verificação, comparação com a de 28/10, precisão com aprovados, refazer 1-15 | Aula 22; decisão de 21/11 | — | interrompida em 21/11 (aquecimento misturado aos dados); substituída pela campanha 3, item 29 |
| 26 | Aquecimento fora dos dados formais: R passadas completas pela grade, gravadas só em `warmup-rounds.csv` (benchmark v3.1) | Aula 22 (réplicas independentes); decisão do autor de 21/11 | `benchmark/v3/`, `scripts/validar_aquecimento.py`, `benchmark/v3/validar-aquecimento.sbatch` | ✔ validado em GPU: blaise 839480/839505 (CUDA), sirius 839481/839506 (HIP) |
| 27 | Workload em qualquer host, sem lista fixa: `hosts_auto.py listar` mostra os hosts com GPU do Slurm; o autor escolhe hosts ou partições; cada job detecta GPU, API (CUDA/HIP), compilador e GPU a medir, cria a referência de host novo, checa e mede | Aula 13 e anotação da aula 13; pedido do autor | `scripts/hosts_auto.py`, `scripts/preflight_host.py`, `workflow/COMO-RODAR.md`, teste `scripts/testar_hosts_auto.sh` | pronta para revisão · teste local TESTE_HOSTS_AUTO_OK antes do PCAD · hardware: beagle 839559 (host conhecido, CUDA) e sirius 839560 (host novo, HIP, referência criada) OK |
| 28 | Tempo limite do job (walltime) com as passadas de aquecimento | consequência do item 26 | `scripts/submeter_piloto_v3.py` (`walltime_com_aquecimento`) | pronta para revisão · base do plano × (N+R)/N + 300 s, a 5 min; acima de 2 h não submete |
| 29 | Job de teste com tudo junto; piloto para escolher R; campanha 3 | Aula 13 (2 fases); Aula 22 | `workflow/teste-integrado-20261121.json` | ✔ teste integrado, piloto do aquecimento (R = 0, Jain) e campanha 3 concluída (485 jobs, 428 aprovados, 22 a 24/11) |
| 30 | Regra dos eixos em todas as figuras: zero na origem, grandeza medida, tamanho como categoria | Sabatina da E2; Aula 19; crítica do autor de 21/11 | `docs/regras/graficos-e-estatistica.md`; `entrega-e3/R/histogramas.R`, `aquecimento.R`, `contrastes.R`; `analysis/graficos_verificacao_job.R` | pronta para revisão · todas as figuras auditadas em `docs/regras/auditoria-eixos.md`: F5 e F6 substituem as da E2 com escala log; 7 figuras da E2 com razão ou log retiradas; F2z é a única exceção, declarada na legenda e só no material complementar · relatório e complementar compilam sem referência quebrada |
| 31 | Prova de que a verificação reprova job ruim e repõe: dados sintéticos de defeito conhecido (R1, R2, limites, 100 jobs limpos sem reprovação falsa) e defeito injetado num job completo (reprova, guarda, pede reposição); decisão reproduzível a partir dos dados | Pedido do autor de 22/11; Aula 22; anotação de 18/11 | `tests/verificacao/testar_verificacao.py`, `scripts/testar_hosts_auto.sh` (parte 5), `scripts/reverificar_campanha.py`, `docs/regras/verificacao-dos-jobs.md` | pronta para revisão · local TESTE_VERIFICACAO_OK e TESTE_HOSTS_AUTO_OK |
| 32 | Comparação competitiva dos 11 hosts no mesmo espaço, em tempo: F10 (barras de tempo do mais rápido ao mais lento em 4 KiB, 1 MiB e 256 MiB, com o tempo escrito e "+x" em relação ao 1º; atlas A10 com os 10 tamanhos), F8 (dot plot ordenado do melhor ao pior, IC95%, cada job como ponto, 1º grupo sem diferença detectada em vermelho; 256 MiB em vazão com teto do enlace, 4 KiB em tempo) e F9 (posição de cada host em cada tamanho, cor = grupo) | Pedido do autor de 22/11; feedback da apresentação da E2 ("qual é melhor, em qual momento, pageable ou pinned"); Aula 19; anotações de 16 e 18/11 | `entrega-e3/R/competicao.R` (`construir.sbatch`, `complementos.sbatch`); regra em `docs/regras/graficos-e-estatistica.md`; desenho em `docs/regras/desenho-e-comparacoes.md` | ✔ versão escolhida pelo autor em 22/11 (F10 + A10, F8 grande, F8 pequeno, F5; F9 fora do corpo), campanha 3, build 841833 |
| 33 | Figuras de resultado no padrão dos benchmarks de transferência CPU↔GPU (Comm\|Scope, Tartan, OSU, nvbandwidth) com as técnicas das aulas: latência (tempo) nos tamanhos pequenos, vazão nos grandes, varredura de tamanho por host; cada figura com a frase que a turma deve tirar dela; F9 sai do corpo | Lição de 22/11 (F9 induziu leitura errada); Aula 19; pedido do autor | `docs/regras/graficos-e-estatistica.md` (levantamento preliminar), `entrega-e3/R/competicao.R`, `banda.R` | pronta para revisão · levantamento (Comm|Scope, Tartan, OSU, nvbandwidth) em graficos-e-estatistica.md; F10 substitui F1 no corpo; F10 declara as 11 barras; geom_errorbarh trocado (ggplot2 4.0); F8 e F2zc copiadas para o relatório; commit dc5c2e3 |
| 34 | Relatório e slides: declarar os 5 fatores (4 manipulados + host observado) e explicar a estratégia de análise (condição de referência pinned, H2D, K = 1; o que muda com cada fator; por que o host é lido por condição: interação forte host × tamanho, as AMD são as mais lentas em 1 KiB e as mais rápidas em 256 MiB, com a diferença em µs/ms e não em "vezes"); dizer que o benchmark mede o tempo do buffer inteiro, não latência separada | Pedido do autor de 22/11; Aula 9 | `report/sections/04-projeto-experimental.tex`, slides; base em `docs/regras/desenho-e-comparacoes.md` | pronta para revisão · seção 4.1 (Tabela 5 fatores) e nova 4.2 "Estratégia de análise" no relatório; diagrama D1 (`entrega-e3/R/diagrama_doe.R`) no material complementar e para o slide do DOE · corpo +0,6 página (o corte para 15 páginas segue no item 9) |
| 35 | Correção dos achados R-001 a R-012 da revisão do commit 8bde98b (`~/cmp223-revisao/ACHADOS.md`) | Revisão independente de 22/11 | R-001/R-003 `entrega-e3/R/sumarios.R`, `competicao.R`, relatório 5.1; R-002 `scripts/preflight_host.py`; R-004/R-005 `scripts/hosts_auto.py`, `executar_piloto_v3.py`, `preparar_snapshot_piloto_v3.py`, `estado_piloto_v3.py`, `COMO-RODAR.md`; R-006 `scripts/reverificar_campanha.py`; R-007 `desenho-e-comparacoes.md`; R-008/R-009 `entrega-e3/R/histogramas.R` (F2z, F2zc); R-010/R-011 `verificacao-dos-jobs.md`, `auditoria-eixos.md`; R-012 `analysis/graficos_verificacao_job.R` | pronta para revisão de novo · R-002 a R-010 e R-012 fechados pela revisão; R-001 (Holm nos 55 pares) e R-011 (contas decisórias × informativas) corrigidos no commit 72310d0 (PCAD: testes 839629 TESTES_WORKLOAD_OK; simulação e tabelas 839630) · evidências: `tests/ranking/simular_holm.R` (3,52% contra 13,35%), `~/cmp223-etapa3-runs/achados-r001-r011-20261122/` |
| 36 | Auditoria do atlas pelo revisor: R-016 (robustez: uma retirada isolada; critério combinado mantido como conservador) e R-014/R-015 (atlas de 160 páginas como apoio histórico, fora da entrega) | Revisão de 22/11 (`~/cmp223-revisao/auditoria-atlas-20261122/`) | `entrega-e3/R/robustez.R`, relatório 5.1, `docs/regras/auditoria-eixos.md` | pronta para revisão · commit 4f85fa9 · 149/160 estáveis com uma retirada (11 sensíveis), 12 no critério combinado, igual à auditoria |
| 37 | Nenhum número de resultado digitado à mão no relatório: auditoria no build | Feedback E2 (afirmações sem respaldo); regra "todo número sai do pipeline" | `scripts/auditar_numeros_digitados.py`, `docs/regras/numeros-permitidos.csv` | AUDITORIA_NUMEROS_OK (commit 46c4911) · pronta para revisão |
| 38 | Aulas 23 a 25: regressão, diagnóstico, host como fator, alocação de variação | Aulas 23, 24 e 25; Jain, caps. 14, 15 e 18 | `entrega-e3/R/modelo.R`, relatório 5.7, material complementar (M1 a M4), caderno 7a | build 841337 completo com a campanha 3 · investigação dos resíduos e modelo corrigido (`docs/INVESTIGACAO-RESIDUOS-20261126.md`) · Aula 25 a confirmar depois de 30/11 · pronta para revisão |
| 39 | Registro dos achados importantes, com evidência, estado e onde cada um é apresentado | Pedido do autor (26/11): anotar e apresentar os achados de todos os hosts | `docs/ACHADOS-E3.md` | em uso · A2 encerrado (causa não confirmada: P1 2 de 4, P2 não), A6 decidido (nó, não código), A11 a A13 registrados |
| 40 | Material complementar sem números digitados nem da campanha errada; comparações por diferença; build preso à campanha da entrega | Auditoria do construtor de 26/11 (c1 com 205 números digitados, parte da campanha de 28/10; builds 841348, 841350 e 841377 rodaram por engano a campanha de 28/10) | `entrega-e3/CAMPANHA-FINAL.txt` e trava no `construir.sbatch`; `entrega-e3/R/complementares.R`; `numeros.R` (macros do c1, tabela de precisão); `modelo.R` (M7); `scripts/auditar_numeros_digitados.py` cobre o c1; `report/sections/c1-complementar.tex` | pronta para revisão · build 841378 sobre a campanha 3 (bae44ff) com AUDITORIA_NUMEROS_OK; relatório e complementar compilam sem indefinidos (20 e 17 páginas) |
| 41 | Deck da entrega no Git; deck rejeitado de 21/11 guardado em arquivo | Pedido do autor | `entrega-e3/slides/CMP223-E3-Apresentacao.{pptx,pdf}` (gerado por `gerar_slides_e3.py` com os números do build 841378); `historico/slides-rejeitados-20261121/` | pronta para revisão · slides 2, 6 e 7 refeitos (diagrama e contrastes em versão de slide; dificuldades da E3) |

## Ordem de trabalho (não pular, não desfazer; vigente desde 21/11, 19:40)

O norte é a E2 entregue mais as notas dela (`docs/regras/norte-etapa2.md`). Nenhuma campanha roda antes do passo 6.

1. ✔ Checagem e registro do host no workload (item 27).
2. ✔ Gráficos de verificação em R no fim de cada job (item 25).
3. ✔ Walltime com o aquecimento (item 28).
4. ✔ Job de teste com tudo junto (item 29).
5. ✔ Piloto para escolher o número de passadas de aquecimento (item 29).
6. ✔ Campanha 3 nos 11 hosts (item 29).
7. ✔ Relatório e slides a partir dos da E2, corrigindo cada linha de `norte-etapa2.md` (itens 9, 10, 23, 24). Resta o autor reescrever os textos marcados (`\rascunho`, `[REVISAR]`).

## Corte do relatório (histórico): a meta de 15 páginas de 21/11 foi retirada em 09/12; o relatório não tem limite de páginas

- Histórico (21/11): o relatório tinha 31 páginas. Em 29/11: o texto vai até a página 17 (referências começam na 17), depois da seção dos dois picos; o corte final é do autor (Discussão, Conclusões e Uso de IA).
- Ainda há figuras antigas com razão no eixo y:
  - `fig-meia-banda` (throughput/β);
  - `fig-validacao-cruzada` (razão entre instrumentos);
  - `fig-numa` (razão de tempos).
- Essas três são as primeiras candidatas a sair, ou a virar diferença.

## Resultados dos itens 12 a 15 (histórico: campanha de 28/10, jobs aprovados; os valores atuais estão no relatório e no caderno)

- **12, dispersão.** O COV das medidas (uma cópia) tem mediana de 3,1% a 6,1% por host. O COV entre jobs tem
  mediana de 0,9% a 2,0%. Em 1 KiB, a Tupi4 tem COV de 19,8% e a Lunaris, de 5,3%. Em 256 MiB, todos ficam abaixo de 1%.
- **13, boxplot.** Lunaris e Sirius (AMD) ficam isoladas em 1 KiB, perto de 40 µs. Em 256 MiB a ordem acompanha o
  enlace. Pontos extremos aparecem em todos os hosts e nenhum foi excluído.
- **14, average configuration.** O "host médio" (média das 11 médias) não representa nenhum host real:
  - Em 40 das 160 condições, nenhum host fica a ±10% dele; a mediana é 1 host de 11.
  - Em 1 KiB, o host médio leva 13,6 µs; o mais rápido leva 3,6 (poti2) e o mais lento, 41,9 (lunaris).
  - A mediana dos 11 é sempre um host real, mas são 7 hosts diferentes conforme a condição.
  - Decisão: manter os hosts separados. A pergunta é qual host copia mais rápido, e uma média de hosts apaga a
    resposta (Aula 20: a mediana caracteriza a configuração típica, não cria um host).
- **15, aquecimento.** A 1ª repetição tem 5,3% de medidas extremas; as demais têm mediana de 2,9%.
  - Sem a 1ª repetição, 1756 de 1760 posições ficam iguais e o 1º lugar fica igual em 158 de 160 condições.
  - As únicas trocas são poti2 ↔ tupi4 em pageable H2D, com mudança de até 0,3%.
  - 1758 de 1760 médias ficam dentro do IC original; a maior mudança é de 2,7%.
  - Decisão: manter as 30 repetições como resultado principal (o plano foi fixado antes da coleta) e relatar a
    sensibilidade.

## Item 42 (30/11): o modelo do experimento (Aula 25)

Pedido do professor na aula de 30/11: construir e explicar o modelo do experimento, com ele na conclusão. Estado: pronta para revisão (build 842183, commit 7ad3f2e): `entrega-e3/R/modelo_final.R`, seção 5.7, resumo, M9, M8, caderno 7b, slide 5. Falta: revisão do Codex (`docs/PEDIDO-REVISAO-CODEX-MODELO-20261130.md`) e o modelo na conclusão (seção 07, texto do autor; perguntas em `docs/PERGUNTAS-GUIA-AUTOR.md`).

## Item 43 (02/12): auditoria de técnicas e ferramentas contra as aulas

Pedido do autor: conferir se cada técnica e cada ferramenta tem propósito no estudo ou foi posta só por aparecer numa
aula (régua: feedback do Lucas após a E1, "botar o pé no chão"). Relatório: `docs/AUDITORIA-TECNICAS-FERRAMENTAS-20261202.md`.
Corrigido: (1) projeto experimental da campanha final gerado e conferido no build (`entrega-e3/R/projeto.R`; antes só
28/10); (2) resolução e sobrecarga do relógio medidas nos 11 hosts (`workflow/relogio-host.sbatch`, `entrega-e3/R/relogio.R`,
seção 3); (3) ficha e abertura da seção 5 dizem que o modelo de 3 parâmetros é o primeiro passo; (4) Snakemake, Nix e o
reprodutor da E2 marcados como históricos; (5) caderno com o projeto na seção 2 e numeração 7a/7b; (6) histogramas
em fração das medidas (checklist da Aula 19). Estado: pronta para revisão.

## Item 44 (03/12): textos do autor redigidos, ferramentas explícitas, corte para 15 páginas, relógio

Pedido do autor (03/12): o Claude escreve os textos de interpretação, marcados para ele reescrever; as ferramentas da
E3 explícitas e iguais no README, no relatório e nos slides; nada pendente.
- Textos: 18 campos do caderno (`[REVISAR]`), conclusões (seção 07), interpretação da forma das medidas (05a) e item 5 da
  seção 9 (`\rascunho`, em azul). Números do caderno lidos de `numeros.csv` (nada digitado).
- Ferramentas: tabela no `README.md`, parágrafo na seção Reprodutibilidade do relatório e linha no slide 8, com a mesma
  lista (CUDA/HIP, Slurm, Guix, R/tidyverse, RMarkdown, Python stdlib, Git, LaTeX; Snakemake e Nix só na E1).
- Corte: corpo em 15 páginas (item 9). Coerência com o modelo final na introdução, na discussão e nas hipóteses (H3b por
  diferença, não razão).
- Relógio: `scripts/relogio_importar_sondas.py` importa a sonda de outubro para hosts ainda sem medida de 02/12; os jobs
  na fila completam os 11 hosts sozinhos no próximo build (a frase da seção 3 diz quantos hosts foram medidos).
- Trava: `empacotar_moodle.sbatch` avisa e `empacotar_etapa3_final.sbatch` recusa pacote com marcas de revisão.
Estado: pronto para o autor revisar os textos marcados.
- Feito em 03/12: build 842849 (todas as conferências OK; a auditoria de números barrou "p < 0,01" e "1,6 por host" no
  c1, reescritos sem número digitado), commit 9b724b5 com os PDFs; relógio em 10 de 11 hosts (grace2 na fila). Resíduos
  M1-M4 e M8 do complementar passaram a PNG (commit 424e4ac): o pacote Moodle 842856 ficou em 12,2 MB, `PACOTE_MOODLE_OK`.


## Item 45 (03/12, noite): relogio nos 11 hosts, cola gerada pelo build, eixos e revisao

- Build 843000: RELOGIO_OK com os 11 hosts (grace2, draco3 e poti2 medidos; so o tupi4 usa a sonda de outubro); frase da secao 3 reescrita para qualquer contagem.
- Cola da apresentacao gerada pelo build: `scripts/gerar_cola.py` + `entrega-e3/cola/COLA-template.md` -> `entrega-e3/COLA-APRESENTACAO.md` (68 macros; falha se faltar macro). A cola de 29/11 da CONFERENCIA-FINAL tinha numeros defasados (slide 5) e foi substituida por um ponteiro.
- `docs/regras/auditoria-eixos.md` (R-020): mapa das figuras em uso, M8, M9, P1, P2, D1, histogramas em fracao e os percentuais que ficam no texto, com a justificativa.
- Pedido unico de revisao ao Codex: `docs/PEDIDO-REVISAO-CODEX-20261203.md`.
Estado: pronta para revisao.

## Item 46 (03/12, noite): Git entregável e conferência geral

- **Separação do histórico:** notas, retomadas e passagens das Etapas 1 e 2 foram de `docs/` para `docs/historico/`, e os arquivos soltos da raiz e os decks descartados foram para `historico/`.
  - Feito com `scripts/reorganizar_historico_20261203.py`, usando a lista `scripts/mapa-historico-20261203.txt`, com `git mv`, sem apagar nada.
  - As referências foram atualizadas, menos em dados, campanhas, planos registrados e código do benchmark.
  - `scripts/conferir_citacoes_pacote.py` aceita o caminho novo para as citações dos decks antigos, que são binários.
- **Erros corrigidos:**
  - `entrega-e3/README.md` apontava a campanha de 28/10 como a da entrega; agora aponta a campanha 3.
  - `README.md` citava η_link (uma razão), o reprodutor da E2 como comando e um inventário de 02/11.
  - `docs/TRILHA-DE-AUDITORIA.md` era a da E2; agora cobre as conclusões da E3.
  - `docs/uso-de-ia.md` começava com uma nota de outubro.
  - `reproducibility/README.md` dava o reprodutor da E2 como reconstrução da E3.
  - A seção 9 do relatório dizia que os resultados estavam em `manuscript/etapa3-formal/`.
  - `docs/regras` (desenho-e-comparacoes, graficos-e-estatistica) usava números da campanha de 28/10.
  - A regra de autoria (README de regras, fluxo, norte) foi atualizada para os rascunhos marcados.
- **Índices novos:** `docs/README.md`, `docs/historico/README.md`, `historico/README.md` e `presentation/README.md`. `AGENTS.md` e `CONTINUAR-AQUI.md` foram reescritos para a E3 (as versões antigas estão em `docs/historico/`).
- **Pacote final validado pela E3:** `scripts/empacotar_etapa3_final.sbatch` reexecutava duas análises da E2 (`analysis/resposta_pergunta.py`, campanha de 28/10). Agora refaz o build inteiro no pacote extraído e compara cada tabela com a do commit.

Estado: pronta para revisão.
- Zenodo (04/12): registro publicado com os dados brutos de todas as campanhas da E3, o pack Guix (job 832008), o inventário SHA-256 do commit 0a5c77d e o SHA256SUMS. O md5 de cada arquivo foi conferido com o PCAD.
  - DOI de todas as versões: 10.5281/zenodo.24807796. DOI da versão `etapa3-dados-v1`: 10.5281/zenodo.24807797.
  - O DOI está no README, no `CITATION.cff` e na seção 8 do relatório.
  - O repositório do GitHub ficou público (decisão do autor) e a branch padrão é `etapa3`.
  - A versão 2 no Zenodo, com o pacote principal, sai depois que o autor tirar as marcas de revisão.

## Item 47 (04/12): gráficos pela Aula 19, qual placa é mais rápida em cada caso, e o feedback da E2 conferido

- **Qual host copia mais rápido, em cada memória, direção e tamanho:**
  - a F10 do corpo passou a ter as duas memórias (pinned em cima, pageable embaixo), com a mesma escala para o mesmo tamanho;
  - tabela nova no corpo (`tab:lideres`, gerada por `entrega-e3/R/competicao.R`): o 1º grupo nos 10 tamanhos × 2 memórias × 2 direções, K = 1;
  - atlas novo no material complementar (`A10p`, 4 páginas): o tempo de cada host em todos os tamanhos;
  - macros novas: `nFaixasLiderPag`, `nFaixasLiderPinDtoH`, `nFaixasLiderPagDtoH`;
  - o caderno mostra a tabela.
- **Aula 19 (checklist de gráficos):**
  - nenhuma figura usa verde (a F1 usava);
  - G1 a G3, G1s, G3s e F6 têm forma e tipo de linha por série, além da cor, e ficam legíveis em preto e branco;
  - P1 e P2 passaram a fração de 0 a 1, como a F2;
  - F2c (largura das classes) foi para o complementar;
  - o rótulo "0e+00" do eixo de tempo virou "0";
  - diferenças B − A mostram os negativos e a linha do zero.
  - O mapa está em `docs/regras/auditoria-eixos.md`.
- **Corpo em 15 páginas sem cortar conteúdo:**
  - o detalhe dos dois picos, o exemplo do Poti2, o teste das versões no Poti2/Tupi4 e a razão do boxplot foram para o complementar, com remissão;
  - não sobrou nenhuma linha fora da margem (tabela de ambiente com coluna de CPU quebrável; `\emergencystretch`).
- **Feedback da E2 (e-mail de 24/11), conferido de novo:**
  - (1) o pacote é o diretório inteiro (validação no pacote extraído);
  - (2) o GitHub está público, com `etapa3` como branch padrão;
  - (3) ferramentas e caminhos: README, seção 8 do relatório e slide 8;
  - (4) o slide 7 trata das dificuldades;
  - (5) fonte mínima de 14 pt e nenhuma linha de razão;
  - (6) "qual placa é mais rápida" por tamanho e memória está na tabela, na F10, nos slides e na cola.
- **Slides travados (pedido do autor, 04/12, reclamação grave):** `docs/regras/slides.md`, seção "Travas fixas", e
  `scripts/conferir_slides.py` (só biblioteca padrão):
  - título e pergunta da E2 palavra por palavra (o deck tinha título novo e a pergunta sem "esse comportamento");
  - de 6 a 8 slides, corpo ≥ 14 pt, Arial, C60000 e 1E1E1E;
  - nenhuma frase da receita de IA (título-pergunta, "depende do tamanho da cópia", "take away", "resultado central");
  - os títulos dos slides 1, 4, 5, 6, 7 e 8 viraram rótulos secos; a ordem, as figuras e a identidade não mudaram;
  - a trava dá `SLIDES_CONFERIDOS_OK` no deck gerado. `pergunta-e-criterios.md` e `AGENTS.md` foram alinhados.

## Item 48 (05/12): achados R-017 a R-027 da revisão independente de 04/12 — pronto para revisão

Detalhe por achado (arquivo/seção, regra, evidência, correção, estado) em `docs/revisao/RESPOSTA-R017-R027-20261205.md`.
- **R-022 e R-024 (bloqueavam):** inferência dos modelos por job (erro-padrão robusto agrupado por job, Wald robusto,
  bootstrap de jobs inteiros; `entrega-e3/R/inferencia_job.R`); todos os modelos comparados nas mesmas médias de job
  retidas, pela mesma mediana, com IC por bootstrap; M9, tabelas, macros, slide 5 e caderno regenerados.
- **R-019 (bloqueava):** os dois pilotos de aquecimento versionados em `dados/campanhas/` com plano, liberação, registro
  e SHA256; `entrega-e3/reproduzir_aquecimento.sbatch` refaz R = 0 e compara com a análise original
  (`AQUECIMENTO_REPRODUZIDO_OK`); o pacote final roda o mesmo passo.
- **R-021, R-023, R-025, R-018, R-026, R-027:** sensibilidade aprovados × todos (S1), diagnóstico do modelo escolhido
  nas 44 configurações (M10–M12), intervalo para a média de um novo job, sementes repetidas contadas nos registros,
  figuras de slide no tamanho exato com texto ≥ 14 pt conferido por script, Cidia como associação com confundidores.
- **R-017 e R-020:** PDFs finais compilados (corpo em 15 páginas) e mapa de figuras com hashes
  (`scripts/mapa_figuras_hashes.py`). Só o revisor fecha; a entrega não está declarada pronta.

## Item 49 (05/12): achados R-028 e R-029 da re-revisão — pronto para revisão

- **R-029:** bootstrap com 4.000 reamostragens de jobs inteiros (semente 20261204), por pesos multinomiais conferidos
  contra o sorteio direto; build 843385; IC e macros regenerados.
- **R-028:** slide 1 com o host mais rápido por memória, direção e faixa de tamanho, e os casos com diferença não
  detectada; slide 8 com as condições lideradas por faixa. Registro no caderno datado (05/12) com hashes.

## Item 50 (05/12): R-030 e R-031

- **R-030 — ✔ fechado em 13/12 (ver o estado no topo); registro original:** 5 `\rascunho` no relatório e 20 `[REVISAR]` no caderno mantidos como parte do
  Henrique; roteiro em `docs/revisao/ROTEIRO-AUTOR-R030.md`; defesa em `docs/revisao/DEFESA-ORAL-20261205.md`.
- **R-031 — pronto para revisão (commit 13d40ea):** pacote completo validado no job 843401 (7.043 arquivos, 4
  validadores OK, 65 tabelas idênticas, aquecimento refeito, `PACOTE_OK`). Refazer sem `CMP223_ACEITA_MARCAS` depois
  da escrita do autor; só então Moodle e nova revisão.

## Item 51 (05/12): validação do modelo do experimento

- **Pronto para revisão:** verificação completa do modelo contra as Aulas 23–25 (Jain 14–15), em
  `docs/revisao/VALIDACAO-MODELO-20261205.md` (18 itens com evidência). Novo `entrega-e3/R/validacao_modelo.R` no
  pipeline: outras divisões de jobs, validação externa na campanha de 28/10, erro por fabricante, cobertura do IP95%,
  peso pela variância, um α por pedaço, independência temporal e leitura física. Veredito: adequado para as NVIDIA,
  aproximação para as AMD; declarado no relatório (Seção 5 e complementar), caderno e slide 8.

## Item 52 (05/12): modelo corrigido para os dois fabricantes

- **Pronto para revisão:** o modelo de 6 classes errava 5,8% nas AMD (item 51). Nos resíduos das AMD apareceram dois
  efeitos físicos, e uma regra fixa (entra o termo físico que reduz o erro em pelo menos 0,1 ponto, no total ou num
  fabricante) incluiu os dois: o custo extra do caminho de cópias pequenas (pedaço de até 16 KiB) e um segundo regime de
  banda (cópias de 16 MiB ou mais), com os limites de menor erro. O modelo escolhido (11 parâmetros por configuração)
  erra 1,1% nos jobs retidos (NVIDIA 1,1%, AMD 2,0%; cada host a 1,2–2,6 vezes o piso) e 1,3% na campanha de 28/10.
  Regra, limites e testes no pipeline (`modelo-final-passos.csv`, `modelo-final-limiares.csv`, `stopifnot`); relatório,
  complementar, caderno, slides 5 e 8 e defesa oral atualizados; `docs/revisao/VALIDACAO-MODELO-20261205.md` (versão 2).

## Item 53 (05/12): modelo do experimento, versão 3 (protocolo de seleção limpo)

- **Pronto para revisão:** a versão 2 escolhia os termos e os limites pelo erro dos mesmos jobs em que o erro era
  reportado, e usava o peso 1/t², que os dados contrariam. Na versão 3:
  - peso = inverso da variância entre jobs de cada célula;
  - seleção só nos jobs de ajuste, por validação cruzada em 5 dobras de jobs (critério com o mesmo peso para NVIDIA e
    AMD, limites por grade conjunta, candidatos com banda acima do enlace descartados, regra de um erro-padrão);
  - teste nos jobs pares;
  - a mesma seleção, refeita do zero na campanha de 28/10, dá o mesmo modelo e os mesmos limites (16 KiB e 16 MiB).

  Modelo: cópia pequena e banda marginal contínua, 10 parâmetros por configuração; teste de 1,11% (NVIDIA 1,05%, AMD
  1,98%); 28/10: 1,39%; bandas entre 28% e 94% do enlace. Arquivos: `modelo-final-selecao.csv`,
  `modelo-final-limiares.csv` e `docs/revisao/VALIDACAO-MODELO-20261205.md` (versão 3).

## Item 54 (06/12): modelo do experimento, versão 4 — pronto para revisão

- Família física completa decidida pelo protocolo: caminhos de pedaços pequenos e grandes (limites como parte do
  candidato), α em 6, 7 ou 8 classes, banda linear por partes com nós em tamanhos medidos; 1.152 candidatos.
- Seleção só nos jobs de ajuste, refeita do zero na campanha de 28/10, só candidatos admissíveis (banda ≤ enlace,
  α ≥ 0), regra de um erro-padrão com replicação. Mesmo melhor modelo nas duas campanhas.
- Escolhido: 13 parâmetros por configuração; teste 0,92% (NVIDIA 0,8%, AMD 1,7%); piso 0,55%; erro/piso 1,6 em
  mediana por configuração (`modelo-validacao-piso.csv`); campanha de 28/10, 1,2%.
- Relatório (Seção 5.7, corpo em 15 páginas), complementar (seleção, limite, leitura física), caderno, slides 5 e 8,
  resumo; nos `\rascunho`, só fórmula e macros. Detalhe: `docs/revisao/VALIDACAO-MODELO-20261205.md`.

## Item 55 (06/12): revisão adversarial do modelo v4 (R-032, R-033, R-034) — pronto para revisão

- R-033: "piso" passou a "baseline de célula" (média 0,55%, mediana 0,49%, média aparada 0,51%); a razão erro/baseline
  usa a mediana (1,7 por configuração, em mediana). Relatório, complementar, caderno, slide 5, figura V1, documentos.
- R-032: `entrega-e3/R/modelo_alternativas.R` (no build): 13 protótipos no mesmo protocolo, com e sem restrições físicas
  impostas no ajuste; regra fixada antes de rodar; nenhum substitui o v4 (Tabela 9 do complementar). Robustez da
  seleção: outras sementes, 10 dobras, critério pela média. Conferência lm.wfit × lm() em 102 candidatos por campanha,
  α NA, paralelo × série. Texto: "melhor candidato admissível entre as famílias testadas", não "melhor possível".
- `construir.sbatch` não passava `SLURM_CPUS_PER_TASK` (env -i): corrigido.
- R-034: a comparação com Boyer et al. (só nos documentos internos) saiu.
- Fica com o Henrique (R-030): os `\rascunho` e `[REVISAR]` e a reescrita das conclusões com as palavras dele.

## Item 56 (07/12): protocolo v5 da escolha do modelo (R-032, R-035, R-037) — pronto para revisão

- Protocolo registrado antes de qualquer conta: `docs/revisao/PROTOCOLO-V5-20261207.md` (commit 0b3a215).
- `entrega-e3/R/modelo_v5.R` (no build, depois de `modelo_final.R`) e `entrega-e3/R/modelo_comum.R` (funções comuns):
  1.211 candidatos (família v4, família primeira chamada/chamadas seguintes por classe, protótipos), estimador único
  com as restrições físicas, validação cruzada em 5 dobras de jobs nos ímpares, refeita na campanha de 28/10, regra de
  1 EP pareado; a regra do v4 é relatada ao lado (R-035).
- Escolhido: primeira chamada e chamadas seguintes em 8 classes, banda em 5 trechos (21
  parâmetros por configuração); o melhor nas duas campanhas e o único equivalente nas duas. Pares: 0,72% (IC95%
  0,70–0,74%), contra 0,92% do v4; 28/10: 1,0%.
- Robustez: o mesmo escolhido em 5 de 5 variantes (além da regra registrada, que é a 1ª linha do CSV). Fronteira: 9 classes e um nó em 256 KiB erram
  centésimos de ponto a menos (mais que 1 EP pareado); a grade registrada não foi estendida.
- Inferência: IC por bootstrap de jobs (4.000 reamostragens, com as restrições), Wald CR1 nos coeficientes fora do
  limite (f = n rejeitada em 44 de 44; banda constante em 44).
- R-037 resolvido por desenho: `modelo_alternativas.R` e as tabelas dele saíram; a Tabela 9 (`modelo-v5-alternativas.tex`)
  separa o critério de validação cruzada (duas campanhas) do erro nos pares (fora da seleção numérica; ver R-039).
- `validacao_modelo.R` passou a validar o escolhido (com o v4 como comparação); figuras M8 a M13s feitas por
  `modelo_v5.R`. Bug achado e corrigido antes do relatório: na previsão dos pares, `tibble()` reusava as colunas
  recém-criadas; trava nova exige que o v4 por essa função reproduza o erro do `modelo_final.R`.
- Textos: Seção 5 (corpo em 15 páginas), complementar (escolha, regra, robustez e fronteira, inferência, exemplo,
  diagnóstico), caderno, slides 5 e 8, cola, resumo e conclusões (só fórmula e macros no `\rascunho`).
- Fica com o Henrique (R-030): os `\rascunho` e `[REVISAR]`.

## Item 57 (07/12): correções da revisão do v5 (R-039, R-040, R-041, R-042) — pronto para revisão

Build 843657 (Slurm, 2 h 22 min, COMPLETED). Arquivos alterados: `entrega-e3/R/modelo_comum.R`, `entrega-e3/R/modelo_v5.R`,
`report/sections/05-resultados.tex`, `report/sections/c1-complementar.tex`, `entrega-e3/caderno/caderno-e3.Rmd`,
`entrega-e3/slides/gerar_slides_e3.py`, `entrega-e3/cola/COLA-template.md`, `docs/revisao/DEFESA-ORAL-20261205.md`,
`docs/revisao/VALIDACAO-MODELO-20261205.md`; saídas novas `modelo-v5-nnls.csv` e `modelo-v5-nnls-conferencia.csv`.

- R-041 (NNLS/KKT): `nnls()` devolve iterações e convergência; `ajusta()` verifica cada ajuste restrito (convergência
  sem atingir maxit, coeficientes finitos, KKT do problema ponderado completo com tolerância documentada TOL_KKT = 1e-6,
  resíduo normalizado g_j/(||Xw_j|| ||yw||)) e para o build com NNLS_NAO_CONVERGIU, NNLS_COEFICIENTE_INDEFINIDO ou
  NNLS_KKT_FALHOU. Log (V5_NNLS): 651.420 ajustes restritos na seleção, todos convergiram, 0 em maxit, 0 coeficientes
  indefinidos, no máximo 24 iterações, resíduo KKT máximo 1,6e-15. Conferência independente (V5_NNLS_INDEPENDENTE):
  20 pares candidato × configuração sorteados contra L-BFGS-B de optim() partindo do zero; diferença relativa da soma
  de quadrados de −8,3e-15 a 7,6e-15, previsão difere no máximo 2,0e-8.
- R-040 (robustez): mantido 5 de 5, que é o correto. `modelo-v5-robustez.csv` tem 6 linhas porque a 1ª é a própria
  regra registrada (rotulada "registrada: ..."), não uma variante; as variantes do protocolo são 5 (sementes 1, 2, 3;
  10 dobras; critério pela média). O log dizia "6 de 6" porque contava a regra; agora diz "5 de 5 variantes (além da
  regra registrada)". O complementar diz que a 1ª linha do CSV é a regra.
- R-039 (transparência): relatório, complementar, caderno, slides (texto e notas), cola e defesa dizem que os pares
  não participaram da seleção numérica dos 1.211 candidatos, que a família P3 entrou por uma análise exploratória
  anterior (R-032) que já tinha visto um P3 nos pares (0,83%), que o protocolo foi registrado depois disso, que o
  resultado v5 é confirmação condicionada e que a replicação em 28/10 não apaga o caminho bifurcado.
- R-042 (fronteira): textos usam "melhor candidato dentro da grade e do protocolo registrados"; os vizinhos além da
  borda (9 classes; nó em 256 KiB) são melhores por mais de 1 EP pareado, foram avaliados depois da escolha, não estão
  nos 1.211, e a borda indica possível subajuste da grade; o modelo não foi trocado sem novo protocolo.
- Validadores: V5_CANDIDATOS, V5_CONFERE, V5_CONFERE_TESTE, V5_INFERENCIA, V5_NNLS, V5_ROBUSTEZ, ENTREGA_E3_DADOS_OK;
  verificar_dados_git, conferir_slides, mapa_figuras_hashes e auditar_numeros_digitados --estrito no commit.
  Corpo do relatório em 15 páginas (M9 com altura 2,65 in).
- Única ocorrência restante de "só depois da escolha": `docs/revisao/PROTOCOLO-V5-20261207.md`, o documento
  registrado, que não se edita depois do registro (a ressalva está nos textos da entrega).

## 09/12/2026: regras novas do autor e plano final (auditoria de 09/12)

Regras: relatório **sem limite de páginas**, conciso e completo, escrito pelo guia de Strunk e White, Hirsch e Zobel;
objetivo da E3 com **aprendizados**; pacote no Moodle de **no máximo 16 MB e sem links** (tudo dentro do .tgz, com
datas). Estado:

- [x] Trava das 15 páginas retirada (README, `docs/regras/pergunta-e-criterios.md`, `norte-etapa2.md`, item 9).
- [x] Relatório reescrito: resumo curto; introdução com contribuições e H4 no modelo final; sem caminhos de arquivo
  nem "Aula N" no texto corrido; modelo final (Equação do modelo) coerente em resumo, introdução, 5.2, 5.7,
  discussão e conclusões; frase do relógio corrigida ("em 0 deles"); tabelas e figuras que tinham ido para o
  complementar por falta de espaço voltaram ao corpo (resposta, ficha, desvios, dimensionamento, histogramas,
  pinned grandes, granularidade, custo por pedaço, direção, alocação); nova seção **Aprendizados**; seção de
  reprodutibilidade descreve o pacote, sem depender de link.
- [x] Caderno: take away e ficha coerentes com o modelo final.
- [x] `scripts/empacotar_moodle.sbatch` refeito (limite 15,5 MiB, sem links, EVIDENCIAS/ com histórico do Git,
  bundle do histórico só com texto, manifesto SHA-256 e data de cada dado bruto, médias por job, HTML do caderno
  reduzido por `scripts/reduzir_html.py`; `FINAL=1` reprova com marcas).
- [ ] Autor: ler e aprovar os textos marcados (`\rascunho` no relatório, `[REVISAR]` no caderno); depois trocar a
  definição de `\rascunho` por texto normal e tirar `[REVISAR]`.
- [ ] Revisor (Codex): re-revisão do texto novo e de R-039 a R-042.
- [x] Slides conferidos contra o relatório novo (09/12, dfccc9d): SLIDES_CONFERIDOS_OK; slide 7 (pacote sem links, até 16 MB) e slide 8 (IA na última seção) corrigidos por scripts/corrigir_deck_20261209.py. MAPA_HASHES_OK; verificar_dados_git OK; acmart.cls v2.14. O autor ainda edita o PPT; o PDF dos slides fica fora do pacote.
- [x] Ensaio do pacote: PACOTE_MOODLE_OK, 15.227.651 bytes (job 844255, dfccc9d).
- [x] Auditoria de 10/12 pela tabela de critérios (Projeto.pdf 4.1), corrigida: (1) figuras do relatório com letra
  legível (F5, G1, G2, G3, G4, F2 salvas em 7 in; antes 10 in reduzidas a ~3 pt), M9 sem rótulos sobrepostos;
  (2) Figura 1 passa a mostrar a campanha final (`entrega-e3/R/dimensionamento.R`, F1d), não a de 28/10;
  (3) Figuras 6 e 9 (tamanhos grandes) em ms, como as legendas e o texto; (4) "D2H é mais rápido ... por −0,2 a
  5,8 ms" reescrito ($t_{H2D} - t_{D2H}$ vai de ... a ...); (5) recomendação (2) usa o custo medido por chamada
  (o mesmo da Seção 5.5 e da Tabela 5), não o α do modelo; (6) título do caderno = título do trabalho;
  (7) "nenhuma medição rodou no nó de acesso". Reprodução local independente: verificação 57 de 485 (49 R1, 10 R2),
  contrastes 1.311/5/4 e 397/431/52, média × mediana 157 e 1.714, iguais ao build.
- [x] Teste em copia limpa no commit 1d78797 (job 844472, 16 CPUs, 2h35, 11/12): COPIA_LIMPA_REPRODUZ_OK, 0 tabelas diferentes. O 844445 (1 CPU) estourou 6 h sem resultado. Repetir no commit final antes do pacote.
- [x] Revisão do autor de 12/12 aplicada (f254b05, d5c4834): resumo reescrito; conclusões e aprendizados reescritos
  em linguagem direta; nova Seção 3.3 e Tabela 2 (fixado, observado, não controlado, por host, campanha final,
  `analysis/tabela_controles.py`); figuras do relatório com paleta Okabe-Ito (daltonismo e impressão em cinza), slides
  com a identidade da E2; e-mail UFRGS; coluna "Nº de níveis"; sem Nix/Jupyter/Docker; "nós" no lugar de "desktops";
  legenda do log (Aula 25); item 6 do uso de IA: "revisado e aprovado pelo autor"; texto enxugado (últimas linhas
  abaixo de meia linha: de 79 para 7). Folha de revisão v2 com explicações enviada ao autor.
- [ ] Pacote final: `FINAL=1 sbatch scripts/empacotar_moodle.sbatch` → PACOTE_MOODLE_OK (depois que o autor tirar as marcas).

- 12/12 16h: Controle experimental (3.3), Ferramentas e versoes (3.4, tabela gerada por analysis/tabela_ferramentas.py dos 485 jobs e do pack), projeto experimental detalhado (4.1 a 4.5) e Estrategia de analise (secao 5, nova); legendas centradas na figura inteira (tema.R) e F1d corrigida. Build 844694 (commit 0a59b5b + F1d ced3870): ENTREGA_E3_DADOS_OK, AUDITORIA_NUMEROS_OK, CADERNO_OK, FERRAMENTAS_OK 485 jobs.

- 13/12/2026: build 844759 (e0481f3 + fc21c99) com todos os _OK; F12 benchmark de banda dos 11 hosts (memoria x direcao, um painel por K, tetos PCIe por geracao), Fig. 1 com Blaise = Tesla P100-SXM2-16GB, F5 no complementar. PDFs candidatos: relatorio 37 p., complementar 41 p. Pronto para revisao.

## 13/12/2026, tarde: um PDF só, legendas curtas, benchmark dissecado, deck v7 (pedido do autor)
- O material complementar virou o apêndice do relatório (`report/relatorio.pdf`, 70 p.); `material-complementar.tex/pdf` saíram do repositório e do pacote.
- Legendas curtas ("Gráfico: …", "Histograma: …"), com a leitura de cada figura num parágrafo; floats `[htbp]` sem meia página em branco.
- Benchmark dissecado (`entrega-e3/R/benchmark_dissecado.R`): B1, um gráfico por tamanho (direção × memória × K, 11 hosts, 1º grupo); B2, um por geração e lanes, com a memória da GPU lida do nvidia-smi (`analysis/memoria_gpu.py`). Saíram F11, F12 e o atlas A11.
- Ficha legível (`ficha_tex.R`) e tabela do modelo de três parâmetros; M7 com nomes por extenso (`alocacao_fig.R`).
- Deck v7: figuras V4 a V7 (`slides_v7.R`), recortes das figuras do relatório. Build parcial 844828 (ENTREGA_E3_PARCIAL_OK, 742 macros, AUDITORIA_NUMEROS_OK).
- Revisão de todas as figuras (autor, 13/12, 15h33): G1 a G3 refeitos em barras por host (`contrastes_fig.R`), um painel por tamanho e direção, eixo x numerado em todos os painéis (`facet_todos_x`, também em F13, G4, M1 e M8); cor de host igual em todas as figuras (sem alpha), asterisco para o 1º grupo em B1 e V4; P2 recortado na faixa das medidas; hosts com inicial maiúscula; "líder" trocado por "host mais rápido" no relatório e nos slides; 6.4 virou "Síntese dos resultados"; uma conclusão por figura no texto. Build parcial 844871.
