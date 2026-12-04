# Etapa 1 — Proposta do Trabalho Final

## Título provisório

Custo de transferências de dados entre RAM e GPURAM: uma investigação experimental de H2D e D2H

## Grupo

Grupo H — 12

## Tema registrado

Measure the cost of transferring data from RAM to GPURAM, with an experimental investigation of CPU/GPU execution and data-transfer costs.

## Questão científica

Como o tamanho dos dados, a direção da transferência e a configuração GPU/PCIe influenciam o tempo e o throughput efetivo de transferências entre RAM e GPURAM?

## Objeto

Transferências bloqueantes H2D e D2H realizadas por CUDA (GPUs NVIDIA) ou ROCm/HIP (GPUs AMD) entre memória host pinned/page-locked e memória do acelerador — mesmo protocolo experimental para os dois fabricantes (ver `docs/historico/objeto-e-escopo.md`).

## Técnica principal

Medição experimental em sistema real por microbenchmark CUDA/HIP.

## Métricas

- Tempo de transferência em segundos.
- Throughput efetivo em GB/s.
- Status da operação CUDA/HIP.
- Integridade da transferência D2H por verificação de padrão.

## Fatores e parâmetros

- Tamanho do buffer.
- Direção: H2D ou D2H.
- GPU, fabricante do acelerador (NVIDIA/AMD), driver e versão CUDA/ROCm.
- Geração e largura PCIe expostas.
- Número de repetições (decidido por máquina/arquitetura via piloto + verificação de precisão real; N=30 nas 5 máquinas NVIDIA "consumer", N=50 na campanha AMD e em `hype5` (Tesla), N=60 em `draco1` (Tesla) — ver `docs/historico/metricas.md`).
- Número de warm-ups.
- Seed e ordem da execução.
- Nó Slurm, quando aplicável.

## Estado em 04 de setembro (pós-correções metodológicas) de 2026

- Benchmark CUDA implementado.
- Coletor de campanha implementado.
- Campanha de validação de automação preservada.
- Campanha piloto em RTX 3060 preservada.
- Metadados de CPU, GPU, PCIe, NUMA, memória, virtualização e ambiente preservados quando observáveis.
- Execução em PCAD planejada por Slurm.
- Comparações entre múltiplas GPUs/fabricantes ainda dependem de acesso aos equipamentos.

## Estado em 07 de setembro de 2026

- Acesso ao PCAD confirmado; campanhas de validação executadas e commitadas em **8 máquinas** do laboratório:
  **5 NVIDIA "consumer"** (n=30 — `beagle`, `poti2`, `cidia`, `tupi3`, `grace1`, cobrindo PCIe de Gen2 x8 a Gen4 x16),
  **1 AMD** (N=50 — `lunaris`, job 819647, Gen4 x16, maior eficiência de pico observada entre as 8, ~87%)
  e **2 NVIDIA "Tesla"** (`hype5`, Tesla K80, N=50, job 819665, Gen3 x16; `draco1`, Tesla K20m, N=60, job
  819680, Gen2 x16 — ambas com 20/20 condições dentro da meta de precisão de 5%). Falta apenas `blaise`
  (Tesla P100, piloto concluído, N=40 decidido, campanha de validação ainda não executada) para completar
  o inventário.
- Análise comparativa entre as 8 máquinas produzida (`analysis/resultados-comparativos.md`,
  `analysis/analisar_campanhas.py`), incluindo a validação do throughput medido contra a banda teórica do
  link PCIe real de cada máquina — item central do experimento conforme o Prof. Lucas.
- Justificativa estatística de N=30 fortalecida com cálculo formal de CoV/n (Hoefler & Belli) a partir dos
  dados reais do piloto (`docs/historico/metricas.md`).
- Extensão a AMD/ROCm **implementada** (`benchmark/gpu_transfer_benchmark_hip.cpp`,
  `scripts/gpu_transfer_preflight_rocm.sh`), com detecção automática de acelerador no job Slurm — sem
  intervenção manual para escolher entre NVIDIA e AMD. Sugerida explicitamente pelo Prof. Lucas
  ("talvez até em AMD"). Inventário completo de partições NVIDIA/AMD/"Tesla" em `docs/historico/inventario-maquinas.md`.
