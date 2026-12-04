# Desenho experimental

## Objeto e operações

O objeto de estudo é a transferência entre RAM e GPURAM.

As operações medidas são:

```text
H2D: RAM -> memória da GPU
D2H: memória da GPU -> RAM
```

**H2D é o objeto do tema e a análise principal**, por ser a direção
explicitamente mencionada no tema aprovado (“Measure the cost of
transferring data from RAM to GPURAM”). D2H é coletada sob o mesmo
protocolo, a mesma grade de tamanhos e o mesmo $N_p$, mas como
**caracterização complementar** — direção não é tratada como dimensão
científica co-principal da pergunta de pesquisa.

## Campanha piloto

A campanha piloto inicial utilizou uma NVIDIA GeForce RTX 3060 (VM Sisyphus) e,
em seguida, uma NVIDIA GeForce RTX 4070 no nó `poti4` do PCAD (job 819536),
sempre com memória host pinned/page-locked.

Os parâmetros do piloto serviram para validar:

- o instrumento;
- a automação;
- a coleta de proveniência;
- o comportamento básico das medições;
- o cálculo do coeficiente de variação usado para justificar o `n` da campanha
  de validação (ver `docs/historico/metricas.md`).

Eles não constituíram o desenho definitivo da campanha de validação — esse desenho
está registrado nas seções abaixo e já foi executado (ver "Estado" ao final
deste documento).

## Tamanhos do piloto

```text
1024
4096
16384
65536
262144
1048576
4194304
16777216
67108864
268435456
```

A grade candidata segue progressão geométrica de fator 4, cobrindo de 1 KiB a
256 MiB. Ela investiga várias ordens de grandeza: tamanhos pequenos, nos quais
overheads podem dominar o tempo observado, e tamanhos maiores, nos quais o
throughput pode se aproximar de um regime sustentado.

Essa grade é uma escolha de projeto para amostrar a curva de desempenho; não
deve ser interpretada como prova de limiares universais. Estes são os níveis
efetivamente usados nas campanhas de validação executadas (ver "Estado" ao final).

## Modo de memória (M)

Adicionado em 2026-09-09 (rodada 12) como segundo fator primário do desenho,
ao lado de B e D. Níveis: `pageable` (alocação comum de host, `malloc`/`new`)
e `pinned`/page-locked (`cudaMallocHost`/`hipHostMalloc`) — a definição
formal está em `docs/historico/metricas.md`, seção "Fatores e características". Antes
da rodada 12, o protocolo usava apenas pinned, sempre; as 8 campanhas de
validação já executadas (ver "Estado da execução" abaixo) foram todas
coletadas nessa condição e continuam válidas como o nível `pinned` do desenho
atual.

## Granularidade (K)

Também adicionado em 2026-09-09 (rodada 12) como quarto fator primário:
quantas sub-chamadas de `cudaMemcpy`/`hipMemcpy` dividem a transferência dos
`B` bytes da condição, com uma única marcação de tempo cobrindo todas as
sub-chamadas (a métrica de throughput usa sempre `B`/tempo total, nunca
`K·B`/tempo — ver `docs/historico/metricas.md`).

Os níveis finais — **K ∈ {1, 4, 16, 64}** — foram fechados em 2026-09-09
(rodada 16) a partir de um piloto real de overhead/banda em `poti2` (RTX
4070, job 820374, N=10, 960 medições, K de 1 a 128, 3 tamanhos
representativos), ajustado por `scripts/estimar_overhead_k.py` (regressão
`T_ms = beta0 + alfa·K + G·bytes`, mesma forma dos modelos de Hockney (1994),
do LogP (Culler et al., 1993) e do modelo específico CPU-GPU de van Werkhoven
et al. (2014) — ver `docs/historico/referencias.md`), não por valor arbitrário. Ajuste
com R² ≥ 0,994 nas 4 combinações direção×memória medidas (R²=1,0000 nas duas
`pinned`). Overhead por chamada medido: ~3,4–3,8 µs (pinned) vs. ~14,4–16,4
µs (pageable) — pageable tem overhead ~4× maior e banda assintótica ~metade
da pinned neste node. Ponto de virada overhead↔banda medido: ~87–89 KiB
(pinned), ~193–223 KiB (pageable).

