> Parecer vigente: `PARECER-CRITICO-ETAPA2-20261026.md`. Há lacunas na seleção dos resultados e demonstração dos critérios. As descrições de integração abaixo são inventário de evidências, não certificação de aderência suficiente.

> Candidata atual: `historico/PROJETO.json`, deck de 10 slides totais, sem apêndices, para 10min, comparação e fundamentação N/J, instrumento v3 validado e lote inicial por host. `docs/historico/apresentacao-10min-20261026/` registra a revisão atual; recibos anteriores são históricos. As tabelas abaixo preservam o histórico de aderência, sem atribuir nota ou aprovação humana.

# Critérios da entrega parcial e evidências

Fonte normativa: `manuscript/references/Projeto-requisitos.pdf`, idêntico ao `Projeto.pdf` anexado por Henrique, SHA256 `7eadfd50aeb0463d7820782a639a9c0298336939102fff9775a649085c52f0e9`. Leitura das três páginas e inspeção visual da tabela da página 1 em 26/10/2026. Esta matriz verifica aderência; não atribui nota.

## Rubrica da seção 3.1

| Critério | Peso | Evidência existente | Trabalho para fechar a parcial | Critério verificável de término |
|---|---:|---|---|---|
| DESC | 1 | `docs/historico/inventario-maquinas.md`, manifests, `manuscript/etapa2-parcial.md` | Conferir identificação das onze configurações e versões efetivamente medidas | Ambientes descritos com fonte por campanha; indisponível e observado distinguem-se de controlado |
| RESULTS | 2 | Base principal de 20 jobs/89.600 medidas; calibração separada; tabelas/figuras em `manuscript/` | Integrar uma seleção clara de comparações B/M/D/K e cobertura Draco/Sirius, com coortes identificadas | Cada valor/figura remete ao bruto e script; unidades, N/J e variabilidade explícitos; interpretação preliminar coerente |
| DIFF | 1 | Caderno científico, falhas do relógio/consulta Slurm, emenda temporal e limitação H2D | Resumir dificuldades, soluções verificadas e pendências relevantes | Cada dificuldade tem evidência, efeito, tratamento e limite; hipótese não aparece como causa comprovada |
| REPRO | 2 | Fontes, logs, hashes, auditoria das 38 campanhas, provas R/Guix e render de uma bateria | Incluir insumos das saídas apresentadas e conferir o caminho de reconstrução da versão candidata | Extração nova permite conferir hashes e reconstruir as saídas declaradas no ambiente identificado; dependências e alcance registrados |
| DOE | 2 | Fatorial no benchmark, ordem/seed nos CSVs/manifests, `workflow/escopo-etapa2.json` | Mostrar código que gera o desenho e diferenças entre piloto, calibração e futuro formal | 10×2×2×4=160 reproduzível, B total/K chamadas; N interno e J entre jobs separados; onze plataformas preservadas |
| LITERAL | 2 | `analysis/etapa2.Rmd`, manuscrito, recibo 833139 | Atualizar interpretação e saída executável para o recorte efetivamente entregue | Código e interpretação conectados; comando, entradas e versão do render identificados; revisão humana continua identificada |
| BOAS | 2 | Matriz de controles PCAD, snapshots e proveniência, diagnósticos e falhas preservadas | Explicar controle efetivo, observação e limitações do verificador/da replicação | Janela/warm-up/ordem/integridade descritos fielmente; limites não ocultados; não se exige controle administrativo inexistente |
| DSBOX | 2 | R, tidy data, dplyr/readr, ggplot2, RMarkdown e Git no fluxo | Demonstrar aplicação dessas ferramentas às perguntas e figuras escolhidas | Fonte executável e saída correspondente; não alegar ferramenta apenas por estar citada ou instalada |
| PRES | 2 | PPTX editável, dados dos gráficos, gerador e roteiro | Congelar conteúdo, reconstruir deck corrigido e fazer revisão visual/ensaio | Slides legíveis e coerentes com os números e escopo atuais; autor consegue explicar método, resultados e limites |
| OPIN | 4 | Confronto Etapa 1→código→dados, progresso e revisões do método | Sintetizar o que as medições ensinaram e o que mudou justificadamente | Narrativa sustentada por evidências; avaliação efetiva cabe ao professor |

