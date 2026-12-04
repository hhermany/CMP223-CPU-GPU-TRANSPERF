# Métricas e parâmetros

## Métricas de resposta

Para cada observação de transferência de `B` bytes em `T` segundos:

\[
BW = \frac{B}{T}
\]

O throughput é reportado em GB/s, usando `1 GB = 10^9 bytes`.

Para ambas as direções, o benchmark registra:

- `elapsed_ms`: tempo de parede da chamada bloqueante `cudaMemcpy`/`hipMemcpy`;
- `GBps`: throughput efetivo observado pela aplicação host;
- `operation_status`: status da operação CUDA/HIP;
- `integrity_status`: verificação de integridade disponível para a observação.

O esquema de colunas é idêntico entre as campanhas NVIDIA e AMD — ver
`benchmark/README.md`.

As métricas representam o comportamento efetivo observado da operação
host-device, sob o modo de memória host (M) e a granularidade (K) da condição
medida — ver "Fatores e características" abaixo. Elas não representam o
throughput puro ou isolado do enlace PCIe.

### Classificação formal das métricas

Para transferências válidas, o tempo é uma métrica de **responsividade** (LB,
*lower is better*) e o throughput uma métrica de **produtividade** (HB,
*higher is better*). A tabela abaixo separa as métricas principais (H2D) das
correspondentes medidas complementares (D2H) — mesma classificação usada na
proposta (`proposal/`, Tabela "Métricas de desempenho"):

| Métrica | Classe | Util. | Escopo | Obtenção |
|---|---|---|---|---|
| $T_{H2D}$ | Responsividade | LB | principal | tempo RAM→GPURAM; ms |
| $BW_{H2D}$ | Produtividade | HB | principal | Eq. throughput abaixo; GB/s |
| $\eta_{link,H2D}$ | Eficiência | HB | principal | Eq. eficiência abaixo; % |
| $T_{D2H}$ | Responsividade | LB | complementar | tempo GPURAM→RAM; ms |
| $BW_{D2H}$ | Produtividade | HB | complementar | Eq. throughput abaixo; GB/s |

A capacidade de referência do enlace PCIe não deve ser confundida com a taxa
obtida pela operação. Para $L$ lanes, taxa de sinalização $R$ e eficiência de
codificação $\eta_{enc}$ ($8/10$ em Gen2; $128/130$ em Gen3 e Gen4):

\[
BW_{PCIe,ref} = \frac{R \cdot L \cdot \eta_{enc}}{8}
\]

Indicador contextual de eficiência (não isola o barramento PCIe — memória
host, runtime, controladores e topologia continuam fazendo parte do caminho
observado; é o que aparece como "eficiência de pico de PCIe" em
`analysis/resultados-comparativos.md`):

\[
\eta_{link,d}(B) = 100 \cdot \frac{BW_d(B)}{BW_{PCIe,ref}}
\]

## Direção da transferência

As direções medidas são:

```text
H2D: RAM -> memória da GPU
D2H: memória da GPU -> RAM
```

H2D pode receber destaque na análise por ser a direção mencionada explicitamente
no tema aprovado. D2H permanece uma direção medida comparável sob o mesmo
protocolo.

## Fatores e características

### Fatores controlados no protocolo

O desenho experimental é fatorial em 4 fatores primários — B×M×D×K —,
descritos aqui na terminologia usada na disciplina (fator = parâmetro que
afeta a resposta; nível = cada valor testado desse fator):

- **B** — tamanho do buffer, em bytes. Níveis: grade geométrica de fator 4,
  de 1 KiB a 256 MiB (10 níveis) — ver `docs/historico/desenho-experimental.md`.
- **M** — modo de alocação da memória host. Níveis: `pageable` (alocação
  comum, `malloc`/`new`) e `pinned`/page-locked (`cudaMallocHost`/
  `hipHostMalloc`). Adicionado em 2026-09-09 (rodada 12); antes disso o
  protocolo usava apenas pinned.
- **D** — direção da transferência. Níveis: H2D e D2H. É um fator controlado
  do protocolo de coleta (as duas são medidas sob as mesmas condições), mas
  não é uma dimensão científica co-principal da pergunta de pesquisa: **H2D é
  o objeto do tema e a análise principal**; D2H é coletada sob o mesmo
  protocolo, a mesma grade de tamanhos e o mesmo $N_p$, como caracterização
  complementar (ver `docs/historico/objeto-e-escopo.md`).
