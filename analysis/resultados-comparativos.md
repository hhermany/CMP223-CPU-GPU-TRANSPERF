# Resultados comparativos: campanhas de validação nas máquinas do laboratório PCAD (5 NVIDIA + 1 AMD + 2 NVIDIA Tesla)

**Nota de escopo:** os dados abaixo vêm de campanhas de validação do
instrumento e da metodologia (dimensionamento de $N_p$ + verificação de
precisão real), preparatórias para a campanha formal da Etapa 2 — não são
apresentadas aqui como resultado final de tese.

## Metodologia
- N=30 repetições nas 5 máquinas NVIDIA "consumer/workstation", **N=50 na máquina AMD (`lunaris`)**, **N=50 em `hype5` (Tesla K80)**, **N=60 em `draco1` (Tesla K20m)**, warmup=5, seed=22301 — N decidido por um procedimento uniforme de duas etapas (projeção a partir de piloto curto + verificação da precisão real atingida a partir dos dados da própria campanha de validação), detalhado em `docs/historico/metricas.md`. **A precisão real atingida não é a mesma para todas as máquinas** — ver seção "Precisão real atingida (IC95%)" abaixo; em particular, o `cidia` não atinge a meta de 5% em 7 das 20 condições.
- Cada máquina corresponde a um job Slurm de validação isolado (`jobs/pcad_transfer_formal.slurm` — nome do arquivo mantido por ora; ver nota sobre nomenclatura de arquivos abaixo —, gerado por `pcad/executar_campanha_pcad.py`), com `--gres=gpu:1` e partição dedicada (uma partição por nome de máquina física no cluster PCAD), com detecção automática de acelerador (NVIDIA/CUDA ou AMD/ROCm).
- Métrica: throughput (GB/s) de `cudaMemcpy`/`hipMemcpy` H2D e D2H, memória host pinned (`cudaMallocHost`/`hipHostMalloc`), tempo isolado via `std::chrono::steady_clock` (nenhuma alocação/kernel incluído na medição). Mesmo esquema de colunas de CSV para as duas famílias de acelerador.
- Dados brutos, proveniência completa (git commit, driver, topologia PCIe, `nvidia-smi`/`rocm-smi`, `lscpu`, checksums SHA-256) em `campaigns/<id>/manifest.json` para cada uma das 6 campanhas.
- Script de análise: `analysis/analisar_campanhas.py` (biblioteca padrão do Python apenas). Saída: `analysis/resumo_estatistico.csv` (inclui, por `(máquina, bytes, direção)`, a meia-largura do IC95% real e se a meta de 5% foi atingida) e `analysis/maquinas.json`.

## Precisão real atingida (IC95%)

Diferente de uma alegação única de "margem de segurança" calculada a partir de
um piloto de uma única máquina (prática anterior, corrigida em 2026-09-07 —
ver `docs/historico/metricas.md`), a precisão de cada campanha de validação é reportada aqui a
partir dos dados **reais** de cada máquina (N=30 nas NVIDIA consumer, N=50 no
AMD e no `hype5`, N=60 no `draco1`), seguindo a prática recomendada por
Georges, Buytaert & Eeckhout (2007) — ver `docs/historico/referencias.md`, referência 10.

| Máquina | Condições dentro da meta (5%) | Pior caso (meia-largura IC95%) |
|---|---:|---|
| beagle | 20/20 | 4,73% (bytes=1024, H2D) |
| poti2 | 20/20 | 4,53% (bytes=262144, D2H) |
| tupi3 | 20/20 | 3,16% (bytes=65536, H2D) |
| grace1 | 19/20 | 5,46% (bytes=65536, D2H) — limítrofe |
| **lunaris** (AMD, N=50) | 19/20 | 5,47% (bytes=65536, D2H) — limítrofe |
| **cidia** | **13/20** | **18,09%** (bytes=16384, H2D) |
| **draco1** (Tesla K20m, N=60) | 20/20 | 3,24% (bytes=65536, H2D) |
| **hype5** (Tesla K80, N=50) | 20/20 | 3,50% (bytes=65536, H2D) |

