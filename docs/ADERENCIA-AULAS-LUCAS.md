# Aderência metodológica às aulas consultadas no Moodle

Este mapa confronta os tópicos visíveis no índice do curso AGL10900/CMP223 no Moodle UFRGS (`course/view.php?id=163540`) e os critérios do `Projeto.pdf` com artefatos verificáveis do projeto. Ele demonstra aplicação de conceitos no trabalho; não afirma que todas as aulas, leituras, exercícios ou atividades de presença foram concluídos.

| Aula/tópico indicado no Moodle | Como aparece neste projeto | Evidência verificável | Estado e limite |
|---|---|---|---|
| Aula 02 — erros comuns e abordagem sistemática | Preserva extremos/falhas, diferencia anomalia de causa e usa sequência/ECDF/sensibilidade de classes para investigar | `docs/CADERNO-INTERPRETACAO-2026-10-18.md`; `docs/REVISAO-CIENTIFICA-2026-10-24.md`; `analysis/etapa2.R` | Aplicado aos pilotos; nenhuma causa universal foi provada |
| Aula 03 — técnicas de avaliação | Escolhe medição nativa por microbenchmark para observar cópias bloqueantes RAM–GPU | `benchmark/gpu_transfer_benchmark.cu`; `benchmark/gpu_transfer_benchmark_hip.cpp`; manuscrito, seções 1–3 | Escopo restrito ao serviço de transferência; não representa kernels de aplicações |
| Aula 04 — métricas | Define latência até conclusão e banda efetiva observada pelo host, fórmula, unidades, janela e estimandos distintos | `docs/metricas.md`; `manuscript/etapa2-parcial.md`, seção 3; `analysis/etapa2.Rmd` | Banda e latência vêm das mesmas medições; não são evidências independentes |
| Epistemologia e pesquisa reprodutível | Liga afirmações a observações, limita inferência causal e identifica hipóteses, proveniência, falhas e limites | `docs/CADERNO-CIENTIFICO-2026-10-24.md`; `docs/CONTROLES-E-LIMITES-PCAD.md`; `scripts/fluxo_etapa2.py` | Reexecução numérica não substitui repetição física nem valida pressupostos |
| Aula 09 — desenho experimental | Fatorial completo B×M×D×K, 160 condições, ordem conjunta aleatorizada, seed registrada e unidade de replicação job | `docs/desenho-experimental.md`; `workflow/calibracao-prospectiva-2026-10-24-v2.json`; `manuscript/etapa2-parcial.md`, seção 3 | Precisão de 5% não atingida em todas as condições; campanha formal ainda não aprovada |
| Aula 10 — workload | Mantém volume total B e usa K chamadas de B/K bytes; separa H2D e D2H e explicita memória pageable/pinned | `benchmark/`; `analysis/etapa2.R`; `manuscript/etapa2-parcial.md`, seções 1 e 3 | Microbenchmark escolhido para isolar o serviço; não extrapolar para toda aplicação |
| Aula 11 — medição | Declara relógio monotônico, aquecimento, sincronização prévia/ao final, região cronometrada e verificações fora da janela | `benchmark/gpu_transfer_benchmark.cu`; `benchmark/gpu_transfer_benchmark_hip.cpp`; protocolo `completion-sync-v2` | Medida inclui chamadas, eventual staging e espera; não é tempo puro do link PCIe |
| Aula 12 — monitor de execução | Registra Slurm, IDs, dependências, retornos e fotografias temporais de estado | `docs/scientific-validation-20261025/calibration-state-20261025T012142Z.json`; `docs/CADERNO-CIENTIFICO-2026-10-24.md` | Monitorar estado não controla frequência, temperatura, firmware ou interferência do sistema |
| Aula 13 — controle experimental e HPC | Usa coleta Slurm em nós autorizados, projeto com fatores/respostas, seed e ordem aleatória; faz registro de plataforma/software e preserva logs e dados | `docs/CONTROLES-E-LIMITES-PCAD.md`; `docs/REPRODUCAO-FLUXO-GUIX.md`; `workflow/`; `manuscript/evidence/calibration-20261024/` | O capítulo e o PDF de slides dizem que os controles dependem do workload e devem ser específicos para GPU. Exclusividade solicitada e snapshots pré/pós não garantem estado estável durante cada transferência; falta declarar telemetria contínua indisponível e critérios de validade para a campanha final |
| Aula 14 — programação literária | Associa código, tabelas, figuras, proveniência e interpretação no relatório/caderno | `analysis/etapa2.Rmd`; `analysis/relatorio-parcial.Rmd`; `manuscript/etapa2-parcial.md` | A interpretação integrada está no manuscrito; o caderno por bateria ainda precisa de render final no runtime R definido |
| Aula 15 — R/Quarto | Usa R, RMarkdown/knitr, readr, dplyr e ggplot2 para transformação, análise e comunicação | `analysis/etapa2.R`; `analysis/etapa2.Rmd`; `analysis/relatorio-parcial.Rmd` | RMarkdown está demonstrado; não se afirma uso de Quarto como ferramenta de produção |
| Aula 16 — exploração, ggplot2 e tidy data | Usa CSV em formato tabular, transformação por fatores e figuras com facetas, sequência, ECDF e histogramas | `analysis/etapa2.R`; `analysis/entre-jobs.R`; `analysis/sensibilidade-pilotos.R` | Figuras exploratórias não provam causa; histograma é acompanhado por diagnósticos sem classes |
| Data Science in a Box — exploração e visualização | Adota fluxo de dados tidy, análise reproduzível e escolhas visuais explicitadas | `analysis/`; `manuscript/etapa2-parcial.md`, seção 6 | A aplicação metodológica não significa que a atividade de presença ou todos os módulos tenham sido concluídos |

