# Mapa: cada arquivo da pasta "CMP223 - Materiais" e onde ele virou regra

Lido em 21/11/2026 a partir de `~/cmp223-fontes/texto/` (52 textos) e `~/cmp223-fontes/original/Anotacoes/`.
Nenhum arquivo ficou sem leitura. Os arquivos `_files/`, `.html` repetidos e `aula20-stat (1).pdf` são cópias de
outros já listados.

| Arquivo | Conteúdo | Regra em |
|---|---|---|
| `Projeto.pdf` | enunciado, critérios, IA com 6 itens, ACM, .tgz | `pergunta-e-criterios.md` |
| `Cronograma_2026-2.pdf` | datas, apresentação em 14 ou 16/12 | `pergunta-e-criterios.md`, `README.md` |
| `Notas Etapa 1`, `Notas Etapa 2` | notas por critério | `pergunta-e-criterios.md` |
| `Feedback Lucas.docx` | medir só a transferência; enlace, placa e tamanho; benchmark contra a banda anunciada; nó exclusivo | `coleta-e-controle.md` (O que se mede) |
| `ESTUDO SOBRE O TRABALHO.txt` | estudo do autor: preflight, workflow, Nix/Guix, PCIe, lanes | `coleta-e-controle.md` (checagem e registro) |
| E1 e E2 entregues (`.tar.gz`) | deck e relatório anteriores | `slides.md` (identidade visual) |
| `aula01-*` | objetivo da análise; entrega em Git e .tgz; sem Excel | `coleta-e-controle.md` (Entrega) |
| `aula02-erros-comuns` | erros comuns, jogos de razão, 5 passos sistemáticos | `coleta-e-controle.md` (O que se mede; Abordagem) |
| `aula03-selecao` | técnica de avaliação; medição exige protótipo | `coleta-e-controle.md` (Abordagem) |
| `aula04-selecao-metricas` | tempo, taxa e recurso; média e variabilidade | `coleta-e-controle.md` (O que se mede) |
| `aula05-SMPE_overview`, `aula06-epistemology` | reprodutibilidade; teste arriscado; "nunca dizer confie em mim" | `README.md` (nada sem fonte) |
| `aula07-reproducible_research` | caderno, proveniência, controle de versões e geradores aleatórios | `coleta-e-controle.md` (Registro), `graficos-e-estatistica.md` (programação literada) |
| `aula09-*` design of experiments | fatores, níveis, réplicas, interação, fatorial | `coleta-e-controle.md` (Abordagem) |
| `aula10-workload` | carga sintética, repetível e controlável | `coleta-e-controle.md` (O que se mede) |
| `aula11-medicao`, `aula12-instrumenta` | sobrecarga, resolução, rastreamento | `coleta-e-controle.md` (Medição) |
| `aula13-ERAD_RS_Controle` (texto e slides), `Good practices for HPC` | 2 fases; binding, frequência, turbo, HT; registro automático (`lstopo`, `lspci`, `ldd`, `env`) | `coleta-e-controle.md` (Controle; Registro) |
| `aula14-literate_programming` | CSV bruto com metadados; nada à mão; texto, código e resultado juntos | `graficos-e-estatistica.md` |
| `aula15_*`, `aula16_*`, `Tidy data`, `Links para Aulas 14-15-16-19` | R, ggplot2, tidy, dplyr, joins, pivot | `graficos-e-estatistica.md` (Gramática e código) |
| `aula19-viz`, `aula19-pdf2`, `aula19-pdf3`, `aula19_deck3*` | arte de apresentar dados; checklist; histograma e binwidth | `graficos-e-estatistica.md` (Gráficos; Checklist) |
| `aula20-*` | média, mediana, COV, SIQR, quantis | `graficos-e-estatistica.md` (Estatística) |
| `aula21-introduction_to_statistics_part1`, `aula21-Art-reppar2016` | IC, comparação, blocking; DoE parcimonioso | `graficos-e-estatistica.md` (Estatística; anotação de 18/11) |
| `aula22-3_statistics_part2` | hipóteses das réplicas; 4 gráficos de verificação; extremos; roteiro de Jain | `graficos-e-estatistica.md` (Verificação gráfica) |
| `aula23-regressao-linear-pt-br` (23/11) | mínimos quadrados em y, `lm()`, hipóteses, IC dos coeficientes, linearizar pelo domínio | `graficos-e-estatistica.md` (Regressão) |
| `aula24-diagnostico-modelo-linear-pt-br` (25/11) | 4 gráficos de resíduos, R² não valida, Anscombe, IC × predição, extrapolação | `graficos-e-estatistica.md` (Regressão) |
| `aula25-modelos-lineares-pt-br` (30/11; recebido antes) | fórmulas, `factor`, interação, 2^k como regressão, log, pesos, parcimônia, AIC, teste F | `graficos-e-estatistica.md` (Regressão) |
| Anotações das aulas 1 a 6 e 9 | métodos, fatores, cpufreq/turbo, Guix, pinning/NUMA, DoE, sementes | `coleta-e-controle.md` |
| `Anotacoes Aula 13` | registrar tudo do hardware a cada experimento; pinning; stdout/stderr; pré-análise; proveniência; RNP | `coleta-e-controle.md` |
| `AULA 14-10-26`, `AULA 16-11`, `AULA 18-11` | gramática dos gráficos; resumo de dados; comparar hardware | `graficos-e-estatistica.md` |