Total: 20. Os pesos e os critérios vêm do PDF; os critérios operacionais de término da última coluna são a aplicação proposta ao projeto.

## Requisitos transversais

- Seções 1 e 3: apresentação à turma, ambiente, resultados preliminares, dificuldades/soluções e validação das escolhas iniciais.
- Seção 5.2: conclusões auditáveis por scripts/cadernos, com versionamento.
- Seção 5.3: declarar agente, autonomia, entradas, fluxo e critérios, partes afetadas e validação humana. `docs/uso-de-ia.md` registra o trabalho; a revisão final do grupo não é presumida.
- Seção 6: `.tgz` do diretório de trabalho necessário à avaliação. Definir inventário integral do conteúdo avaliado, incluindo brutos usados nas figuras, fontes, análises, slides, texto e evidências. Classificar dependências externas e validar o pacote extraído.
- Seção 5.1: ACM 2.14 é exigência do relatório final. O PDF não exige um novo relatório ACM final nem PDF adicional dos slides para fechar esta parcial.

## Fronteira entre Etapas 2 e 3

### Evidência consolidada na candidata revisada

| Critério | Integração atual |
|---|---|
| DESC / DIFF / OPIN | `COMPARATIVO-ETAPAS-1-2-3.md`, manuscrito §9 e slides 1–3/6/8–10 cruzam proposta, execução, dificuldades, correções e alcance. |
| RESULTS | 33 figuras, 880 pares de memória, distribuição e extremos preservados; precisão em seis plataformas J3 e modelos quantitativos com avaliação por jobs. Slides 4–7; figuras suplementares nos cadernos. |
| DOE | Onze configurações e fatorial 160 preservados; N/J e projeções condicionais explícitos. Código/planos e slides 1/8–9; amostra formal não aprovada. |
| REPRO | Brutos das 38 campanhas versionados, 3.200 médias reconstruídas, reexecução Python de figuras/tabelas, comparação do deck e extração nova do pacote. Alcance R/físico declarado. |
| LITERAL / DSBOX | RMarkdown histórico, caderno visual com código/interpretação, duas análises Python por API, CSVs/proveniência e balanço interpretado no manuscrito/comparativo. |
| BOAS | Janela/warm-up reais; coortes avaliadas; controles PCAD documentados; casos negativos em CUDA/HIP confirmam o limite do H2D e testam um protótipo forte, sem misturar tempos diagnósticos. |
| PRES | Deck atual de 10 slides totais e PDF de10 páginas, sem apêndices; modelo original do VSCode. Comparativo, resultados, contagens, piloto fundamentado e tempo Slurm; detalhes nas notas, nativos editáveis e revisão visual. `GUIA-DEFESA-ETAPA2.md` apoia o ensaio ainda pendente. |

Recibos atuais: `entrega-revisada-20261026/`. Essa integração é uma verificação técnica de aderência, não nota atribuída, revisão humana concluída ou conclusão da campanha formal.

A Etapa 2 exige progresso real e validação dos métodos. A meta IC95%/5% e a amostra formal são compromissos metodológicos da proposta que precisam ser avaliados e relatados. A rubrica não exige completar a campanha formal inteira para apresentar a parcial. Insuficiência de precisão e dificuldades de validação entram como resultados metodológicos e próximos passos explícitos. As guardas `validate_formal_decision`/`n_decision` continuam aplicadas à coleta formal.

Uma entrega parcial revisada pode ficar tecnicamente pronta enquanto a campanha formal permanece não aprovada. Isso exige que resultados, slides e caderno se identifiquem como preliminares e descrevam suas limitações. Cumprimento da meta futura, independência e validação humana não serão simulados por estados JSON.

O prazo 08/11/2026 às 23:59 foi confirmado na atividade autenticada em 26/10; status “Nada foi enviado”. Registro: `docs/historico/aulas-20261026/leitura-complementar.json`. O PDF anexado não contém data de entrega ou duração da apresentação.