## Estado da conferência direta do Moodle em 25/10/2026

A sessão autenticada permitiu rever o índice do curso, o `Projeto.pdf`, a atividade Etapa 3 e o material complementar da Aula 13. Foi lido o capítulo de 19 páginas “Boas Práticas para Experimentos Computacionais de Alto Desempenho” e consultado o PDF de slides de 79 páginas (com builds/animações repetidos). Não afirmo leitura integral das demais aulas, atividades ou notebooks. A crítica de Raj Jain usa seu sumário oficial e slides de aula sobre seleção de técnicas e métricas; não afirma leitura do livro integral. Ver `docs/VALIDACAO-CIENTIFICA-ETAPA2-ETAPA3-2026-10-25.md` para os princípios, o cruzamento com a evidência e os limites.

### Princípios da Aula 13 verificados diretamente

- Duas fases: controle/coleta automatizados guiados pelo desenho; análise e interpretação depois da execução.
- Definir fatores e respostas, escrever as combinações do projeto em arquivo, randomizar a ordem e executar o plano por script.
- Automatizar, em cada execução, o registro das informações da plataforma e do software, além das variáveis específicas do workload.
- Reduzir variabilidade apenas por controles relevantes ao sistema; a lista de CPU/rede do material é não exaustiva. O capítulo alerta explicitamente que experimentos com GPU precisam de diretivas próprias.
- Manter um companion reexecutável com caderno de notas, dados brutos e código; a lista de verificação de figuras inclui adequação ao dado, unidade/rótulos, incerteza, legenda/contexto e comentários no texto.
- Separar repetibilidade, replicabilidade e reprodutibilidade conforme muda a equipe/configuração; um pacote que recompila análise não comprova uma nova execução física independente.

Aplicação ao projeto: há desenho completo B×M×D×K, ordem/seed auditadas, registros por job, dados brutos preservados e análise automatizada. Ainda faltam render final do caderno e controles GPU/PCIe observáveis durante a janela; as conclusões devem permanecer condicionadas ao protocolo e ao ambiente medido.

## Critério de leitura

“Aplicado” significa que há código, decisão ou evidência identificável correspondente. Não significa domínio de todo o conteúdo, nota prevista ou conclusão científica. As limitações acima fazem parte da interpretação da Etapa 2 e devem ser mantidas na apresentação oral.

## Fontes do curso

- [Curso CMP223 no Moodle UFRGS](https://moodle.ufrgs.br/course/view.php?id=163540) — índice e materiais consultados em 25/10/2026.
- [Aula 13 — slides de controle experimental](https://moodle.ufrgs.br/pluginfile.php/8719752/mod_resource/content/1/2020_ERAD_RS_Controle_slides.pdf) — PDF de 79 páginas/builds, de Vinícius Garcia Pinto, Lucas Leandro Nesi e Lucas Mello Schnorr.
- [Aula 13 — capítulo complementar](https://moodle.ufrgs.br/pluginfile.php/8719753/mod_resource/content/1/2020_ERAD_RS_Controle.pdf) — capítulo de 19 páginas sobre boas práticas para experimentos HPC.
- Raj Jain: [sumário oficial](https://www.cse.wustl.edu/~jain/books/perf_toc.htm), [aula oficial de métricas](https://www.cse.wustl.edu/~jain/cse567-08/ftp/k_03tam.pdf), [tutorial de DOE](https://www.cse.wustl.edu/~jain/tutorials/ied_tut.htm) e [aula de introdução a DOE](https://www.cse.wustl.edu/~jain/cse567-17/k_16ied.htm). O texto integral do livro não está disponível nesta revisão.
- [Projeto.pdf — requisitos e avaliação do trabalho](https://moodle.ufrgs.br/pluginfile.php/8719727/mod_resource/content/3/Projeto.pdf) — critérios da Etapa 2, reprodutibilidade via cadernos e divulgação de uso de IA.