- **K** — granularidade: em quantas sub-chamadas de `cudaMemcpy`/`hipMemcpy`
  o total de `B` bytes da condição é dividido (uma única marcação de tempo
  cobre as `K` sub-chamadas; a métrica de throughput usa sempre `B`/tempo
  total, nunca `K·B`/tempo). Níveis finais (fechados em 2026-09-09, rodada
  16, a partir de piloto real de overhead/banda — ver
  `docs/historico/desenho-experimental.md`): **1, 4, 16, 64**. Adicionado em 2026-09-09
  (rodada 12); antes disso o protocolo usava apenas K=1 (uma chamada só).

Outros fatores controlados do protocolo de coleta, não variados como
dimensão de estudo:

- ordem das direções na repetição;
- número de repetições;
- número de aquecimentos;
- seed e ordem de execução (randomização do cruzamento B×M×K a cada
  repetição — ver `docs/historico/desenho-experimental.md`, seção "Ordem de
  execução").

### Fatores primários e secundários

Na terminologia da disciplina: **fatores primários** são os efeitos que este
projeto quer quantificar — B, M, D e K, os 4 acima. **Fatores secundários**
afetam o desempenho mas não são estudados em detalhe nesta etapa — a
plataforma (GPU, geração/fabricante, driver, topologia PCIe — ver
"Características observadas da plataforma" abaixo) é o principal fator
secundário deste projeto: é registrada e comparada entre campanhas, mas não
tratada como fator causal isolado dentro de uma única campanha (ver também
`docs/historico/desenho-experimental.md`, seção "Comparações entre plataformas"). Uma
investigação exploratória específica sobre um fator secundário (geração ×
largura de link PCIe, usando `beagle`/`saude`) está registrada separadamente
em `docs/historico/plano-analise-interacoes.md`, fora do escopo da proposta atual.

### Características observadas da plataforma

Devem ser registradas quando observáveis:

- GPU e fabricante;
- PCI Bus ID;
- driver e runtime/toolkit;
- CPU e memória;
- virtualização;
- geração PCIe observada;
- largura PCIe observada;
- topologia/NUMA visível;
- contexto Slurm, quando aplicável.

Essas características descrevem a configuração da campanha. Elas não serão
tratadas automaticamente como fatores causais independentes quando variarem
simultaneamente.

## Condições fixadas

- chamada(s) bloqueante(s) `cudaMemcpy` ou `hipMemcpy` (uma por sub-chamada de K);
- nenhuma execução de kernel na janela medida;
- timer `std::chrono::steady_clock`;
- inicialização, aquecimento e verificação fora da janela cronometrada.

(Memória host pinned era uma condição fixada até a rodada 12; a partir dela,
o modo de memória passou a ser o fator M, com dois níveis — ver "Fatores e
características" acima.)

## Integridade

A operação CUDA/HIP deve retornar sucesso.

As transferências D2H reproduzem no host um padrão conhecido e são verificadas
byte a byte após o término da cópia, e o resultado dessa verificação
(`PASS`/`FAIL`) é gravado na própria linha do CSV daquela observação D2H.

As linhas H2D usam `NOT_DIRECTLY_CHECKED` nesse mesmo campo, mas isso **não
significa que a integridade do H2D não é verificada** — significa apenas que
o resultado não é gravado na linha daquela observação específica. Na
prática, o benchmark executa uma cópia de verificação adicional
(device→host) logo após cada observação H2D, **fora da janela cronometrada**,
e compara byte a byte (`memcmp`) o conteúdo copiado contra o buffer original
(ver o bloco `h2d_integrity_ok` após `measure_copy_chunked(...)` em
`benchmark/gpu_transfer_benchmark.cu` e `benchmark/gpu_transfer_benchmark_hip.cpp`); se essa verificação falhar, o
próprio benchmark aborta a execução (`stderr: verification=FAIL ...
stage=H2D_post_check`) em vez de silenciosamente gravar um dado incorreto.
Ou seja: H2D e D2H são igualmente verificados byte a byte — a diferença é
apenas *onde* o resultado dessa verificação fica registrado (linha do CSV
para D2H; abort do processo, visível no log do job, para H2D).

---

## Nota metodológica: assimetria H2D/D2H (histórica — resolvida em 2026-09-10)

**Esta seção descreve uma limitação que existiu até a rodada 18 e foi
resolvida pela correção de randomização de D (ver `docs/historico/desenho-experimental.md`,
"Ordem de execução"); mantida aqui como registro histórico, não como estado
atual.**

Até a rodada 18, cada condição (bytes, memory_mode, k) media as duas
direções dentro da mesma alocação de buffers, numa ordem que alternava por
paridade da repetição. Isso criava uma assimetria real no número de
confirmações de integridade que cada medição H2D recebia: em repetições
ímpares (H2D primeiro), a medição H2D era confirmada duas vezes — pela
leitura de verificação pós-H2D (`verify_h2d_post()`, fora da janela
cronometrada) **e** pela medição D2H que vinha logo em seguida, cujo
`memcmp` também validava o mesmo dado. Em repetições pares (D2H primeiro), a
medição H2D só recebia a confirmação de `verify_h2d_post()` — a medição D2H
daquela iteração já tinha acontecido antes, validando o conteúdo do
*prefill*, não o resultado da medição H2D que viria depois. Ambos os casos
verificavam H2D corretamente (nenhum dado incorreto passava sem ser
detectado), mas com números diferentes de confirmações independentes
conforme a paridade da repetição — daí "assimetria".

A partir de 2026-09-10, cada direção é uma condição própria, com sua própria
alocação de buffers (ver nota de randomização em
`benchmark/gpu_transfer_benchmark.cu`): toda condição H2D é sempre
*prefill* → medição → `verify_h2d_post()`, e toda condição D2H é sempre
*prefill* → medição → `memcmp` contra o buffer original. Isso elimina a
assimetria por construção — H2D e D2H passam a ter exatamente **uma**
confirmação de integridade cada, sempre, independentemente de repetição ou
posição no sorteio — em vez de ser um efeito colateral buscado
deliberadamente; a correção foi motivada pela randomização de D (auditoria
de Henrique), e a simplificação da verificação foi uma consequência, não o
objetivo original.

## Número de repetições

### Notação: níveis, condições e repetições

Para evitar ambiguidade entre "número de níveis de um fator" e "número de
repetições de uma condição" — risco real neste documento, que já usa $N$
para coisas diferentes —, a partir daqui:

- $N_B, N_M, N_D, N_K$: número de **níveis** de cada fator primário (B, M, D,
  K — ver "Fatores e características" acima). Com os níveis atuais: $N_B=10$
  (tamanhos), $N_M=2$ (pageable/pinned), $N_D=2$ (H2D/D2H), $N_K=4$
  (1, 4, 16, 64).
- $C = N_B \cdot N_M \cdot N_D \cdot N_K$: número de **condições** distintas
  por plataforma no desenho atual. Com os níveis acima,
  $C = 10 \times 2 \times 2 \times 4 = 160$.
- $n_c$: número de **repetições** de uma condição $c$ específica. Este
  projeto usa, por escolha de desenho, um único $n_c$ uniforme para todas as
  condições de uma plataforma (não varia por condição) — é esse valor
  uniforme que o restante deste documento chama de $N_p$ (repetições da
  plataforma $p$), no piloto e na campanha de validação.

**Os valores históricos de $N_p$ abaixo (30/40/50/60) foram projetados sob o
desenho anterior, com $C=20$** ($N_B=10 \times N_D=2$; M e K ainda não
existiam como fatores — pinned e K=1 eram condições fixas, não níveis).
**Não devem ser reaproveitados automaticamente como $n_c$ da campanha formal
sob o desenho atual ($C=160$)** — os próprios docs deste projeto já
registram que nenhuma campanha de validação rodou ainda sob o desenho
completo B×M×D×K (ver `docs/historico/desenho-experimental.md`, seção "Estado de M e
K"). Em particular, é plausível — não confirmado — que o pior caso de
variabilidade do desenho atual esteja numa condição `pageable`: o piloto de
overhead da rodada 15/16 (`docs/historico/desenho-experimental.md`, seção
"Granularidade (K)") já mostra `pageable` com overhead por chamada ~4× maior
que `pinned` no mesmo hardware, o que não garante mas torna plausível uma
CoV também maior. `scripts/dimensionar_n.py` já está pronto para o desenho
completo — agrupa por `(bytes, direction, host_memory, k)` e usa o pior caso
entre todas as combinações presentes no CSV de entrada, sem alteração de
código necessária —, mas só decide corretamente o $n_c$ da campanha formal
se o piloto usado como entrada efetivamente cobrir `pageable` e K>1, não só
o subconjunto pinned/K=1 já pilotado até aqui. Repetir o piloto de
dimensionamento (n=10, cobrindo agora M e K) antes da campanha formal é
pendência registrada em `docs/historico/desenho-experimental.md`.

**Nota de escopo:** as execuções descritas no restante desta seção
("campanhas de validação") são pilotos de validação do instrumento e da
metodologia, executados para dimensionar corretamente o $N_p$ de cada
plataforma **sob o desenho anterior de $C=20$** e verificar a precisão real
atingida — não são a campanha formal da Etapa 2 do projeto, e não são ainda
o dimensionamento do desenho atual de $C=160$ (ver acima). Os números abaixo
são reais e já coletados; o que muda é apenas a classificação:
preparação/validação de instrumento sob o desenho anterior, não resultado
final de tese nem dimensionamento já validado para o desenho atual.

O número de repetições ($N_p$) decidido para cada plataforma, a partir desse
procedimento, é **N=30** por tamanho e direção
para as 5 máquinas NVIDIA "consumer/workstation" já medidas, **N=50** para a
campanha de validação AMD (`lunaris`) e para `hype5` (Tesla K80), e **N=60** para
`draco1` (Tesla K20m) — valores obtidos por um procedimento uniforme, aplicado
a qualquer máquina, e descrito abaixo. Esse procedimento tem duas etapas
distintas que não devem ser confundidas: (1) uma **projeção** feita a partir
de um piloto curto, usada apenas para decidir o N da campanha de validação antes de
rodá-la; e (2) a **verificação da precisão real**, calculada depois, a partir
dos dados de fato coletados na campanha de validação — que é a alegação
efetivamente reportada nos resultados. A distinção importa porque, como
descrito abaixo, a etapa 1 sozinha se mostrou insuficiente para garantir a
meta de precisão em pelo menos uma das máquinas já medidas.

**Registro histórico revisto em26/10/2026:** a justificativa qualitativa anterior associava N30 a robustez e a supostas10–30 passagens típicas do SHOC. Essa quantidade não foi sustentada pela fonte e não é fundamento vigente. Apresentar dispersão não determina N; o desenho atual separa N/J, usa precisão e custo, conforme `FUNDAMENTACAO-AMOSTRAGEM.md` e o plano revisado. As contas abaixo preservam os pilotos antigos pinned/K1, sem aprovar a grade atual.

### Etapa 1 — projeção do N a partir de um piloto curto (Hoefler & Belli)

A partir de um piloto curto (n=10, arquitetura da máquina-alvo), calcula-se o
número de repetições necessário para uma precisão relativa `e` com 95% de
confiança, pela fórmula de Hoefler & Belli (2015):

\[
n = \left(\frac{t_{0{,}975;\,df} \cdot s}{e \cdot \bar{x}}\right)^2
\]

com `s` o desvio-padrão amostral e `t₀,₉₇₅;df` o valor crítico de Student para
os graus de liberdade do piloto (`df=9` para um piloto de n=10).

**NVIDIA — piloto em `poti4`** (job Slurm 819536, RTX 4070, 10 repetições ×
10 tamanhos × 2 direções,
`campaigns/pcad-poti4-job819536_20260906T200927Z/transfer.csv`):

| bytes | direção | CoV% observado | n necessário (e=10%) | n necessário (e=5%) |
|---:|---|---:|---:|---:|
| 1024 | D2H | 4,22 | 0,91 | 3,64 |
| 1024 | H2D | 3,93 | 0,79 | 3,16 |
| 65536 | D2H | 3,71 | 0,70 | 2,81 |
| 4096–16777216 (demais) | ambas | 0,04–3,16 | ≤0,51 | ≤2,04 |
| 268435456 | ambas | 0,01–0,40 | ~0,00 | ~0,00 |

Pior caso do piloto NVIDIA: 1024 bytes/D2H, CoV≈4,22%, exigindo ~3,6
repetições para 5% de precisão. Isso motivou a escolha original de N=30 (uma
margem de ~8,2× sobre esse mínimo projetado).

**AMD — piloto em `lunaris`** (job Slurm 819607, Radeon RX 7900 XT, 10
repetições × 10 tamanhos × 2 direções,
`campaigns/pcad-lunaris-job819607_20260907T054133Z/transfer.csv`): o pior caso
foi bytes=65536/H2D, com **CoV=14,26%**, projetando **n=41,60** para 5% de
precisão — mais de 10× o pior caso NVIDIA, e sozinho já suficiente para
invalidar a suposição de que a margem de ~8,2× calculada só para o `poti4`
valeria para qualquer arquitetura.

**Tesla — piloto em `hype5`** (job Slurm 819658, Tesla K80, 10 repetições × 10
tamanhos × 2 direções,
`campaigns/pcad-hype5-job819658_20260907T164813Z/transfer.csv`): o pior caso
foi bytes=65536/D2H, com **CoV=14,25%**, projetando **n=41,57** para 5% de
precisão — praticamente idêntico em magnitude ao pior caso do `lunaris`
(41,60), motivando a mesma escolha de N=50.

**Tesla — piloto em `draco1`** (job Slurm 819679, Tesla K20m — a geração mais
antiga do laboratório, 10 repetições × 10 tamanhos × 2 direções,
`campaigns/pcad-draco1-job819679_20260907T174737Z/transfer.csv`): o pior caso
foi bytes=4096/H2D, com **CoV=15,58%**, projetando **n=49,65** para 5% de
precisão — o maior pior-caso projetado entre as 8 máquinas já pilotadas,
motivando N=60 (em vez de 50) para essa máquina.

**Tesla — piloto em `blaise`** (job Slurm 819682, Tesla P100-SXM2-16GB, 10
repetições × 10 tamanhos × 2 direções,
`campaigns/pcad-blaise-job819682_20260908T080359Z/transfer.csv`, via
`scripts/dimensionar_n.py`): o pior caso foi bytes=65536/H2D, com
**CoV=11,85%**, projetando **n=28,73** para 5% de precisão — abaixo dos
piores casos de AMD/`hype5`/`draco1` (14-16%), mas ainda quase 3× acima do
pior caso NVIDIA "consumer" (~4,2%). Aplicando a mesma margem de ~20% sobre
a projeção pontual já usada nas outras três máquinas de maior variabilidade,
o N sugerido seria 35; decidido **N=40** (margem adicional, sem base
metodológica além da já documentada para as demais Tesla/AMD, escolhida por
precaução). A campanha de validação do `blaise` com N=40 ainda não foi
executada — ver `docs/historico/inventario-maquinas.md`.

### Etapa 2 — verificação da precisão real atingida (dados reais, não projeção)

A projeção da Etapa 1 depende de um piloto pequeno (n=10): o próprio CoV
estimado nesse piloto tem incerteza de amostragem (erro-padrão relativo
≈1/√(2·9) ≈ 23,6% do CoV medido), então a projeção pontual pode subestimar o
N realmente necessário. Por isso, a alegação de precisão deste projeto **não**
se baseia apenas na projeção do piloto: depois de cada campanha de validação,
`analysis/analisar_campanhas.py` recalcula a meia-largura do intervalo de
confiança de 95% **a partir dos N dados reais coletados**, por `(bytes,
direção)`:

\[
\text{meia-largura}_{\%} = \frac{t_{0{,}975;\,N-1} \cdot s}{\sqrt{N} \cdot \bar{x}} \times 100
\]

com `t₀,₉₇₅;N-1` o valor crítico de Student real para os graus de liberdade da
campanha de validação (`df=29` para N=30, `df=49` para N=50) — não o `t` do piloto.
Essa é a prática recomendada por Georges, Buytaert & Eeckhout (2007) de
reportar intervalos de confiança computados sobre os dados efetivamente
coletados, em vez de presumir uma margem de segurança fixa calculada uma
única vez a partir de um piloto de outra máquina (ver `docs/historico/referencias.md`,
referência 10).

**Resultado da verificação nas 8 campanhas de validação já executadas** (5 NVIDIA,
N=30; 1 AMD, N=50; `hype5`, N=50; `draco1`, N=60 — meta de precisão:
meia-largura do IC95% ≤ 5%; ver `analysis/resumo_estatistico.csv` para a
tabela completa por condição):

| Máquina | Condições que atingem a meta | Pior caso |
|---|---:|---|
| beagle | 20/20 | bytes=1024, H2D, meia-largura=4,73% |
| poti2 | 20/20 | bytes=262144, D2H, meia-largura=4,53% |
| tupi3 | 20/20 | bytes=65536, H2D, meia-largura=3,16% |
| grace1 | 19/20 | bytes=65536, D2H, meia-largura=**5,46%** (limítrofe) |
| lunaris (AMD, N=50) | 19/20 | bytes=65536, D2H, meia-largura=**5,47%** (limítrofe) |
| **cidia** | **13/20** | bytes=16384, H2D, meia-largura=**18,09%** |
| draco1 (Tesla K20m, N=60) | 20/20 | bytes=65536, H2D, meia-largura=3,24% |
| hype5 (Tesla K80, N=50) | 20/20 | bytes=65536, H2D, meia-largura=3,50% |

**Achado importante:** a alegação anterior de "margem de ~8,2× sobre o
mínimo estatístico" — baseada só na projeção do piloto `poti4` — **não se
sustenta para os dados reais do `cidia`**: 7 das 20 condições medidas (todos
os tamanhos ≤65536 bytes, ambas as direções em alguns casos) não atingem a
meta de 5% de precisão, com o pior caso quase 4× acima da meta (18,09%). O
`grace1` também tem uma condição limítrofe (5,46%, marginalmente acima da
meta). As demais 3 máquinas NVIDIA atingem a meta em todas as 20 condições, e
o `lunaris` (AMD, N=50) fica no mesmo patamar do `grace1` — apenas 1 condição
levemente acima da meta (5,47%), validando que N=50 foi uma escolha bem
calibrada para essa máquina (ver "Decisão de N" abaixo). As duas máquinas
Tesla (`hype5`, N=50; `draco1`, N=60) atingem a meta em todas as 20 condições
cada, com folga confortável (piores casos 3,50% e 3,24%) — os N maiores que
30, decididos a partir da projeção do piloto real de cada máquina, se
mostraram bem calibrados nos dois casos.

Isso é consistente com a observação já registrada em
`analysis/resultados-comparativos.md` de que o `cidia` tem variabilidade
anormalmente alta em tamanhos pequenos (CoV de até 48% em 16384 bytes/H2D) —
a causa dessa variabilidade permanece uma limitação em aberto (ver hipóteses
naquele documento), mas o efeito sobre a precisão da campanha já executada
agora está quantificado e reportado explicitamente, em vez de mascarado por
uma alegação de margem que não se aplicava a essa máquina.

**Consequência prática:** este projeto não reporta mais uma margem de
segurança única para todas as máquinas. Cada tabela de resultados deve
reportar a meia-largura do IC95% real por `(máquina, bytes, direção)`, e
qualquer condição que não atinja a meta de 5% deve ser identificada
explicitamente como tal — nunca generalizada a partir do desempenho de outra
máquina.

### Decisão de N para a campanha de validação AMD (`lunaris`)

Usando a projeção da Etapa 1 (n=41,60 no pior caso) mais uma margem de ~20%
para cobrir a incerteza de estimar CoV com um piloto de apenas 10 amostras
(erro-padrão relativo do CoV ≈23,6%, o que pode deslocar a projeção
sensivelmente), a campanha de validação AMD usou **N=50**.

**Resultado real (job Slurm 819647, 2026-09-07, 1000 medições, todas
`operation_status=OK`)**: aplicando a Etapa 2 sobre os dados reais, **19 das
20 condições atingem a meta de 5%**; a única exceção é `bytes=65536, D2H`,
com meia-largura de **5,47%** — levemente acima da meta, no mesmo patamar do
caso limítrofe já observado no `grace1` (5,46%), e muito distante da falha
séria do `cidia` (18,09%). N=50 se mostrou uma escolha bem calibrada: não
perfeita (uma condição ainda fica marginalmente acima do alvo), mas
consistente com a proposta desta metodologia de reportar a exceção
honestamente em vez de escondê-la atrás de uma margem presumida — o mesmo
padrão já adotado para o `cidia` e o `grace1`.

### Decisão de N para as campanhas de validação Tesla (`hype5` e `draco1`)

**`hype5` (Tesla K80):** o pior caso do piloto (n=41,57, bytes=65536/D2H,
CoV=14,25%) é praticamente idêntico em magnitude ao pior caso do `lunaris`
(41,60) — aplicando a mesma margem de ~20%, a campanha de validação usou **N=50**.

**Resultado real (job Slurm 819665, 2026-09-07, 1000 medições, todas
`operation_status=OK`)**: aplicando a Etapa 2, **20 das 20 condições atingem a
meta de 5%**, pior caso 3,50% (bytes=65536, H2D) — folga maior que a do
`lunaris`/`grace1`, confirmando N=50 como uma escolha bem calibrada também
para essa máquina.

**`draco1` (Tesla K20m):** o pior caso do piloto (n=49,65, bytes=4096/H2D,
CoV=15,58%) é o maior entre as 8 máquinas já pilotadas. Aplicando a mesma
margem de ~20% (49,65 × 1,20 ≈ 59,58), a campanha de validação usou **N=60** — o
único N do projeto diferente de 30/50, decidido especificamente por essa
máquina ter mostrado mais variabilidade no piloto que qualquer outra já
medida.

**Resultado real (job Slurm 819680, 2026-09-07, 1200 medições, todas
`operation_status=OK`)**: aplicando a Etapa 2, **20 das 20 condições atingem a
meta de 5%**, pior caso 3,24% (bytes=65536, H2D) — a melhor folga entre todas
as máquinas com N>30, confirmando que N=60 (em vez de manter N=50 por
consistência numérica) foi a decisão correta para essa máquina.

**Cálculo do custo operacional** (desenho anterior, $C=20$ — ver "Notação"
acima; os totais abaixo não se aplicam ao desenho atual de $C=160$):
- NVIDIA: 30 repetições × 10 tamanhos × 2 direções = **600 medições** por campanha de validação.
- AMD e `hype5` (Tesla K80): 50 repetições × 10 tamanhos × 2 direções = **1000 medições** por campanha de validação.
- `draco1` (Tesla K20m): 60 repetições × 10 tamanhos × 2 direções = **1200 medições** por campanha de validação.
- Para referência, sob o desenho atual ($C=160$): mesmo $n_c=30$ já daria
  $30 \times 160 = 4800$ medições por campanha de validação — 8× o custo do
  desenho anterior, antes mesmo de qualquer ajuste de $n_c$ que o novo
  piloto (ainda não rodado) venha a indicar.
- Tempo observado nas campanhas de validação já executadas: da ordem de 1 a 2
  minutos por campanha NVIDIA (N=30) (ver `command.txt`/timestamps em cada
  `campaigns/pcad-<máquina>-job<id>_*/manifest.json`); as campanhas com N=50/60
  levam proporcionalmente mais tempo, mas continuam plenamente viáveis (a do
  `draco1`, a mais longa até agora, terminou em minutos, bem dentro do limite
  de tempo do job).

**Anexo — reprodução dos cálculos:** a projeção da Etapa 1 (NVIDIA, AMD e Tesla) foi
obtida lendo diretamente os CSVs dos respectivos pilotos, agrupando por
`(bytes, direction)`, calculando média e desvio-padrão amostral de `GBps`, e
aplicando a fórmula com o `t` correspondente ao df do piloto (`t=2.262`,
df=9). A verificação da Etapa 2 é feita por
`analysis/analisar_campanhas.py`, que lê os CSVs das campanhas de validação já
commitadas em `campaigns/` e escreve `analysis/resumo_estatistico.csv` com a
meia-largura do IC95% e o indicador de meta atingida por condição. Nenhum dos
dois cálculos depende de valor copiado de fora do próprio repositório.