`K=[1,4,16,64]` usa o mesmo espaçamento geométrico ×4 da grade de tamanhos
(consistência de desenho); cobre a faixa onde a virada overhead↔banda
efetivamente ocorre para os tamanhos médios/grandes da grade, sem precisar de
K=256/512/1024 (custo de campanha proporcionalmente maior para pouco ganho
adicional — o maior tamanho da grade, 256 MiB, só cruzaria a virada perto de
K≈1789, inatingível de qualquer forma dentro do limite de divisibilidade
imposto pelo menor tamanho da grade, 1 KiB).

**Limitação conhecida, registrada explicitamente:** os valores de
overhead/banda acima são medidos especificamente no `poti2` (RTX 4070, PCIe
Gen4). O piloto não foi repetido nas outras 8 plataformas do inventário
(algumas com PCIe/driver bem mais antigos, ex. `draco1`/Tesla K20m) por
restrição de tempo em 2026-09-09; `k_levels` é global (não por máquina)
nesta decisão. Refinar por máquina é melhoria futura caso a campanha formal
mostre que a virada varia muito entre plataformas — não bloqueia fechar isso
agora. Histórico completo desta decisão (rodadas 12–16: implementação de M/K,
um bug real de parsing de linha de comando encontrado e corrigido, validação
em hardware real, a ferramenta de estimativa de overhead, e o fechamento dos
níveis de K) está registrado em detalhe fora deste repositório, no projeto
Claude associado (`rodadas-12-13-14-bmdk.md`) — resumido aqui e em
`workflow/config.yaml` para que a decisão fique rastreável sem depender
daquele documento externo.

## Fatores primários e secundários

Na terminologia da disciplina (fator primário = efeito a quantificar; fator
secundário = afeta o desempenho mas não é estudado em detalhe): os 4 fatores
acima — B, M, D, K — são os fatores primários deste desenho. A plataforma
(GPU, geração, driver, topologia PCIe) é o principal fator secundário — ver
`docs/historico/metricas.md`, seção "Fatores primários e secundários", para a definição
completa, e "Comparações entre plataformas" abaixo para como ela é tratada.
Uma investigação exploratória específica sobre um fator secundário
(geração/largura de link PCIe) está em `docs/historico/plano-analise-interacoes.md`,
fora do escopo da proposta atual.

## Repetições e aquecimento

