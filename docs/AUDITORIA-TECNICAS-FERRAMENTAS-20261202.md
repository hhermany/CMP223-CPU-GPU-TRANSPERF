# Auditoria: técnicas e ferramentas usadas, com propósito ou só por usar (02/12/2026)

Pedido do autor (02/12): ler todo o material das aulas e conferir se cada técnica e cada ferramenta do trabalho tem
aplicação real no estudo, isto é, se enriquece ou melhora o resultado, e não foi posta só porque apareceu numa aula.

**Régua usada.** Na conversa de feedback depois da E1 (`Feedback Lucas.docx`), o professor criticou exatamente isto:
"pegou todas as ferramentas que foram comentadas em aula e diz: vou falar de tudo isso", e pediu para "botar o pé no
chão": um benchmark próprio em CUDA/HIP, memória pinned, cópia, sincronização e cronômetro; fatores que importam:
lanes, placa e tamanho; comparar com a banda anunciada. Cada item abaixo responde a três perguntas:

1. Que pergunta do estudo ele responde?
2. O que mudaria no resultado sem ele?
3. Onde ele roda: em qual arquivo, chamado por qual comando?

O que não passa nas três é marcado como histórico ou como não usado.

**Fontes lidas para esta auditoria:**
- os 52 textos de `~/cmp223-fontes/texto/` (aulas 1 a 22, Data Science in a Box, ERAD 2020, Good Practices, enunciado,
  notas e feedback);
- os PDFs das aulas 23, 24 e 25;
- as anotações do autor das aulas 1 a 6, 9 e 13, de 14/10, 16/11, 18/11, 23/11, 25/11 e 30/11.

Código conferido no commit `1282037` (PCAD, branch `etapa3`) e na lista de arquivos do Git (6.871 arquivos).

## 1. Técnicas das aulas: onde estão e o que acrescentam

### Desenho do experimento (Aulas 2, 3, 9 e 13; reppar 2016)

| Técnica | Aula | Onde roda | O que acrescenta ao estudo (sem ela...) | Veredito |
|---|---|---|---|---|
| Medição em sistema real, com programa próprio | 2, 3; feedback E1 | `benchmark/v3/*.cu`, `*_hip.cpp` | É o objeto: medir o tempo da cópia sem biblioteca que esconda a sincronização. Simulação foi descartada pelo professor (o SimGrid não modela PCIe) | essencial |
| 5 passos sistemáticos (objetivo, serviços, métricas, parâmetros, fatores) | 2 | relatório 3 e 4; `docs/CONTROLE-EXPERIMENTAL.md` | Separa fatores (B, M, D, K) de parâmetros fixados (CPU 0, N, aquecimento) e observados (enlace, driver). Sem isso, o host seria tratado como fator causal | essencial |
| Fatorial completo (160 condições), nunca um fator por vez | 9, 13 | plano `workflow/campanha3-*.json`; `entrega-e3/R/projeto.R` | Mede as interações (B×K 5,6% da variação; host×B), que um fator por vez não mede. Sem isso, a resposta "o líder muda com o tamanho" não existiria | essencial |
| Screening fracionário (Plackett-Burman) e 2^k | 9, reppar | não usado | Só faz sentido com muitos fatores. Aqui são 4 fatores e o fatorial completo cabe no orçamento (Aula 9: "começar com poucos fatores") | **não usado, justificado** |
| Replicação + aleatorização com semente | 9, 13 | benchmark (mt19937_64 + shuffle por repetição); regra de sementes no plano | Absorve a deriva do nó em todas as condições por igual e permite reproduzir a ordem | essencial |
| Projeto gerado por código e conferido contra o realizado | 9 (anotação: "DoE workflow é a parte mais importante"), 13 | `entrega-e3/R/projeto.R` no build (**novo, 02/12**) | Critério DOE (4 pontos): "código que produz o projeto". **Antes de hoje só existia para a campanha de 28/10**; a campanha da entrega não tinha a tabela | **corrigido hoje** |
| DoE.base `fac.design` | 13 (ERAD) | substituído por `expand.grid` | Gera a mesma tabela; o DoE.base não está no pack Guix e não se instala nada no PCAD | equivalente, declarado |
| Pseudo-replicação evitada: o job é a unidade | 9 | IC t com J − 1 gl sobre médias de job (`sumarios.R`) | Tratar as 30 repetições como réplicas independentes inflaria os graus de liberdade e encolheria os IC | essencial |
| Experimental × observacional | 9 | relatório 4 (host é fator observado) | Impede afirmar causa para diferenças entre hosts: são sistemas completos | essencial |
| Número de réplicas por abordagem sequencial (piloto → J) | 22 | piloto P20; `J_rule` no plano | J por host para ±5% de precisão no pior caso. Sem isso, J seria chute | essencial |