O `cidia` é a única máquina cuja campanha de validação não atinge a meta de precisão
em uma parcela relevante das condições (todas nos tamanhos menores, ≤65536
bytes) — consistente com a alta variabilidade já observada nesta máquina (ver
seção seguinte). Isso não invalida os dados coletados, mas significa que
comparações envolvendo o `cidia` nos tamanhos pequenos devem ser lidas com essa
imprecisão em mente, e não como uma medição igualmente confiável às demais
máquinas. O `lunaris` (AMD, N=50) confirma que a escolha de N=50 — maior que o
N=30 das NVIDIA, decidida a partir da projeção do piloto real dessa máquina —
foi bem calibrada: apenas 1 de 20 condições fica levemente acima da meta
(5,47% vs. 5% alvo, `bytes=65536, D2H`), no mesmo patamar do caso limítrofe do
`grace1` (5,46%), e nada perto da falha do `cidia`. As duas máquinas Tesla
(`hype5`, N=50; `draco1`, N=60) atingem a meta em **todas** as 20 condições
cada, com folga confortável (piores casos 3,50% e 3,24%) — os N maiores que 30,
decididos a partir da projeção do piloto real de cada máquina (ver
`docs/historico/metricas.md`), se mostraram bem calibrados nos dois casos. Tabela
completa por condição em `analysis/resumo_estatistico.csv`.

## Achado principal: a configuração real do link PCIe explica a maior parte da variação de throughput de pico

| Máquina | GPU | PCIe máx. (spec do fabricante) [ref.] | Link PCIe real (medido via `nvidia-smi`/sysfs) | Bate com o spec? | Teórico aproximado (do link real) | H2D medido (256 MiB) | D2H medido (256 MiB) | Eficiência (H2D) |
|---|---|---|---|---|---:|---:|---:|---:|
| beagle | GTX 1080 Ti | Gen3 x16 [14] | **Gen2 x8** | **Não** — abaixo do spec | ~4,0 GB/s | 3,18 GB/s | 3,41 GB/s | ~80% |
| cidia | RTX 2080 Ti | Gen3 x16 [15] | Gen3 x16 | Sim | ~15,75 GB/s | 7,20 GB/s | 7,84 GB/s | ~46% |
| poti2 | RTX 4070 | Gen4 x16 [17] | Gen4 x16 | Sim | ~31,5 GB/s | 23,90 GB/s | 26,31 GB/s | ~76% |
| tupi3 | RTX 4090 | Gen4 x16 [16] | Gen4 x16 | Sim | ~31,5 GB/s | 23,88 GB/s | 26,25 GB/s | ~76% |
| grace1 | L40S (CPU ARM Grace) | Gen4 x16 [18] | Gen4 x16 | Sim | ~31,5 GB/s | 26,51 GB/s | 26,30 GB/s | ~84% |
| **lunaris** (AMD) | Radeon RX 7900 XT | Gen4 x16 [19] | Gen4 x16 (16,0 GT/s x16, sysfs) | Sim | ~31,5 GB/s | **27,45 GB/s** | 27,54 GB/s | **~87%** |
| **draco1** (Tesla) | Tesla K20m | Gen2 x16 [21] | Gen2 x16 (5,0 GT/s x16, sysfs) | Sim (limite é do VBIOS da placa, não do host — ver [21]) | ~8,0 GB/s | 6,23 GB/s | 6,68 GB/s | ~78% |
| **hype5** (Tesla) | Tesla K80 | Gen3 x16 [20] | Gen3 x16 (8,0 GT/s x16, sysfs) | Sim | ~15,75 GB/s | 9,04 GB/s | 10,16 GB/s | ~57% |

A coluna "PCIe máx. (spec do fabricante)" vem das especificações oficiais de cada modelo — ver
`docs/historico/referencias.md`, seção "Especificações oficiais de hardware (geração/lanes PCIe por modelo de
GPU)", referências [14]–[22] (`[N]` entre colchetes nesta tabela aponta para o número da referência
naquele documento). A coluna "Teórico aproximado" usa a banda teórica por geração/lane do PCI-SIG (ver
`docs/historico/referencias.md`, referências [3] e [23]) aplicada ao **link real medido**, não ao spec máximo —
por isso o valor do `beagle` (~4,0 GB/s, baseado no Gen2 x8 real) é metade do que a GTX 1080 Ti
suportaria no seu spec máximo (Gen3 x16 ⇒ ~15,75 GB/s).