- **AMD validado em hardware real**: smoke test em `lunaris` (job 819607) — compilação `hipcc`, preflight
  e piloto de N=10 executados com sucesso.
- **Correção metodológica importante**: a verificação retroativa da precisão real (IC95%, não apenas
  projeção de piloto) nas 5 campanhas NVIDIA mostrou que a alegação anterior de "margem de ~8,2×" não se
  sustentava para o `cidia` (7 de 20 condições abaixo da meta de 5%). O procedimento de decisão de N foi
  corrigido para ser uniforme e verificado a posteriori em todas as máquinas — ver `docs/historico/metricas.md`. O
  piloto real do `lunaris` também projetou um N bem maior (N=50, não 30) que o das máquinas NVIDIA.
- **Campanha de validação AMD concluída** (job 819647, N=50, 1000 medições, todas `operation_status=OK`,
  19/20 condições dentro da meta de precisão de 5%) — ver `docs/historico/metricas.md` e
  `analysis/resultados-comparativos.md`.
- **Campanhas formais Tesla concluídas em duas máquinas** (`hype5`, Tesla K80, job 819665, N=50, 1000
  medições, todas `operation_status=OK`, 20/20 condições dentro da meta de 5%; `draco1`, Tesla K20m, job
  819680, N=60, 1200 medições, todas `operation_status=OK`, 20/20 condições dentro da meta) — nenhum bug
  encontrado em nenhuma das duas, diferente do AMD (3 bugs corrigidos). O `hype5` teve a **menor
  eficiência de pico de PCIe** entre todas as máquinas com link "cheio" (~57% H2D, contra ~46% do
  `cidia` com link também Gen3 x16 nominal) — hipótese em aberto sobre o switch PCIe interno compartilhado
  entre as duas GPUs da placa K80 — ver `analysis/resultados-comparativos.md`.
- **Ainda pendente**: `blaise` (Tesla P100) — piloto concluído (N=10, job 819682, 200 medições, todas
  `operation_status=OK`), pior caso CoV=11,85%, N=40 decidido (ver `docs/historico/metricas.md`); falta rodar a
  campanha de validação em si (comando pronto em `pcad/README.md`) — única máquina do inventário ainda
  sem campanha de validação completa.

## Próximos passos

1. ~~Identificar e reservar nó(s) AMD do PCAD~~ — feito (`lunaris`, ver `docs/historico/inventario-maquinas.md`).
2. ~~Compilar e validar `gpu_transfer_benchmark_hip.cpp` com `hipcc` em hardware AMD real~~ — feito (smoke test, job 819607).
3. ~~Rodar piloto curto (n=10) no `lunaris` para recalcular CoV/N~~ — feito; N decidido: **50**.
4. ~~Executar a campanha de validação (N=50) no `lunaris`~~ — **feito** (job 819647, 1000 medições, todas `operation_status=OK`, 19/20 condições dentro da meta de 5% de precisão, maior eficiência de PCIe de pico entre as 8 máquinas medidas ~87%).
5. ~~Identificar e reservar nó(s) de classe "Tesla" do PCAD e repetir o ciclo piloto → decisão de N → campanha de validação~~ — **feito em 2 das 3 máquinas** (`hype5`, Tesla K80, N=50, job 819665, 20/20 condições dentro da meta; `draco1`, Tesla K20m, N=60, job 819680, 20/20 condições dentro da meta). Falta `blaise` (Tesla P100, piloto job 819682 concluído, N=40 decidido, campanha de validação pendente).
6. ~~Estender `analysis/analisar_campanhas.py`/`analysis/resultados-comparativos.md` com os novos dados do AMD~~ — feito. Mesma extensão feita para `hype5` e `draco1`.
7. Revisar proposta e apresentação da Etapa 1 com os resultados e a extensão multi-fabricante já implementada e validada em hardware real (5 NVIDIA + 1 AMD + 2 Tesla; falta `blaise` para fechar o inventário completo).
8. Criar os slides da apresentação da Proposta (`presentation/` ainda vazia).

