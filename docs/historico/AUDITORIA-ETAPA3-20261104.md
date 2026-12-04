# Auditoria da Etapa 3 contra o enunciado (04/11/2026)

Referência: `manuscript/references/Projeto-requisitos.pdf` (critérios da Etapa 3, peso 70) e
`manuscript/references/checklist-graficos-recebido.pdf`. Estado auditado: commit `248df79`. Três revisões independentes,
só de leitura: (1) relatório contra os critérios; (2) código do benchmark, scripts e reprodutibilidade; (3) metodologia,
estatística, modelos e gráficos. Cada achado tem gravidade (A alta, M média, B baixa) e situação; a coluna "situação" é
atualizada nos commits seguintes.

## Veredito geral

O desenho experimental é sólido: fatorial completo, ordem sorteada por semente, job como unidade amostral, piloto fora das
estimativas formais, J fixado antes da coleta, nenhum dado removido. O benchmark não tem erro que enviese os resultados
(janela, divisão em K, verificação de integridade e códigos de retorno conferidos). Os problemas estão na **declaração dos
desvios em relação à proposta**, na **terminologia da Etapa 1**, em **lacunas de análise prometidas** (interações,
η_link por condição, comparações múltiplas), em **afirmações de reprodutibilidade mais fortes que o script garante** e
em pendências de forma (CCS, seção de IA, placeholders).

## Relatório (critérios DESC, RESUL, DISC, CONCL, REV, FORM, RELAT)

| # | G | Achado | Situação |
|---|---|---|---|
| R1 | A | Termos da Etapa 1 substituídos no texto ("banda" 70×, "fixada", "paginável", "volume", "semi-amplitude", "% do nominal", "latência"); figuras já usam os termos da proposta e legendas não | corrigido |
| R2 | A | "A única mudança desde a proposta" é falso: faltam declarar CPU 0 fixada, dimensionamento em dois níveis (N, J), estimando secundário, exceção do Tupi4, η_link só na saturação, CV, B e K categóricos na ANOVA | corrigido: Seção 4.4 e Tabela de desvios |
| R3 | A | Tupi4: o texto diz que J é o maior entre os dois estimandos; no Tupi4 a média exigiria 2.039 jobs e J = 51 veio da mediana | corrigido |
| R4 | A | CCS concepts removidos (estavam na Etapa 1) | corrigido |
| R5 | A | Seção de IA não cumpre os itens 5 e 6 (lista por seção; critérios de aceitação; mudança de "passo a passo" para autonomia supervisionada) e cita seções da Etapa 2 | corrigido; falta a declaração pessoal do autor (bloco azul) |
| R6 | A | `\acompletar` do DOI e `\rascunho` da revisão do autor aparecem no PDF | pendente do autor (publicação no Zenodo; texto pessoal) |
| R7 | M | Contradições numéricas: α (3,3/3,4 a 18,9/19 µs), "custo fixo" usado para α e para c0 + α, β ajustado × saturação medida, Grace2 83% × 85%, validação cruzada 2% × 2,2%, erro do modelo 2–5% × 1,9–5,2%, peso de K | corrigido |
| R8 | M | H3 julgada contra o próprio critério (M < 1,4% da variação); H4 sem limiar | corrigido: H3a/H3b e limiar de 10% para H4 |
| R9 | M | Linguagem causal no resumo e nas conclusões sobre comparações observacionais entre configurações | corrigido |
| R10 | M | Trabalhos relacionados num parágrafo; referências da Etapa 1 (Hockney, PCI-SIG, documentação AMD) removidas; BW_PCIe,ref não definido | corrigido |
| R11 | B | Legendas mínimas (alocação, validação cruzada), afirmação desatualizada na validação cruzada, referência à tabela errada no modelo de dois regimes | corrigido |
| R12 | A | A resposta à pergunta de pesquisa não estava explícita: tabela por fator, sem separar regimes nem a comparação com a direção inversa; números digitados à mão; nenhum slide de resposta | corrigido: Seção 5.1 com a pergunta literal e a resposta, Tabela de resposta gerada por `analysis/sintese_resposta.py` (termo da pergunta × regime de custo × direção inversa); slide 9 do deck |

## Metodologia, estatística e modelos (DOE, STAT, MODEL, BOAS)