O link PCIe real de cada GPU foi obtido automaticamente por campanha via `nvidia-smi --query-gpu=...,pcie.link.gen.current,pcie.link.width.current,...` (caminho NVIDIA) ou via leitura de sysfs endereçada pelo `pci_bus_id` real reportado pelo benchmark (caminho AMD/Tesla, `manifest["pcie_confirmed"]` — ver `docs/historico/controles-e-limitacoes.md`) — **não foi assumido a partir da especificação nominal da placa**. Isso revelou que o `beagle`, apesar de a GTX 1080 Ti suportar PCIe 3.0 x16 segundo a especificação oficial da NVIDIA [14], está fisicamente conectado a um link **Gen2 x8** nessa máquina do laboratório — a causa direta do throughput baixo observado, e exatamente o tipo de efeito de topologia física que motivou o pedido original do professor por medições em hardware real e diverso. É o único caso, entre as 8 máquinas já medidas, em que o link real fica abaixo do máximo suportado pela própria placa — em todas as outras sete, o link medido bate exatamente com o spec do fabricante (incluindo o `draco1`, cujo limite de Gen2 é da própria placa Tesla K20m, travado no VBIOS, não da topologia do laboratório — ver referência [21]).

O `lunaris` (AMD, Gen4 x16 real) teve a **maior eficiência de pico de todas as 8 máquinas** (~87%, contra ~84% do `grace1` e ~76% das RTX 4070/4090) — um resultado que só pôde ser afirmado com confiança porque a geração/largura do link foi lida via sysfs endereçada pelo `pci_bus_id` real do benchmark (`0000:43:00.0`), não pelo índice ambíguo do preflight (`0000:03:00.0` — ver a limitação de índice de GPU documentada em `docs/historico/controles-e-limitacoes.md`, que motivou essa correção).

Nas duas máquinas Tesla, a mesma captura autoritativa via sysfs (`docs/historico/controles-e-limitacoes.md`) funcionou apesar de o preflight não ter conseguido capturar geração/largura PCIe em nenhum dos dois casos (aqui não por ambiguidade de índice como no `lunaris`, mas porque o campo veio simplesmente indisponível — ver seção a seguir): `draco1` (Gen2 x16) teve eficiência de ~78%/~84% (H2D/D2H), razoável para uma GPU de 2012; já o `hype5` (Gen3 x16, mesma geração/largura nominal do `cidia`) teve a **menor eficiência de pico entre todas as máquinas com link "cheio"** (~57%/~64%, H2D/D2H) — abaixo até do `cidia` (~46%/~50%), que até agora era a mais baixa observada. Isso é uma observação, não uma conclusão: a Tesla K80 é fisicamente **duas GPUs GK210 na mesma placa**, conectadas ao host por um switch PCIe interno compartilhado — se esse switch divide a banda entre as duas GPUs mesmo quando só uma está em uso (Slurm aloca `--gres=gpu:1`, mas a topologia física da placa é compartilhada), isso explicaria uma eficiência efetiva menor sem que o link nominal (Gen3 x16 até o switch) mude. Essa hipótese não foi verificada experimentalmente nesta rodada — fica registrada como observação em aberto, no mesmo espírito da anomalia do `cidia` a seguir, não como conclusão definitiva.

## Observação não totalmente explicada: throughput anômalo no `cidia`

Apesar de o `cidia` ter um link PCIe nominalmente completo (Gen3 x16), sua eficiência de pico (~46-50%) ficou bem abaixo das demais máquinas com link "cheio" (76-84%). Além disso, nas 30 medições de H2D para o tamanho mais sensível a latência (1 KiB), os tempos variaram entre 3,3 ms e 15,8 ms (CoV = 41,9%) — ordens de magnitude maiores e muito mais instáveis do que nas outras 4 máquinas no mesmo tamanho (dezenas a poucas centenas de microssegundos, CoV entre 2% e 13%).

Hipóteses não confirmadas (não investigadas a fundo nesta rodada):
- Gerenciamento de energia do link PCIe (ASPM), causando re-treinamento do link entre transferências isoladas e não saturadas.
- Contenção de recursos com a segunda GPU RTX 2080 Ti presente no mesmo node (não utilizada nesta campanha, mas fisicamente compartilhando o mesmo root complex/chipset).
- Particularidade de topologia ou chipset específica dessa máquina do laboratório.
- **(adicionada em 2026-09-07)** O preflight pode ter capturado a geração/largura PCIe da GPU errada:
  `cidia` tem 2 GPUs físicas no mesmo node (ver `docs/historico/inventario-maquinas.md`), e um teste real em
  outro node multi-GPU do cluster (`lunaris`, ver `docs/historico/controles-e-limitacoes.md`) confirmou que o
  índice "0" que `nvidia-smi`/`rocm-smi` usam por padrão não é garantidamente a mesma placa física que
  o job de fato usou. Não temos como confirmar isso retroativamente para a campanha já executada no
  `cidia`.
