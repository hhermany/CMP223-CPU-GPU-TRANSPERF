# Etapa 2 (parcial): onde cada requisito do enunciado é atendido

Enunciado: `manuscript/references/Projeto-requisitos.pdf`, Seção 3. Objetivo da etapa: "mostrar efetivo progresso da
análise e validar os métodos aplicados, por exemplo, discutindo se as escolhas iniciais foram adequadas".

## Requisitos mínimos

| Requisito | Na apresentação | No Git |
|---|---|---|
| Progresso efetivo | slide 1 (situação de cada etapa do trabalho) | `README.md` (estado), `docs/historico/AUDITORIA-ETAPA3-20261104.md` |
| Validar os métodos, discutindo se as escolhas iniciais foram adequadas | slide 4 (cada escolha da Etapa 1: adequada ou não, evidência, ajuste) | relatório: Tabela de desvios (Seção 4) e "Avaliação das escolhas iniciais" (`report-etapa2/sections/10-andamento.tex`) |
| 1/ Descrição do ambiente de teste | slide 2 (máquinas, GPU, enlace, CPU, runtime, driver; Slurm, Guix; o que cada job executa) | `report/tabelas/ambiente.tex`, `manuscript/etapa3-formal/ambiente/ambiente-hosts.csv`, `docs/CONTROLE-EXPERIMENTAL.md` |
| 2/ Resultados preliminares com gráficos e tabelas: tendências, gargalos, comparações | slides 5 (tendência), 6 (gargalo), 7 (comparação), 8 (resposta à pergunta) | `report/sections/05-resultados.tex`, cadernos em `manuscript/etapa3-formal/` |
| 3/ Dificuldades encontradas e soluções | slide 9 | relatório: Tabela de dificuldades (`report-etapa2/sections/10-andamento.tex`); diário `docs/CADERNO-ETAPA3-PILOTO-P20.md` |

## Critérios de avaliação

| Critério | Onde |
|---|---|
| DESC — ambiente de teste | slide 2; Tabela de ambiente do relatório |
| RESULTS — resultados preliminares com gráficos e tabelas | slides 5 a 8; Seção 5 do relatório |
| DIFF — dificuldades e soluções | slide 9; tabela de dificuldades do andamento |
| REPRO — reprodutibilidade | slide 10; `docs/TRILHA-DE-AUDITORIA.md`; `reproducibility/README.md`; `scripts/reconstruir_resultados.sbatch` |
| DOE — projeto experimental (código de design) | slide 3; `analysis/projeto_experimental.R`, `workflow/campanha-formal-etapa3-20261028.json` |
| LITERAL — programação literal | cadernos RMarkdown `manuscript/etapa3-formal/{caderno,modelos,resposta/caderno,complementares}/*.html`, com interpretação em cada seção |
| BOAS — controle experimental | slide 4 (controles); `docs/CONTROLE-EXPERIMENTAL.md`; planos registrados antes de cada coleta |
| DSBOX — ferramentas de ciência de dados | R (tidyverse, ggplot2, RMarkdown) e Python num pack Guix fixado; Slurm; Git |
| PRES / OPIN | o deck (`presentation/etapa2-final/`) e este mapa |