| # | G | Achado | Situação |
|---|---|---|---|
| M1 | M | Interações priorizadas na proposta (M×K, B×K, B×M, B×D) só parcialmente reportadas | corrigido: caderno de modelos, seção 6; relatório, Seção 5 |
| M2 | M | 880 + 1.320 comparações sem correção para multiplicidade; H2 refutada por "qualquer condição" | corrigido: caderno de modelos, seção 4; relatório, Seção 5 |
| M3 | M | Validação do modelo por jobs ímpares/pares usa as mesmas (B, K): mede estabilidade, não extrapolação; colapso de n½ é qualidade de ajuste | corrigido: caderno de modelos, seção 5; relatório, Seção 5 |
| M4 | M | Dois regimes: o corte em 256 MiB deixava o regime de cima com um só B (β indeterminado) | corrigido: cortes com ao menos 2 B acima (medianas inalteradas: 3,4% e 3,6%) |
| M5 | M | η_link prometido por condição, reportado só na saturação | corrigido: caderno de modelos, seção 7; `eta-link-condicoes.csv` |
| M6 | B | IC t com J = 12 e 13 supõe normalidade das médias de job | corrigido: caderno de modelos, seção 8; relatório, Seção 4 |
| M7 | B | Estudos chamados de prospectivos que usam dados já vistos (P2 da cópia pela CPU, H4b do IOMMU) | corrigido: rotulados no texto |
| M8 | B | Pesos 1/t² usam a resposta observada (viés pequeno, CV entre jobs ≈ 1%) | declarado como limite no caderno |

## Código, scripts e reprodutibilidade (REPRO, DSBOX, LIT)

| # | G | Achado | Situação |
|---|---|---|---|
| C1 | A | A reconstrução marca como IDÊNTICO arquivo que nenhum passo regenera (não apaga as saídas antes); faltam o piloto, dois cadernos e figuras de slides; `RELATORIO-835253.md` afirma mais do que isso garante | corrigido |
| C2 | A | Integridade dos dados confere só `dados/campanhas`; `dados/diagnosticos` fica de fora (conferido à mão: OK) | corrigido |
| C3 | M | Estado da GPU (clocks, temperatura, enlace) é lido só depois do benchmark, não antes e depois como dizem README, controles e relatório | corrigido no relatório, README e controles; leitura prévia fica para coletas futuras |
| C4 | M | Sementes colidem entre hosts: Grace2 i101–i115 = Lunaris i01–i15 (base + índice + 100·grupo com J > 100); não enviesa estimativas por host | errata no relatório (Seção 4, rastreabilidade) |
| C5 | M | Caminhos fixos do autor (`/home/users/hhermany/...`, `squeue -u hhermany`) impedem a reprodução por terceiros; não há instrução de como obter o pack Guix | corrigido |
| C6 | M | O pacote de entrega usa `git archive` (só arquivos versionados) e ainda é o da Etapa 2 | corrigido: `scripts/empacotar_etapa3_final.sbatch`; bug do commit no script da Etapa 2 corrigido |
| C7 | B | `resumo.json` embute data e caminho absoluto e nunca coincide na reconstrução | corrigido: classificado como IDÊNTICO-META |
| C8 | B | README desatualizado (01/11, "em andamento", pergunta parafraseada); `reproducibility/README.md` ensina a compilar o benchmark v2; 228 documentos em `docs/` sem índice do que vale | corrigido |

## Gráficos (ARTE, checklist do professor)

| # | G | Achado | Situação |
|---|---|---|---|
| G1 | M | fig-mesma-gpu usa verde e duas cores quase iguais | corrigido |
| G2 | M | Eixos com termos antigos em quatro figuras (precisão, meia-banda, alocação, fracionamento) | corrigido |
| G3 | B | fig-variabilidade sem rótulo no eixo x; fig-memcpy perde rótulos com `check_overlap`; fig-validacao-cruzada sem explicação de acima/abaixo de 1 | corrigido |

## Apresentação

| # | G | Achado | Situação |
|---|---|---|---|
| P1 | M | Deck diz "3.960.000 cópias" (são medições); "8 hosts com 160/160" (são 7); "custo fixo por chamada" mistura α e c0 + α; β ajustado × saturação medida | corrigido |

## Resultados das análises acrescentadas (caderno de modelos, seções 4 a 8)