## Aplicação direta do material recebido em 26/10

`docs/historico/SINCRONIZACAO-AULAS-2026-10-26.md` cruza os 19 PDFs locais, o cronograma, a Aula 19 e os conteúdos pertinentes do DSBox com as decisões do benchmark. O comando `analysis/apresentacao_dados.py` gera 33 figuras de 52.800 medições suplementares reais, com caderno, dados das figuras e hashes em `manuscript/apresentacao-dados-20261026/`. Essa evidência amplia RESULTS/REPRO/LITERAL/DSBOX e a discussão de BOAS. Não fecha automaticamente a integração ao deck/pacote nem aprova DOE formal ou inferência entre jobs.

## Atualização de 9/11/2026: entrega da Etapa 2 (revisada com a seção de continuidade)

Esta seção atualiza a matriz para a entrega da Etapa 2 (pacote `CMP223-Etapa2-HenriqueHermany-20261109T0150Z-da82b53`, validado no job 835760). As linhas acima registram o histórico de 26/10 e não foram alteradas.

| Critério | Evidência na entrega | Situação |
|---|---|---|
| DESC (1) | `proposal/etapa2/sections/02-ambiente.tex` (tabela das onze plataformas, enlace observado e J); `presentation/etapa2-final/CMP223-Etapa2-Final.pptx`, slides 2 e 4 | Fechado no texto; conferir com a revisão do autor |
| RESULTS (2) | `proposal/etapa2/sections/05-resultados.tex` com as figuras g1, g2 e g3; `presentation/etapa2/conclusao/` com CSVs de resumo e SHA256 do job 835742 | Fechado: cada figura remete a um CSV e a um script versionado |
| DIFF (1) | `proposal/etapa2/sections/06-dificuldades.tex` (enlace Beagle, sysfs do Cidia, Saude, protocolo v3, anomalia Lunaris, Tupi4, numactl) | Fechado; hipóteses marcadas como tal |
| REPRO (2) | `proposal/etapa2/sections/07-reprodutibilidade.tex`; pacote validado no job 835760 (hashes OK, dados brutos OK, reexecução idêntica) | Fechado |
| DOE (2) | `proposal/etapa2/sections/04-campanha.tex`; `workflow/campanha-formal-etapa3-20261028.json`; 10×2×2×4 = 160 condições, N = 30, J por plataforma | Fechado |
| LITERAL (2) | `proposal/etapa2/sections/05-resultados.tex`, com interpretação e o que os dados não respondem | Fechado no texto; revisão humana |
| BOAS (2) | `proposal/etapa2/sections/03-workload.tex`; `docs/historico/CONTROLE-DO-AMBIENTE.md` (controlado, observado e não controlado) | Fechado |
| DSBOX (2) | R com ggplot2 e tidyverse em `analysis/conclusao_etapa2.R`; Git; Slurm; Guix; ferramentas listadas em `07-reprodutibilidade.tex` | Fechado |
| PRES (2) | Deck final `presentation/etapa2-final/CMP223-Etapa2-Final.pptx` (11 slides) | Pendente: ensaio e revisão visual do autor |
| OPIN (4) | `proposal/etapa2/sections/01-continuidade.tex`: confronto proposta, implementação e dados, com o que mudou e por quê | Fechado no texto; avaliação do professor |

Requisitos transversais:
- Seção 5.1 (ACM 2.14): `proposal/etapa2/main.tex` com o modelo da Etapa 1. Compilação pendente no Overleaf ou no LaTeX do pack Guix.
- Seção 5.2 (reprodutibilidade): cadeia pergunta, protocolo, observação, análise e evidência, em `07-reprodutibilidade.tex`.
- Seção 5.3 (IA): declaração preenchida em `proposal/etapa2/sections/09-escopo-ia.tex`, com Claude Code, ChatGPT e Perplexity. Pendente: revisão final do autor.
- Seção 6 (entrega): pacote `.tgz` gerado e validado no PCAD em `~/cmp223-entregas/etapa2-final-20261109T0150Z-da82b53/`.
