# Plano de recuperação da Etapa 3 (21/11/2026)

Este é o documento principal até a entrega (Moodle, 13/12) e a apresentação (14 ou 16/12). Vale para o Henrique, o
Claude e o Codex. Cada lote fechado é registrado em `docs/historico/CONTINUIDADE-CODEX-CLAUDE-ETAPA3.md`.

## 1. A situação em números

| Etapa | Nota | Peso | Pontos na NF |
|---|---|---|---|
| E1 | 8,4 | 10 | 0,84 |
| E2 | 6,8 | 20 | 1,36 |
| E3 | ? | 70 | 0,7 × E3 |

Se a nota fechasse hoje, com só E1 e E2, a média seria 2,20 / 0,30 = **7,33, conceito C**.

Nota mínima na E3 para cada conceito, pela conta NF = 2,20 + 0,7 × E3:

- **C (NF ≥ 6,0):** E3 ≥ **5,43**.
- **B (NF ≥ 7,5):** E3 ≥ **7,57**.
- **A (NF ≥ 9,0):** E3 ≥ **9,71**, praticamente fora de alcance.

**Meta: E3 ≥ 8,5**, o que dá NF ≈ 8,15, conceito B com margem.

## 2. Por que a E2 ficou em 6,8 (diagnóstico)

Pontos perdidos na E2 (soma de nota × peso = 136 de 200):

| Critério | Nota | Peso | Perdido |
|---|---|---|---|
| OPIN | 6 | 4 | −16 |
| LITERAL | 4 | 2 | −12 |
| DIFF | 0 | 1 | −10 |
| REPRO | 6 | 2 | −8 |
| PRES | 6 | 2 | −8 |
| DOE | 8 | 2 | −4 |
| DSBOX | 8 | 2 | −4 |
| RESULTS | 9 | 2 | −2 |

O padrão que os dados do projeto mostram:

1. **Não faltou trabalho; faltou clareza.** O pacote da E2 tinha 2.750 arquivos, e o Git tem 250 documentos em `docs/`. O
   professor não tem como achar o caminho. O que ele cobrou na sabatina foi a resposta direta: qual placa é mais
   rápida, com IC, gráfico de tempo, eixo Y em zero e take away. Isso não estava na apresentação.
2. **LITERAL = 4.** O critério pede "análise e interpretação". Os cadernos existem (`analysis/*.Rmd`), mas a
   interpretação é longa, escrita por agentes e não foi apresentada como raciocínio do autor. Na E3, o LIT diz
   explicitamente "análise com **interpretação humana**".
3. **DIFF = 0.** Não houve um slide de dificuldades e soluções, embora houvesse muitas para mostrar.
4. **REPRO = 6.** Não há um comando único e confiável que vá dos dados brutos ao gráfico. Há `Snakefile` e `flake.nix`
   que não são o caminho realmente usado; o R roda num pack Guix dentro de outro checkout (`cmp223-preflight-819298`).
   Também há muitos scripts paralelos.
5. **PRES e OPIN = 6.** Os slides eram densos, usavam razões e métricas derivadas no eixo e não davam um take away.
   Na sabatina, várias respostas não saíram, e isso pesa na opinião geral.

## 3. Critérios da E3 (70 pontos): estado e ação