### Controle e registro da plataforma (Aulas 11, 12 e 13)

| Técnica | Aula | Onde roda | O que acrescenta | Veredito |
|---|---|---|---|---|
| Nó exclusivo, 1 GPU, processo preso à CPU 0 | 13; feedback E1 | `scripts/executar_piloto_v3.py` (binding) | Reduz a variabilidade; a CPU fixa mede o efeito NUMA em vez de deixá-lo aleatório | essencial |
| Registro automático por job (lstopo, lspci, lsmod, lsmem, ldd, env, nvidia-smi, pcie_query, estado antes e depois) | 13 | `host-inventario/` e `campaigns/*/` de cada pacote | Prova o enlace negociado (Gen e lanes) de cada job; sem isso, a tabela de hosts seria declaração, não medida | essencial |
| Afinidade NUMA medida à parte | 13 (pinning no nó da GPU) | campanha NUMA de 01/11; `analysis/numa_diferencas.py` | Quantifica, como diferença de tempo, o custo de a CPU não estar no soquete da GPU (Cidia, Hype5, Grace2); vira limitação declarada na seção 3 | útil, com resultado |
| Checagem antes de medir (preflight) | 13 | `scripts/preflight_host.py` | O job não mede se a GPU, o enlace ou o compilador não conferem | essencial |
| Resolução e sobrecarga do monitor | 11, 12 | `benchmark/clock_resolution.cpp`; `workflow/relogio-host.sbatch` (**novo, 02/12**) | Prova que o relógio não pesa na medida: dezenas de ns por par de leituras contra microssegundos do menor tempo medido (números finais nas macros `nRelogio*`). **Faltava no relatório; a sonda não rodou na campanha 3** | **corrigido hoje** |
| Trace desligado na campanha formal | 11, 12 | modo `trace` separado no benchmark | Sem instrumentação dentro da janela cronometrada | essencial |
| Duas fases (coleta automática, análise a posteriori) | 13 | pacotes `.tar.gz` + `.sha256` → `construir.sbatch` | A análise refaz tudo sem nova coleta; os dados ficam auditáveis | essencial |

### Estatística (Aulas 20, 21 e 22)

