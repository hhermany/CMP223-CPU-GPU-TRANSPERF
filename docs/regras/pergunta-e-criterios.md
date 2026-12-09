# Pergunta e critérios de avaliação

## Pergunta de pesquisa (proposta da Etapa 1, não muda)

Texto fixo, palavra por palavra (o mesmo da E2 e do relatório; `slides.md`, trava 3):

"Como o custo da transferência RAM→GPURAM varia com o tamanho do buffer, o modo da memória host e a granularidade
das cópias nas plataformas do PCAD, e como esse comportamento se compara à direção inversa?"

Notação usada no trabalho: tamanho B, memória M (pageable ou pinned), granularidade K (chamadas), direção D.

## O que a Etapa 3 precisa responder (feedback da Etapa 2)

Com 11 hosts, GPUs, gerações e larguras de PCIe diferentes, **qual host copia mais rápido em cada uma das 160
condições, com IC95%**. Isso é parte da resposta à pergunta da proposta (o host é um fator), não uma segunda
pergunta: nos slides e no relatório não aparece como pergunta separada. Toda peça da entrega precisa ajudar a
responder a pergunta. Se não ajuda, não entra.

**Conclusão:** os números saem do build (`nFaixasLider`, `nFaixasLiderPag`, tabela de líderes) e são escritos sem
fórmula de efeito (`slides.md`, trava 6).

## Notas até aqui

| Etapa | Nota | Peso |
|---|---|---|
| E1 | 8,4 | 10 |
| E2 | 6,8 | 20 |
| E3 | ? | 70 |

Meta: E3 ≥ 8,5. Abaixo de 7,57 o conceito final cai para C.

Onde a E2 perdeu nota, e por quê:

Causas dadas pelo professor por e-mail em 24/11 (detalhe em `norte-etapa2.md`):

- **DIFF 0:** ele esperava um slide sobre as dificuldades encontradas.
- **REPRO 6:** o pack Guix (job 832008) e o script Slurm citados nos slides não estavam no pacote entregue.
- **LITERAL 4:** os slides citam RMarkdown, mas o .Rmd não estava no material entregue.
- **PRES 6 e OPIN 6:** slides densos com fonte pequena, afirmações sem respaldo no repositório, a linha horizontal em 1
  e a pergunta "qual placa copia mais rápido?" sem resposta.

## Exigências do enunciado que valem para toda a entrega (`Projeto.pdf`)

- **Requisitos mínimos da Etapa 3:**
  - ambiente, ferramentas e métodos;
  - resultados finais;
  - discussão crítica com interpretação, validação e limitações;
  - conclusões e recomendações com implicações práticas.
- **Relatório:** template ACM *Primary Article* 2.14 (`sample-acmsmall.tex`). O enunciado não fixa número de páginas.
  **Sem limite de páginas** (orientação do professor, confirmada pelo autor em 09/12/2026; a meta de 15 páginas de
  21/11 foi retirada). O relatório precisa ser conciso e coeso, em linguagem que uma pessoa lê sem esforço, e mostrar
  o trabalho do semestre inteiro, sem ser vago e sem excesso de prosa. Guia de escrita: Strunk e White, *The
  Elements of Style*; Hirsch, *Essential Communication Strategies*; Zobel, *Writing for Computer Science*.
- **Reprodutibilidade:** qualquer conclusão precisa ser auditável por cadernos que vão do projeto experimental à
  análise.
- **Uso de IA:** permitido, mas declarado no relatório **e nas apresentações**, com os 6 itens:
  1. identificação do agente;
  2. condições de uso (autonomia plena ou passo a passo);
  3. dados fornecidos;
  4. metodologia de uso e critérios para aceitar, rejeitar ou editar as respostas;
  5. como foi feita a verificação humana;
  6. quais seções, códigos ou resultados foram produzidos com IA.
- **Entrega:** um .tgz com o diretório de trabalho inteiro, versionado.

## Critérios da Etapa 3 (peso)

| Critério | Peso | O que precisa aparecer |
|---|---|---|
| DESC | 2 | Tabela dos 11 hosts, do pior para o melhor enlace; diagrama do workflow |
| RESUL | 6 | Ranking com IC em cada regime; tempo com eixo a partir do zero; resposta direta |
| DISC | 2 | Limitações: sistemas completos, deriva, caudas, base dos dados |
| CONCL | 4 | 3 recomendações com número e IC (texto do autor) |
| REPRO | 4 | Um comando dos dados brutos até figuras e tabelas, testado numa cópia limpa |
| DOE | 4 | Fatores, níveis, réplicas, aleatorização, J por host e por quê |
| LIT | 4 | Caderno com cada gráfico seguido da interpretação do autor |
| BOAS | 4 | Verificação das medidas, taxa de rejeição, comparação das duas campanhas |
| DSBOX | 4 | Pipeline tidy (R/tidyverse) visível |
| ARTE | 4 | Checklist de bons gráficos aplicado a todas as figuras |
| STAT | 4 | Histograma antes da média; média ou mediana justificada; COV; blocking por diferença |
| MODEL | 2 | Modelo linear revisto com as aulas de regressão; diagnóstico de resíduos |
| REV | 4 | Introdução curta: motivação, pergunta, contribuição |
| FORM | 2 | Template ACM compilando sem erro e sem marcas de pendência |
| RELAT | 6 | Relatório com uma mensagem, figuras legíveis, conciso e completo (sem limite de páginas) |
| APRES | 4 | No máximo 8 slides, take away no 1º e no último, slide de dificuldades, ensaio cronometrado |
| OPIN | 10 | Tudo acima, mais o domínio do autor na sabatina |