| Critério | Peso | Estado em 21/11 | O que fazer | Quem |
|---|---|---|---|---|
| DESC (ambiente, ferramentas, métodos) | 2 | Rico, mas espalhado | Uma tabela de 11 hosts (GPU, CPU, PCIe, lanes), em ordem do pior para o melhor enlace, e um diagrama do workflow | Claude |
| RESUL (resultados com análise) | 6 | Sumários e contrastes prontos (lote Codex, 9244bf8) | Ranking dos 11 hosts com IC em cada regime; gráficos de tempo com eixo em zero; resposta "qual placa é mais rápida" | Claude + Codex |
| DISC (crítica, limitações) | 2 | Disperso | Seção curta: sistemas completos, Saúde com deriva, Lunaris, caudas, IC individuais | Henrique escreve, IA revisa |
| CONCL (recomendações) | 4 | Rascunho no ACM | 3 recomendações práticas (quando usar pinned, não fracionar, que host escolher), cada uma com o número e o IC | Henrique |
| REPRO (cadernos, scripts, código) | 4 | Fraco | **Um comando** `sbatch workflow/reproduzir-e3.sbatch` que sai dos dados brutos e gera todas as figuras e tabelas do relatório; README de 1 página; pacote de entrega enxuto | Claude |
| DOE (código que produz o projeto) | 4 | Bom (`workflow/*.json` gerados por script; 160 condições; aleatorização por semente) | Mostrar o DOE no relatório e no slide: fatores, níveis, réplicas, aleatorização, J por host e por quê | Claude |
| LIT (análise com interpretação humana) | 4 | Fraco | **Um** caderno Rmd final, curto, em que cada gráfico vem seguido do parágrafo de interpretação **escrito pelo Henrique** | Henrique escreve; IA prepara código e figuras |
| BOAS (controle experimental) | 4 | Forte: nó exclusivo, sementes, ordem aleatória, aquecimento, verificação no workload, campanha 2 como réplica | Mostrar a verificação (Aulas 20-22) e a taxa de rejeição; comparar as duas campanhas | Claude |
| DSBOX (ferramentas de ciência de dados) | 4 | R/ggplot/dplyr/tidyr no Guix; Rmd | Usar tidyverse no caderno final; mostrar o pipeline tidy | Claude/Codex |
| ARTE (apresentação de dados) | 4 | Diretriz pronta (eixo Y medido, a partir do zero, ordem de hardware) | Aplicar o checklist de bons gráficos em todas as figuras | Claude |
| STAT (sumários, comparações) | 4 | Bom: IC t, Welch + Holm, blocking (lote Codex); verificação R1/R2 | Histograma antes da média; escolher média ou mediana pelo critério do Jain; COV; blocking pinned × pageable | Codex + Claude |
| MODEL (modelos lineares) | 2 | Existe t = c0 + α·K + B/β | Atualizar com a Aula 23-25 (regressão, diagnóstico de resíduos); a ficha de cada host vem do modelo | Claude, após as aulas |
| REV (contexto e introdução) | 4 | Rascunho | Introdução curta: motivação (custo de copiar para a GPU), pergunta, contribuição | Henrique |
| FORM (template ACM) | 2 | `acmsmall` 2.14 em `report/` | Compilar sem erro e sem marcas "A COMPLETAR" | Claude |
| RELAT (qualidade do relatório) | 6 | 11 mil palavras, longo | Cortar para cerca de 8 páginas; uma mensagem; figuras legíveis | Henrique + IA |
| APRES (apresentação final) | 4 | Roteiro de 7 slides (Codex) | 7 slides; take away no 1º e no último; slide de dificuldades; ensaio com cronômetro | Henrique |
| OPIN (opinião geral) | 10 | — | Consequência de tudo acima, mais o domínio do autor na sabatina | Henrique |

**Regra de ouro:** o professor dá nota ao que vê e ao que o autor sabe explicar. Tudo o que for entregue precisa ser
algo que o Henrique consegue explicar sozinho.

## 4. Decisões já tomadas

- Os gráficos mostram tempo (µs ou ms) ou vazão (GB/s) com eixo a partir do zero, sem razões no eixo, com os hosts na
  ordem do enlace (anotações 4, 6, 9 e 10 do feedback).
- A campanha formal 2 (iniciada em 21/11) é uma réplica com verificação no workload. As duas campanhas são comparadas:
  reprodutibilidade medida, não só declarada.
- O modo de trabalho é simplificar. Nada novo entra na entrega sem responder à pergunta principal.

## 5. Cronograma

| Até | Entrega |
|---|---|
| 23/11 | Campanha 2 concluída (falta Poti2, que está fora do ar, e Tupi4); verificação dela e comparação com a de 28/10 |
| 25/11 | Figuras finais do ranking (tempo com IC, eixo em zero) e tabela de hosts; caderno final com espaços marcados para a interpretação do Henrique |
| 28/11 | Comando único de reprodução testado do zero numa cópia limpa; README de entrega |
| 02/12 | Modelos lineares atualizados com as aulas 23 a 30/11; ficha por host |
| 06/12 | Relatório ACM completo, com o texto do Henrique; deck de 7 slides |
| 09/12 | Ensaio 1 com perguntas da sabatina (N/J, média ou mediana, IC, blocking, bimodal, take away, por que este host) |
| 11/12 | Pacote .tgz final, conferido numa cópia limpa |
| 12/12 | Ensaio 2; envio ao Moodle **pelo Henrique** |

## 6. Dificuldades e soluções para o slide de DIFF (fatos registrados)

- Lunaris: um job inteiro mais lento (833832) → investigado e relatado sem remoção.
- Saúde: tempo derivando dentro do job, nas duas campanhas → detectado pela verificação no workload, com reposição
  automática.
- Cidia: concorrência no nó → teste dedicado e resposta dos administradores.
- Tupi4: a meta de precisão pela média exigiria 2.039 jobs → uso da mediana por job, decidido antes da coleta.
- Poti2 fora do ar em 21/11 ("Node unexpectedly rebooted") → a campanha espera e retoma sozinha, sem perder dados.
- Validação do benchmark: casos adversariais para garantir que o tempo medido é o da cópia (completion-sync-v3-integrity).