| Técnica | Aula | Onde roda | O que acrescenta | Veredito |
|---|---|---|---|---|
| Histograma antes da média; média × mediana pelos 3 critérios | 20; anotação 16/11 | F2, F2z (`histogramas.R`) | Justifica a média (o total das cópias tem significado) com a mediana ao lado nas condições de dois picos | essencial |
| Sensibilidade à largura de classe (20 e 80) | 19 | F2c, F2zc | Mostra que os picos não são artefato da classe | útil |
| COV e SIQR junto de cada centro | 20 | `dispersao.R` | Variabilidade declarada; mostra onde a média é insuficiente | essencial (STAT) |
| IC t com J − 1 gl; IC de 95% sempre desenhado | 20, 21, 22 | `sumarios.R`, todas as figuras de média | Responde se a diferença é real. Sem IC, o ranking seria opinião | essencial |
| Blocking pela diferença B − A no mesmo job | 21; anotação 18/11 | `contrastes.R` (G1 a G3), `ficha.R` | Var(B − A) é muito menor; é a forma de concluir com rigor pinned × pageable, D2H × H2D, K × 1. Nunca razão | essencial |
| Welch + Holm para hosts (sem pareamento) | 21 | `sumarios.R` (55 pares por condição) | Controla os falsos positivos ao formar o 1º grupo | essencial |
| IC da diferença que contém zero = "diferença não detectada" | 21; anotação 18/11 | texto, F10, ranking | Evita afirmar empate ou superioridade sem base | essencial |
| Verificação de réplicas: sequência, lag, histograma, QQ e regras R1/R2 no job | 22; anotação 18/11 | `scripts/verificar_medidas.py`; `analysis/graficos_verificacao_job.R` | Separa jobs com deriva ou dependência (taxa de rejeição declarada) sem descartar nada | essencial (BOAS) |
| Aquecimento separado e sensibilidade sem a 1ª repetição | 22 | `aquecimento.R`; `warmup-rounds.csv` | Mostra que o aquecimento não muda o líder | útil |
| Várias modas → parâmetro escondido (picos) | 22 | `picos.R`; teste do limiar registrado antes | Responde à pergunta do professor na E2 (dois picos); a causa ficou não confirmada e declarada | útil, pedido do professor |
| Outlier sem definição matemática: regra declarada, nada excluído | 22 | Q3 + 3·IQR só como marcação | Evita "limpar" dados para favorecer resultado | essencial |
| Influência de um job (retirar um de cada vez) e lag entre jobs | 22; 24 (pontos influentes) | `robustez.R` | Mostra que o ranking não depende de um job | útil |
| Configuração média (Aula 20) | 20; anotação 16/11 | `configuracao_media.R` | Teste com critério fixado antes: o "host médio" não representa host real. Justifica ler o ranking por condição. Resultado negativo, mas responde à pergunta do autor | útil (curto) |
| Comparação das duas campanhas | BOAS | `complementares.R` | Mostra a reprodutibilidade entre 28/10 e a campanha final | essencial (BOAS) |

### Modelo (Aulas 23, 24 e 25; anotações de 23/11, 25/11 e 30/11)

| Técnica | Aula | Onde roda | O que acrescenta | Veredito |
|---|---|---|---|---|
| Forma do modelo pelo conhecimento do sistema: t = c0 + α·K + B/β | 23 ("tempo de transmissão ≈ α + β·bytes"), 25 ("latência + tamanho/banda") | `modelo.R`, `modelo_final.R` | É o modelo que a aula usa como exemplo. Coeficientes com sentido físico: custo fixo, custo por chamada, banda | essencial (MODEL) |
| Diagnóstico com 4 gráficos de resíduo; 11 painéis por host na ordem | 24; anotação 25/11 | M1 a M4 | Revelou que faltava um fator (o tamanho do pedaço). Sem isso, o modelo de 8% de erro passaria como bom | essencial |
| Mínimos quadrados ponderados (peso 1/t²) | 24, 25 | `modelo_final.R`, `ficha.R` | O ruído é proporcional ao tempo (escala-locação, M4); sem o peso, os tamanhos grandes dominariam o ajuste | essencial |
| log t na ANOVA e alocação de variação | 25 | `modelo_final.R` (M7, tabela ANOVA) | Diz o que pesa: B 76,0%, K 10,8%, B×K 5,6%, host 3,8% | essencial |
| Poda pelos asteriscos e pela fração da variação; hierarquia | 25; anotação 30/11 | `modelo_final.R` | Os 31 termos têm *** (n enorme); por isso a poda é pela fração. É a adaptação correta do que a aula ensinou | essencial |
| Parcimônia: AIC, teste F aninhado, um termo só fica se melhora a previsão | 6 (Occam), 25 | `modelo_final.R` | 6 classes vencem por AIC em 43 de 44 configurações; o 2º regime de banda foi rejeitado (1,6% → 1,5%) | essencial |
| Validação fora do ajuste (jobs ímpares → pares) | 1 (Jain: prever e validar), 6 (Popper), 24 (predição) | `modelo_final.R` | Previsão arriscada: o modelo é testado em dados que não viu | essencial |
| IC dos coeficientes e intervalo de predição | 23, 24 | `confint`, `predict(interval=)` (M5, M6) | Distingue a média esperada da próxima cópia | essencial |
| `purrr::map` para 44 ajustes | 25 (anotação 30/11: "avaliar o uso") | `modelo_final.R` | Um ajuste por host × memória × direção sem copiar código | útil, pedido em aula |
| Não extrapolar; regime muda | 24 | texto 5.7 (o modelo vale na faixa medida) | Evita prever fora de 1 KiB a 256 MiB | essencial |
| LOESS | 25 ("não há modelo") | **não usado em nenhuma figura** (conferido: nenhum `geom_smooth`/`loess` em `entrega-e3/`) | — | correto não usar |
| Regressão polinomial | 25 | não usada | A aula manda preferir o modelo físico ao polinômio | correto não usar |