## Limitações conhecidas

O ambiente inicial (piloto RTX 3060) era uma VM; a topologia PCIe física completa, o posicionamento
físico de vCPU e a atividade de outras VMs podiam não estar visíveis nesse ambiente. As campanhas de validação
já executadas rodam em hardware físico do PCAD (não em VM), mitigando essa limitação para os dados usados
nas conclusões — mas informações de topologia física não expostas pelo sistema operacional convidado/nó
(ex.: root port completo do PCIe) continuam registradas como indisponíveis quando não observáveis, nunca
inferidas.

---

## Correções metodológicas (04 de setembro de 2026)

### 1. Verificação de integridade H2D completa
- **Problema:** Apenas repetições ímpares (H2D-first) validavam H2D indiretamente via D2H subsequente.
- **Correção:** Implementada função `verify_h2d_post()` que verifica integridade de H2D após medição, fora da janela cronometrada, em ambos os branches (par e ímpar).
- **Documentação:** Nota de assimetria metodológica adicionada em `docs/historico/metricas.md`.

### 2. Proveniência Git automática
- **Problema:** Campanhas locais tinham `git_revision=unavailable` porque `--source-git-commit` só era passado via Slurm.
- **Correção:** Função `capture_git_info()` em `scripts/coletar_campanha.py` faz fallback automático via `git rev-parse HEAD` + `status --porcelain`.

### 3. Plano de máquinas físicas do laboratório
- **Direcionamento:** Prof. Lucas (feedback verbal, 2026-09-04) orientou usar máquinas físicas com PCIe x4/x8/x16 e GPUs de outros fabricantes, em vez de simulação.
- **Documentação:** Seção adicionada em `docs/historico/objeto-e-escopo.md` com procedimento de reserva de máquinas.

### 4. Campanha de validação versionada
- `campaigns/pos-correcao_20260904T041827Z/` commitada com protocolo corrigido.

---

## Correções metodológicas (07 de setembro de 2026)

### 1. Inventário de hardware e identificação automática de GPU
- **Problema:** não havia documentação versionada de quais partições do PCAD são AMD/ROCm vs. NVIDIA
  classe "Tesla" (são coisas diferentes — Tesla é uma linha de datacenter da própria NVIDIA).
- **Correção:** `docs/historico/inventario-maquinas.md` criado a partir de `sinfo`/`scontrol` reais; job Slurm
  passou a logar `GPU_MODEL=` explicitamente, cruzável com o inventário.

### 2. Proveniência ROCm ausente em `scripts/coletar_campanha.py`
- **Problema:** o coletor só registrava proveniência de GPU/PCIe via `nvidia-smi`/`nvcc`; uma campanha
  AMD real teria zero proveniência de hardware no manifesto.
- **Correção:** adicionados os comandos equivalentes ROCm (`rocm-smi`, `amd-smi`, `hipcc --version`) e o
  campo `manifest["rocm_environment"]`.

### 3. Bug de case-sensitivity na identificação de GPU AMD
- **Problema:** encontrado em smoke test real no `lunaris` — o grep de `rocm-smi --showproductname`
  usava `Card series:` (minúsculo) mas a saída real é `Card Series:`, resultando em `GPU_MODEL=unknown`.
- **Correção:** grep case-insensitive (`-Eio`) em `jobs/pcad_transfer_formal.slurm`,
  `pcad/executar_campanha_pcad.py` e `scripts/gpu_transfer_preflight_rocm.sh`.

### 4. Limitação de ASPM sem privilégio root
- **Problema:** tentativa de capturar estado de ASPM (`lspci -vv`, campo `LnkCtl`) para investigar a
  anomalia do `cidia`.
- **Resultado:** confirmado em teste real que `lspci -vv` sem root não expõe esses campos neste cluster.
  Documentado honestamente como limitação em `docs/historico/controles-e-limitacoes.md`, em vez de deixado como
  correção aparente mas não funcional.

