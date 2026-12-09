# Norte da Etapa 3: corrigir a Etapa 2 entregue, critério por critério

O ponto de partida é o que foi entregue na E2 (`original/Etapas/Etapa 2 - Material Entregue/hhermany_etapa2.tar.gz`):
- o deck de 10 slides `presentation/etapa2-final/CMP223-Etapa2-Apresentacao.pptx`;
- o relatório de 9 páginas `proposal/etapa2/CMP223-Etapa2-Parcial-ACM2_14.pdf`;
- e as notas que ele recebeu.

A E3 melhora essa entrega. Não cria outra. O material das aulas é a ferramenta para corrigir cada falha. O que já
funcionou fica como está.

## As causas reais das notas, segundo o professor (e-mail de 24/11/2026)

Esta seção vale mais que as hipóteses anteriores da tabela abaixo. O professor disse que olha **a entrega da E3**,
e não reconsidera a E2.

| Critério | Nota | Causa dada pelo professor | O que a E3 garante (verificável no .tgz) |
|---|---|---|---|
| DIFF | 0 | esperava **um slide** sobre as dificuldades encontradas | um slide próprio de dificuldades, apresentado, com problema → solução → evidência; e a seção no relatório |
| REPRO | 6 | o pack Guix (job 832008) e o script Slurm citados nos slides **não estavam no pacote entregue** | o .tgz é o diretório inteiro (`git archive` do commit final, com `.git`); conferência antes do envio: `reproducibility/guix-pack-*`, todos os `.sbatch`, dados e README com o comando único |
| LITERAL | 4 | os slides citam RMarkdown (.Rmd), mas **o .Rmd não estava no material** | o caderno .Rmd da E3 vai no .tgz e é renderizado pelo pipeline; cada gráfico é seguido do texto do autor |
| PRES e OPIN | 6 | sem segurança do aprendizado efetivo: slides densos e com **fonte pequena**; afirmações **sem respaldo no repositório**; "por que uma linha horizontal em 1?" (era razão 1×); não soube responder **"qual placa copia mais rápido?"** | no máximo 8 slides, fonte grande, pouco texto; toda afirmação de slide aponta para um arquivo do .tgz; nenhuma razão nem linha de referência em 1; a resposta "qual placa é mais rápida, por faixa de tamanho" decorada e ensaiada; apresentar com calma |

**Causa raiz de REPRO e LITERAL:** o pacote da E2 tinha só 52 arquivos (recorte feito por
`scripts/empacotar_etapa2_final.sbatch`); o commit de origem tinha 5.059, com 7 `.Rmd`, o pack Guix e os scripts.
O GitHub mostra o branch `main`, parado em 11/09. Por isso:

1. **Toda afirmação dos slides e do relatório precisa existir no .tgz.** Antes do envio, um script confere cada
   caminho citado nos slides e no relatório contra a lista do .tgz (`tar tzf`). Falta um arquivo → não envia.
2. O .tgz é testado numa cópia limpa extraída dele mesmo (não do repositório).
3. O branch padrão do GitHub tem de mostrar a E3 (decisão do autor: merge em `main` ou mudar o padrão).

## O que a E2 entregou e o que precisa mudar

| Critério (peso na E2) | Nota | O que a E2 entregou (evidência) | O que falhou | O que a E3 faz |
|---|---|---|---|---|
| DESC (1) | 10 | slide 2: tabela dos 11 hosts e as 6 etapas do job | nada | manter; tabela do pior para o melhor enlace (anotação de 16/11) |
| RESULTS (2) | 9 | slides 5 a 8: tendência, gargalo, pinned × pageable, resposta | títulos com razão (3,8×, 2,9×, 60×); faltou qual host é o mais rápido | ranking com IC por condição; tempo com eixo a partir de zero; diferença, nunca razão |
| DIFF (1) | **0** | **o slide 9 existia**: tabela com 9 dificuldades, causa, solução e registro | a nota não diz a causa. O slide era uma tabela densa, o 9º de 10, com 50 s previstos | dificuldades com poucas palavras, num slide que **seja apresentado**, mais a seção no relatório |
| REPRO (2) | 6 | slide 10: auditoria do plano ao dado bruto | não havia um comando único testado numa cópia limpa | `construir.sbatch` e `testar-copia-limpa.sbatch` (passou: job 839331) |
| DOE (2) | 8 | slide 3: fatorial de 160 condições, J por host | — | manter; acrescentar o aquecimento separado das medidas e a escolha de R por piloto |
| LITERAL (2) | **4** | relatório e notas escritos por agentes | a interpretação não era do autor | caderno Rmd com cada gráfico seguido do texto do Henrique; desde 03/12 o agente redige um rascunho marcado [REVISAR] que o Henrique reescreve |
| BOAS (2) | 10 | controle do ambiente, estado do host, SHA256 | — | manter; mais a checagem do host antes de medir e os gráficos de verificação por job |
| DSBOX (2) | 8 | Python e R com Guix | pipeline tidy pouco visível | R/tidyverse visível no caderno e nos scripts `entrega-e3/R/` |
| PRES (2) | **6** | 10 slides em 10 min, tabelas densas, falas de 45 a 75 s | slides demais e cheios; razões no título; sem take away | no máximo 8 slides, pouco texto, take away no 1º e no último; mesma identidade visual da E2 |
| OPIN (4) | **6** | — | consequência do resto, mais a sabatina | domínio do autor sobre cada número; ensaio cronometrado |

## Regras que saem daqui

1. **Identidade visual:** a E3 parte deste deck da E2. Mesmo modelo, cores, fontes, rodapé e logo, e a mesma pergunta
   no slide 1. Muda o conteúdo, não o visual (`slides.md`).
2. **Relatório:** parte do relatório da E2 (9 páginas, ACM). Cresce com o que responde às falhas acima, sem limite de
   páginas (09/12), conciso e sem excesso de prosa.
3. **DIFF:** o slide 9 foi apresentado (Henrique, 21/11) e a nota foi 0. Causa (professor, 24/11): ele esperava um
   slide sobre as dificuldades. Na E3 as dificuldades têm um slide próprio, com poucas palavras, cada uma com o
   problema, a solução e a evidência, e a seção no relatório.
4. **O que o professor cobrou na sabatina da E2** (Henrique, 21/11):
   - eixo começando em zero;
   - qual host é o melhor, em qual regime de tamanho e em qual modo (pageable ou pinned).
   - por que há uma linha horizontal em 1 (era a referência de razão 1×);
   - "qual é a placa que copia mais rápido?", que o autor não soube responder.
   A E2 não fazia essa comparação entre hosts. Ela é a resposta central da E3 (ranking com IC por condição).
5. Nenhuma peça nova entra se não corrigir uma linha desta tabela ou responder à pergunta.