**Notação (ver `docs/historico/metricas.md`, seção "Notação: níveis, condições e
repetições", para a definição completa):** $N_B, N_M, N_D, N_K$ são o número
de níveis de cada fator primário (10, 2, 2, 4 atualmente); $C = N_B N_M N_D
N_K = 160$ é o número de condições por plataforma no desenho atual; $n_c$ é
o número de repetições de uma condição. Os valores de $N_p$ abaixo são o
$n_c$ uniforme decidido **sob o desenho anterior** ($C=20$ — sem M nem K
como fatores), não do desenho atual — ver o alerta na seção referenciada e
em "Estado de M e K" mais abaixo nesta página.

A campanha de validação usa **5** aquecimentos por tamanho e direção e seed
**22301**, em todas as máquinas. O número de repetições **não é mais um valor
único fixo para todo o projeto**: é decidido por máquina/arquitetura, a partir
de um procedimento uniforme de duas etapas (piloto curto → projeção; campanha
de validação → verificação da precisão real atingida), detalhado em
`docs/historico/metricas.md`, seção "Número de repetições". Valores decididos até o
momento, todos sob o desenho anterior ($C=20$, pinned/K=1): **N=30** para as
5 máquinas NVIDIA "consumer" já medidas, **N=50** para a campanha de
validação AMD (`lunaris`) e para `hype5` (Tesla K80), **N=60** para `draco1`
(Tesla K20m).

Essa mudança (2026-09-07) corrige uma limitação da versão anterior deste
desenho: o N=30 usado nas 5 campanhas NVIDIA foi decidido a partir da projeção
de um único piloto (`poti4`) e presumido como suficiente para qualquer
máquina, com uma "margem de segurança" única. A verificação retroativa da
precisão real atingida (não apenas projetada) mostrou que essa margem **não**
se sustentava para os dados reais do `cidia` (7 de 20 condições abaixo da meta
de 5% de precisão) — ver `docs/historico/metricas.md` para a tabela completa e a
correção metodológica.

Valores usados em testes e pilotos são identificados explicitamente como tais
nos próprios diretórios de campanha (`campaigns/piloto-*`, `campaigns/teste-*`)
e não são combinados com os dados da campanha de validação em nenhuma análise.

## Ordem de execução

A seed é registrada em cada campanha (`manifest.json` e `command.txt`).

Na campanha piloto original (RTX 3060 / Sisyphus), a ordem dos níveis de
tamanho foi randomizada uma vez e todas as repetições de cada tamanho foram
executadas antes do próximo nível. Essa limitação foi considerada ao
interpretar aquele piloto e **corrigida** antes da campanha de validação.

Na campanha de validação, cada repetição percorre o cruzamento completo de
tamanho × modo de memória (M) × granularidade (K) × direção (D) em uma ordem
determinística randomizada a partir da seed (implementado em
`benchmark/gpu_transfer_benchmark.cu`, replicado identicamente em
`benchmark/gpu_transfer_benchmark_hip.cpp`; M e K entraram nesse sorteio a
partir da rodada 12 — antes disso só havia tamanho para randomizar, já que M
e K não existiam como fatores; D entrou a partir de 2026-09-10, ver a seguir).
Assim, observações de cada condição (B, M, D, K) ficam distribuídas ao longo
da campanha, em vez de agrupadas por condição. A posição de cada condição
dentro do sorteio da repetição é registrada por linha no CSV, coluna
`condition_order` (1..C) — ver `docs/historico/metodologia.md`, seção "Ordem
registrada e réplicas".

**Correção de 2026-09-10:** até a rodada 18, a direção NÃO fazia parte desse
sorteio — ela alternava de forma fixa entre repetições (repetição ímpar: H2D
primeiro; par: D2H primeiro). Uma auditoria de Henrique, à luz da aula de DoE
de 09/09/2026, identificou que isso é inconsistente com tratar D como fator
manipulado do desenho (a mesma categoria de B, M e K — um fator manipulado
deveria ter sua ordem de apresentação sorteada, não seguir um padrão fixo).
A partir desta rodada, cada direção é uma condição própria dentro do
cruzamento sorteado — o desenho tem C = N_B·N_M·N_D·N_K condições por
repetição (160 na grade atual), cada uma medindo uma única direção, em vez de
N_B·N_M·N_K "pares" com direção fixa por posição. Detalhe completo, incluindo
por que isso não exigiu nenhuma mudança na verificação de integridade nem na
janela cronometrada (só na forma como as condições são geradas e sorteadas),
em `docs/historico/metodologia.md`.

## Comparações entre plataformas

A unidade de comparação é a campanha completa.

Devem ser registradas, quando observáveis:

- GPU;
- fabricante;
- driver;
- runtime/toolkit;
- CPU;
- memória;
- NUMA;
- virtualização;
- geração PCIe observada;
- largura PCIe observada;
- contexto do escalonador.

Fabricante, GPU e largura PCIe não serão tratados como fatores causais
independentes quando outras características da plataforma também variarem.

Diferenças entre campanhas serão interpretadas como diferenças entre
configurações observadas, salvo quando houver desenho experimental que isole
explicitamente um fator.

## Estado da execução (atualizado 2026-09-07)

**Nota de escopo:** tudo listado nesta seção é trabalho de validação do
instrumento e da metodologia (piloto e campanhas de validação/dimensionamento
de $N$), preparatório para a campanha formal da Etapa 2 — não é a campanha
formal em si, e os dados abaixo não são apresentados como resultado final de
tese.

Executadas e analisadas: campanhas de validação (N=30) em 5 máquinas NVIDIA do PCAD
— `beagle` (GTX 1080 Ti, Gen2 x8), `poti2` (RTX 4070, Gen4 x16), `cidia`
(RTX 2080 Ti, Gen3 x16), `tupi3` (RTX 4090, Gen4 x16) e `grace1` (L40S,
Gen4 x16, CPU ARM Grace). Ver `analysis/resultados-comparativos.md` para a
comparação completa, incluindo a validação do throughput medido contra a banda
teórica de cada configuração PCIe e uma observação não totalmente explicada no
`cidia` (eficiência de pico abaixo do esperado, e a única máquina cuja
precisão real não atinge a meta de 5% em 7 das 20 condições — ver
`docs/historico/metricas.md`), registrada como limitação em aberto em vez de atribuída
a uma causa não verificada.

Inventário completo de GPUs por partição do PCAD (NVIDIA "consumer", NVIDIA
"Tesla" e AMD) em `docs/historico/inventario-maquinas.md`.

AMD/ROCm: implementado (mesmo protocolo, via
`benchmark/gpu_transfer_benchmark_hip.cpp`, detectado automaticamente pelo job
Slurm sem intervenção manual — ver `docs/historico/objeto-e-escopo.md`), **validado em
hardware real** via smoke test em `lunaris` (job 819607) e **campanha de validação
concluída** (job 819647, N=50, 1000 medições, todas `operation_status=OK`;
19/20 condições atingem a meta de precisão de 5% — ver `docs/historico/metricas.md` e
`analysis/resultados-comparativos.md`). Maior eficiência de PCIe de pico
observada entre as 8 máquinas medidas (~87%).

Nós de classe "Tesla" (NVIDIA datacenter — `blaise`, `hype5`, `draco1-7`, ver
`docs/historico/inventario-maquinas.md`): duas máquinas com **campanha de validação
concluída** (2026-09-07) — `hype5` (Tesla K80, job 819665, N=50, 1000
medições, todas `operation_status=OK`, 20/20 condições dentro da meta de
precisão de 5%) e `draco1` (Tesla K20m, job 819680, N=60, 1200 medições,
todas `operation_status=OK`, 20/20 condições dentro da meta) — ver
`docs/historico/metricas.md` e `analysis/resultados-comparativos.md`. A terceira,
`blaise` (Tesla P100), já tem piloto real concluído (N=10, job 819682, pior
caso CoV=11,85%, N=40 decidido — ver `docs/historico/metricas.md`); a campanha de
validação com N=40 ainda não foi executada — única extensão ainda pendente
no momento.

**Estado de M e K (atualizado 2026-09-09):** os fatores M e K descritos
acima estão implementados, com bug real de parsing encontrado e corrigido, e
validados em hardware real via smoke test (job 820369, `poti2`, todas as 32
condições B×M×K corretas) — mas **nenhuma campanha de validação formal sob o
desenho completo B×M×D×K foi executada ainda** em nenhuma das 9 máquinas do
inventário. O que existe até aqui, além do smoke test, é um piloto dedicado
de overhead/banda (job 820374, N=10, usado só para fechar os níveis de K —
ver seção "Granularidade (K)" acima), não uma campanha de validação com o
N de cada máquina. As 8 campanhas de validação listadas nesta seção
continuam sendo, todas, o nível `pinned`/K=1 do desenho atual — não cobrem
`pageable` nem K>1. Rodar a campanha formal B×M×D×K em pelo menos uma
máquina é a próxima extensão pendente deste desenho — **mas antes disso**,
$n_c$ (repetições por condição) precisa ser redimensionado com um piloto que
cubra `pageable` e K>1, não reaproveitado dos $N_p$ antigos (30/40/50/60,
decididos sob $C=20$) — ver `docs/historico/metricas.md`, seção "Notação: níveis,
condições e repetições". `workflow/config.yaml` marca isso explicitamente:
o campo `n_p_formal_bmdk` está `null` para as 9 máquinas, e a regra
`campanha_<máquina>` do Snakefile recusa rodar enquanto ele não for
preenchido — os valores antigos (30/40/50/60) ficam preservados só como
`n_p_historico_bmk_pinned_only`, não lidos por nenhuma regra.

**Estado da randomização de D (atualizado 2026-09-10):** a correção descrita
em "Ordem de execução" acima (D sorteada junto com B, M e K, em vez de
alternada por paridade da repetição) está implementada nas duas variantes do
benchmark e verificada localmente com um harness que substitui a API CUDA
por um mock em memória (sem hardware real disponível no ambiente onde o
código foi escrito) — confirmando, sobre uma grade pequena: contagem de
condições por repetição igual ao C esperado, cada combinação (B,M,K,D)
aparecendo exatamente uma vez por repetição, ordem idêntica em duas
execuções com a mesma seed, ordem diferente entre repetições sucessivas e
entre seeds diferentes, e BW_eff = B/tempo (nunca K·B/tempo) preservado.
**Ainda não foi compilada com `nvcc`/`hipcc` nem rodada num node real do
PCAD** — antes de qualquer coleta, repetir o mesmo smoke test já usado para
M/K (`reproducibility/pcad-poti4-smoke-test-2026-09-05.md`) numa máquina
NVIDIA e, quando houver GPU AMD disponível, também via `hipcc`.