### 5. Índice de GPU ambíguo em nós multi-GPU
- **Problema:** confirmado em teste real no `lunaris` (2 GPUs físicas) — `rocm-smi`/`nvidia-smi` sem
  índice explícito podem identificar uma placa física diferente da que o benchmark de fato usa; o
  preflight capturou `0000:03:00.0` enquanto o benchmark reportou `0000:43:00.0`. Afeta potencialmente
  qualquer node multi-GPU já medido (`cidia`, `beagle`), gerando uma nova hipótese para a anomalia do
  `cidia`.
- **Correção:** `scripts/coletar_campanha.py` passou a ler geração/largura PCIe via sysfs, endereçada
  pelo `pci_bus_id` real reportado pelo próprio benchmark (`manifest["pcie_confirmed"]`), eliminando a
  ambiguidade de índice para campanhas futuras.

### 6. Alegação de precisão estatística não se sustentava para todas as máquinas
- **Problema:** a alegação de "margem de ~8,2× sobre o mínimo estatístico" para N=30 era calculada a
  partir de um único piloto (`poti4`) e presumida válida para qualquer máquina. Ao calcular a precisão
  real (IC95%) **a partir dos dados já coletados** das 5 campanhas de validação (não apenas da projeção do
  piloto), constatou-se que o `cidia` não atinge a meta de 5% em 7 das 20 condições medidas (pior caso
  18,09%), e o `grace1` tem uma condição limítrofe (5,46%).
- **Correção:** metodologia reformulada para duas etapas uniformes, aplicadas a qualquer máquina — (1)
  projeção de N a partir de piloto curto, (2) verificação da precisão real atingida a partir dos dados da
  campanha de validação, sempre reportada explicitamente por `(máquina, bytes, direção)` em vez de uma margem
  única presumida. Implementado em `analysis/analisar_campanhas.py`; detalhado em `docs/historico/metricas.md`.
  Também motivou a decisão de N=50 (em vez de 30) para a campanha de validação AMD, cujo piloto real mostrou
  CoV de pior caso (14,26%) bem acima do observado nas máquinas NVIDIA.

### 7. Extensão à classe "Tesla" (NVIDIA datacenter) validada em duas máquinas reais
- **Contexto:** com a metodologia de N corrigida (item 6), o mesmo ciclo (smoke test → piloto →
  decisão de N → campanha de validação → verificação de precisão real) foi aplicado às duas máquinas Tesla
  disponíveis no momento (`hype5`, Tesla K80; `draco1`, Tesla K20m — a terceira, `blaise`, estava
  ocupada por outro usuário na época; o nó liberou depois e o piloto foi concluído, com N=40 decidido —
  ver `docs/historico/metricas.md`; falta a campanha de validação em si).
- **Resultado:** nenhum bug de código encontrado em nenhuma das duas máquinas (diferente do AMD, que
  teve 3 bugs reais corrigidos). Pilotos reais mostraram piores casos de CoV semelhantes ou maiores que
  o AMD (14,25% no `hype5`, 15,58% no `draco1` — o maior entre as 8 máquinas já pilotadas), motivando
  N=50 e N=60 respectivamente. As duas campanhas de validação atingiram a meta de precisão de 5% em **todas**
  as 20 condições cada.
- **Achado adicional:** a captura de PCIe via sysfs (`manifest["pcie_confirmed"]`, criada originalmente
  para resolver a ambiguidade de índice em multi-GPU no `lunaris`) também resolveu, nas duas máquinas
  Tesla, um problema distinto — o preflight não conseguia capturar geração/largura PCIe **de forma
  alguma** nesses drivers mais antigos (não só em multi-GPU), aparentemente por formatação divergente do
  `pci_bus_id` entre `nvidia-smi` e sysfs. Documentado em `docs/historico/controles-e-limitacoes.md`.
- **Observação em aberto:** o `hype5` (Tesla K80) teve a menor eficiência de pico de PCIe entre todas as
  máquinas com link "cheio" (~57% H2D contra ~87% do `lunaris`) — hipótese não verificada sobre o switch
  PCIe interno compartilhado entre as duas GPUs físicas da placa K80, registrada como limitação em vez de
  conclusão — ver `analysis/resultados-comparativos.md`.