- **(adicionada em 2026-09-08)** Contenção com outro job de outro usuário no mesmo nó: `scontrol show
  partition cidia` confirma `OverSubscribe=NO` — ou seja, ao contrário de 7 das outras 8 partições
  usadas neste projeto, a partição `cidia` **não garante isolamento de nó por padrão**. A campanha do
  `cidia` foi submetida sem `--exclusive` (correção só aplicada depois, ver
  `docs/historico/controles-e-limitacoes.md`), então não podemos descartar que outro job estivesse rodando no
  mesmo nó, disputando CPU/memória/PCIe, durante parte da coleta. Isso é consistente com o padrão
  observado (instabilidade concentrada no tamanho mais sensível a latência, não um deslocamento
  uniforme de todas as medições) mas, como as outras hipóteses desta lista, não foi confirmado
  experimentalmente — não temos um registro de `squeue`/`sacct` do momento exato da coleta do `cidia`
  para verificar se havia de fato outro job concorrente.

Optamos por registrar esta observação como uma limitação em aberto, em vez de atribuir uma causa não verificada experimentalmente. Investigação adicional (isolar o node, checar uso concorrente da segunda GPU via `nvidia-smi`/`sacct` no momento exato da coleta, repetir a campanha em horário de baixa contenção) fica como trabalho futuro.

**Atualização (2026-09-07)**: tentamos adicionar captura direta das duas primeiras hipóteses acima —
não foi possível aplicar retroativamente às 5 campanhas já concluídas, porque a coleta delas é anterior
a essa mudança, e a captura de ASPM especificamente **se mostrou indisponível** num teste real (smoke
test em `lunaris`): `lspci -vv` sem privilégio de root não expõe os campos de ASPM neste cluster, então
essa hipótese permanece genuinamente em aberto, sem forma conhecida de verificação sem acesso root. Já a
quarta hipótese (índice de GPU errado) passou a ter uma correção real: `scripts/coletar_campanha.py`
agora captura a PCIe de forma autoritativa via sysfs, endereçada pelo `pci_bus_id` que o benchmark
realmente reportou no CSV, eliminando a ambiguidade de índice para campanhas futuras — ver
`docs/historico/controles-e-limitacoes.md`. Uma repetição futura da campanha no `cidia` com essa captura corrigida
ajudaria a descartar (ou confirmar) a quarta hipótese, mesmo sem poder testar a de ASPM.

**Atualização (2026-09-08)**: adicionamos a quinta hipótese acima (contenção de nó, `OverSubscribe=NO`)
depois de investigar a política real de exclusividade das partições do PCAD. A partir desta data,
`pcad/executar_campanha_pcad.py` inclui `--exclusive` em todo job gerado, o que fecha essa lacuna para
campanhas futuras (incluindo uma eventual repetição da campanha do `cidia`). Assim como a quarta
hipótese, esta também permanece não confirmada para a campanha já coletada — só uma repetição com
`--exclusive` e/ou um registro de `squeue`/`sacct` do momento exato da coleta anterior poderia confirmar
ou descartar sua contribuição para a anomalia observada.

## Rastreabilidade

Cada linha do resumo estatístico é rastreável ao commit git e ao job Slurm exato que a gerou, via o campo `git.commit` e `campaign_id` no `manifest.json` de cada `campaigns/<id>/`:

| Máquina | Campaign ID | Job Slurm | Commit |
|---|---|---:|---|
| beagle | pcad-beagle-job819583_20260907T003123Z | 819583 | bcde1d2 |
| poti2 | pcad-poti2-job819587_20260907T014231Z | 819587 | d67edb5 |
| cidia | pcad-cidia-job819588_20260907T014340Z | 819588 | a2a14d3 |
| tupi3 | pcad-tupi3-job819589_20260907T014757Z | 819589 | c220166 |
| grace1 | pcad-grace1-job819597_20260907T020311Z | 819597 | 108edd8 |
| lunaris (AMD, N=50) | pcad-lunaris-job819647_20260907T160453Z | 819647 | 4fdfed5 |
| draco1 (Tesla K20m, N=60) | pcad-draco1-job819680_20260907T175249Z | 819680 | 11adab4 |
| hype5 (Tesla K80, N=50) | pcad-hype5-job819665_20260907T174254Z | 819665 | 11adab4 |