| Análise | Resultado |
|---|---|
| Holm (880 + 1.320 comparações) | Contagens quase iguais: pageable mais rápida em 161 (161 sem correção), pinned em 711 (712), K maior mais lento em 1.310 (1.310). H2 continua refutada: NVIDIA, H2D até 16 KiB, 26/27 com K = 1 e 27/27 com K > 1 |
| Validação sem um tamanho | Pinned, NVIDIA: 1,8% de erro mediano na interpolação (1,6% com todos os B), 4,8% ao extrapolar para 1 KiB, 1,3% para 256 MiB. Pageable (um regime) e AMD: 7,7% a 28,6% |
| Interações priorizadas | B × K de 4,0% a 10,0% da variação; B × M de 0,12% a 1,2%; B × D < 0,2%; M × K < 0,05% |
| η_link por condição | 0% a 10% em 4 KiB; 76% a 89% em 256 MiB onde o enlace é o limite; 46% a 64% nos três hosts Gen3 com limite comum ao nó |
| Bootstrap (Sirius, Blaise) | Nenhuma condição acima de 5%; meia-largura do bootstrap 0,87 e 0,90 vez a do IC t |
| Integridade dos dados | `dados/campanhas` (10 campanhas, 861 pacotes) e `dados/diagnosticos` (3 estudos, 240 arquivos): OK; `inspecao-xval` recebeu SHA256SUMS |

## Pendências que dependem do autor

1. Escrever a declaração pessoal na seção de IA (bloco azul `\rascunho`).
2. Decidir a publicação no Zenodo; com o DOI, substituir o `\acompletar` da Seção de reprodutibilidade (regenerar o pacote, que é anterior a estas correções).
3. Compilar no Overleaf e conferir o PDF (não há LaTeX no PCAD nem no Mac); commitar o PDF em `report/relatorio.pdf` antes de `scripts/empacotar_etapa3_final.sbatch`.
4. Saude segue fora do ar: auditoria do enlace e cópia pela CPU desse host ficam declaradas como não feitas.

## Reconstrução depois das correções

Job 835306 (draco1, 12 min 29 s), commit `af707e1`, com o script corrigido (saídas apagadas antes de regenerar):
72 arquivos idênticos byte a byte ao Git, 2 idênticos exceto metadados de execução (`generated_utc`, `snapshot`),
nenhum diferente, nenhum não regenerado, 51 HTML/PDF/PNG/PPTX regenerados, nenhum passo com falha
(`reproducibility/reconstrucao/RELATORIO-835306.txt`). A execução anterior (835305, commit `122aa68`) mostrou as
três tabelas cujo gerador mudou sem a `.tex` ter sido regenerada e duas cópias da campanha que nenhum passo recriava;
ambos corrigidos em `af707e1`.

## Cidia: teste de concorrência e motor de cópia (04/11/2026)

Plano registrado antes (`b044a60`; emenda do controle `c482f97`), dados em
`dados/diagnosticos/cidia-concorrencia-20261104/`, resultado em `diagnosticos/cidia-concorrencia-20261104/RESULTADO.md`.
H1 confirmada (duas GPUs juntas: 1,9 vez uma GPU; o limite é de cada GPU ou porta, não do nó). H3 confirmada (o kernel
lê a memória do host a 11,7 GB/s, 1,48 vez a cópia; no controle, Poti2, 1,00 vez): o limite das cópias H2D do Cidia
está no motor de cópia; o candidato é o MaxReadReq, pedido aos administradores. H2 não testável (sem acesso direto
entre pares). A expressão "limite comum ao nó" (Blaise, Hype5, Cidia) foi trocada por "o mesmo em todas as GPUs do
nó" no relatório, na tabela de resposta e no deck, porque o teste mostrou que no Cidia o limite não é compartilhado.

## Resposta dos administradores e volta do Saude (05 e 06/11/2026)

MaxReadReq 512 e MaxPayload 128 bytes no Cidia: a causa do limite do motor de cópia segue em aberto (regra registrada).
Saude de volta com duas GPUs: cópia pela CPU (9,86 GB/s) e auditoria do enlace (76%) incorporadas; auditoria cobre os
11 hosts; o teto min(β, m) vale em 21 de 22 casos (exceção: Saude em D2H). Ver os `RESULTADO.md` dos três estudos.