### Visualização (Aula 19, Jain cap. 10; checklist; anotações de 14/10, 16/11 e 18/11)

| Técnica | Onde | O que acrescenta | Veredito |
|---|---|---|---|
| Origem em (0,0); grandeza medida no eixo; tamanho como categoria | todas as figuras (`docs/regras/auditoria-eixos.md`) | Atende à cobrança da sabatina da E2 | essencial |
| Barras para hosts (categoria), ordem do pior ao melhor enlace, rótulo direto | F10, F8 | Resposta direta a "qual placa copia mais rápido" | essencial |
| geom_jitter com cada job + média e IC | F8, competição; anotação 18/11 | Mostra os experimentos, não só o resumo | essencial |
| Tempo e vazão em figuras separadas, nunca no mesmo gráfico | F10 (tempo), F5 (vazão) | Evita o "double-whammy" da aula (as duas métricas carregam a mesma informação) | correto |
| Histograma em probabilidade (0 a 1) | checklist 19 | F2, F2s, F2c, F2z, F2zc e o histograma do caderno passam a mostrar a fração das medidas (**corrigido hoje**). P1/P2 (picos) seguem em contagem, porque comparam o tamanho de dois grupos sobrepostos; os gráficos por job do workload também | corrigido |

## 2. Ferramentas: o que roda de verdade