## AMD/ROCm: campanha de validação concluída (2026-09-07)

O suporte a GPUs AMD via ROCm/HIP está implementado no benchmark e no job Slurm (detecção automática de
acelerador — ver `docs/historico/objeto-e-escopo.md`), foi validado em hardware real via smoke test em `lunaris`
(job 819607) e agora tem **campanha de validação completa** (job 819647, N=50, 1000 medições, todas
`operation_status=OK`) — ver tabelas acima. Inventário completo de partições NVIDIA/AMD/"Tesla" em
`docs/historico/inventario-maquinas.md`.

## Tesla (NVIDIA datacenter): duas máquinas com campanha de validação concluída (2026-09-07)

Das três máquinas de classe "Tesla" identificadas no inventário (`blaise`, `hype5`, `draco1-7` — ver
`docs/historico/inventario-maquinas.md`), duas já têm ciclo completo (smoke test → piloto → decisão de N →
campanha de validação → verificação de precisão real) executado em hardware real, sem nenhum bug encontrado em
nenhuma das duas (diferente do AMD, que teve 3 bugs reais corrigidos ao longo do processo):

- **`hype5`** (Tesla K80, job de validação 819665): N=50 (mesma projeção de pior caso do piloto — CoV=14,25%,
  n=41,57 — que motivou o N=50 do AMD), 1000 medições, todas `operation_status=OK`, **20/20 condições**
  dentro da meta de precisão de 5% (pior caso 3,50%).
- **`draco1`** (Tesla K20m, job de validação 819680, geração mais antiga do laboratório): N=60 (piloto mostrou
  pior caso CoV=15,58%, n=49,65 — maior que o do `hype5`/AMD, justificando o N maior), 1200 medições,
  todas `operation_status=OK`, **20/20 condições** dentro da meta de precisão de 5% (pior caso 3,24%).

A terceira máquina Tesla, `blaise` (Tesla P100 ×4, "a opção mais forte tecnicamente" segundo o
inventário), já tem piloto real concluído e N decidido — ver seção seguinte. A campanha de validação em
si ainda não foi executada.

## Extensão pendente: `blaise` (Tesla P100)

`blaise` é a única máquina do inventário ainda sem campanha de validação completa. O piloto (N=10, job
819682, submetido depois que o nó liberou de um job de longa duração de outro usuário do laboratório) já
foi concluído: 200 medições, todas `operation_status=OK`, GPU identificada de forma única
(`Tesla P100-SXM2-16GB`, bus `0000:05:00.0`). Pior caso: bytes=65536/H2D, CoV=11,85%, projetando n=28,73
para 5% de precisão (`scripts/dimensionar_n.py`) — abaixo dos piores casos de AMD/`hype5`/`draco1`
(14-16%), mas quase 3× acima do pior caso NVIDIA "consumer" (~4,2%). **N decidido: 40** (ver
`docs/historico/metricas.md`). Falta rodar a campanha de validação com esse N — comando em `pcad/README.md`.

**Spec de fabricante já registrada de antemão (2026-09-08)**: a Tesla P100 tem interface PCIe 3.0 x16
segundo o *product brief* oficial da NVIDIA (`docs/historico/referencias.md`, referência [22]) — o mesmo Gen3 x16
nominal do `hype5`/Tesla K80 e do `cidia`/RTX 2080 Ti. Isso é registrado aqui **antes** da campanha real
rodar, de propósito: quando o `blaise` tiver dados, a linha dele poderá ser adicionada à tabela "Achado
principal" acima comparando o link realmente medido contra este valor de spec já fixado, sem qualquer
ajuste feito a posteriori. Teórico aproximado para Gen3 x16 (se o link medido bater com o spec): ~15,75
GB/s (mesma referência [23] usada para as demais máquinas).

Quando essa campanha (piloto e, em seguida,
formal) existir, a extensão desta análise é mecânica: adicionar a nova entrada ao dicionário
`FORMAL_CAMPAIGNS` em `analysis/analisar_campanhas.py` e reexecutar o script — ele já gera
`resumo_estatistico.csv` e `maquinas.json` de forma agregada para qualquer conjunto de campanhas ali
listado (incluindo a verificação de precisão real/IC95%, com o `t` de Student correto para qualquer N),
sem exigir mudança de lógica, como já demonstrado ao adicionar o `lunaris`, o `draco1` e o `hype5`.