| Ferramenta | Usada na E3? | Prova (onde roda) | Propósito | Veredito |
|---|---|---|---|---|
| CUDA / HIP (nvcc, hipcc do sistema) | sim | `benchmark/v3/`; `compile.stdout` em cada pacote | o próprio instrumento | essencial |
| Slurm | sim | todos os jobs de medição e análise (`*.sbatch`) | nó exclusivo, nada no nó de acesso | essencial |
| Guix (pack 832008) | sim, para todo o R | `construir.sbatch`: R via `unshare` com o `/gnu/store` do pack | versões fixas de R, tidyverse e rmarkdown (critério REPRO). O benchmark compila com o nvcc do sistema por causa do bug de ABI com o driver, que está documentado | essencial |
| R + tidyverse (dplyr, tidyr, readr, ggplot2, purrr) | sim | `entrega-e3/R/*.R`, todos chamados por `construir.sbatch` | toda a análise, tidy (critério DSBOX) | essencial |
| RMarkdown | sim, 1 caderno | `entrega-e3/caderno/caderno-e3.Rmd`, renderizado no build | critério LIT: código, resultado e interpretação do autor juntos | essencial |
| Python (só biblioteca padrão) | sim | verificação dos jobs, NUMA, auditoria de números, empacotamento | roda no nó sem instalar nada; versão registrada no log do build (**novo, 02/12**) | útil |
| Git + GitHub | sim | branch `etapa3` | versionamento e entrega | essencial |
| LaTeX (ACM acmsmall) | sim | `report/` (Overleaf) | critério FORM | essencial |
| python-pptx | sim, fora do PCAD | `entrega-e3/slides/gerar_slides_e3.py` | slides com números das macros, nada digitado | útil |
| Snakemake | **não** (só na E1) | `Snakefile` da raiz diz que é histórico | o pipeline da E3 é `construir.sbatch`. `reproducibility/README.md` dizia que o Snakefile orquestra o pipeline: **corrigido hoje** para "histórico da Etapa 1" | histórico |
| Nix (`flake.nix`) | **não** (só na VM Sisyphus, E1) | `reproducibility/README.md` | substituído pelo Guix no PCAD (Aula 13). Seção marcada como histórica **hoje** | histórico |
| Jupyter | **não** | nenhum `.ipynb` no Git | não há motivo: o caderno é RMarkdown, como a disciplina usa | não usado, correto |
| Docker / Singularity | **não** | — | Guix cobre o ambiente sem root (Aula 13: "Are you root?") | não usado, correto |
| Cadernos RMarkdown da E2 (`analysis/*.Rmd`) | não na E3 | `analysis/` | histórico da E2 (incluem razões e bootstrap, que a E3 não usa) | histórico |
| matplotlib | não na E3 | `analysis/*.py` da E2 | todas as figuras da E3 são ggplot2 | histórico |
| Zenodo | ainda não publicado | `.zenodo.json`, `CITATION.cff` | DOI para o pacote completo (Aula 7: perenidade). Publicar perto de 12/12 | pendente |
| File Center da RNP | ainda não | anotação da Aula 13 | E3 também no repositório da UFRGS/RNP | pendente |

## 3. O que foi corrigido nesta auditoria (02/12)

1. **DOE da campanha final.** `entrega-e3/R/projeto.R` gera, a cada build, a tabela das 160 condições e dos jobs
   planejados a partir do plano registrado. Depois confere contra o realizado: a semente de cada job pela regra do
   plano (inclusive nas reposições) e, em cada repetição, a ordem como permutação das 160 condições. Antes, isso
   existia só para a campanha de 28/10, e o relatório (seção 4) citava 28/10. O build também confere o sha256 do plano
   contra o registrado em `CAMPANHA.json`.
2. **Resolução e sobrecarga do relógio (Aula 11).** O relatório não as declarava, e a sonda não rodou na campanha 3.
   Os jobs Slurm 842776 a 842786 medem o par vazio de leituras de `steady_clock` em cada host. Ficam registrados em
   `dados/diagnosticos/relogio-20261202/`, `entrega-e3/R/relogio.R` gera as macros e a seção 3 ganha uma frase.
3. **Coerência do modelo.** A ficha dos hosts (complementar) e a abertura da seção 5 usavam o modelo de 3 parâmetros
   sem dizer que é o primeiro passo. Agora dizem, e remetem ao modelo escolhido (α pelo tamanho do pedaço).
4. **Ferramentas declaradas que não rodam na E3.** Snakemake e Nix foram marcados como históricos em
   `reproducibility/README.md`. O reprodutor da E2 foi marcado como histórico em `README.md`.
5. **Caderno.** A seção 2 mostra o projeto conferido. A numeração duplicada "7b" passou a "7a" (modelo revisto) e
   "7b" (modelo do experimento).
6. **Build.** O log registra a versão do python3 (scripts só com a biblioteca padrão).
7. **Histogramas em probabilidade** (checklist da Aula 19): eixo vertical em fração das medidas do painel (0 a 1), com o
   peso 1/n de todas as medidas do host, inclusive as que ficam fora da janela.

## 4. O que fica para decidir ou fazer (não bloqueia)

- **Percentuais no texto.** O texto usa alguns percentuais relativos ("x% mais lentas", na NUMA). Pela regra de
  diferença, prefira o valor em µs/ms com IC, com o percentual entre parênteses, só onde couber.
- **Zenodo e File Center da RNP.** Publicar o pacote completo perto de 12/12, depois do texto do autor.
