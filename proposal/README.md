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

Transferências bloqueantes H2D e D2H realizadas por CUDA (GPUs NVIDIA) ou ROCm/HIP (GPUs AMD) entre memória host pinned/page-locked e memória do acelerador — mesmo protocolo experimental para os dois fabricantes (ver `docs/objeto-e-escopo.md`).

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
- Número de repetições (N=30, justificado estatisticamente — ver `docs/metricas.md`).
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

- Acesso ao PCAD confirmado; campanhas formais (n=30) executadas e commitadas em **5 máquinas NVIDIA**
  do laboratório (`beagle`, `poti2`, `cidia`, `tupi3`, `grace1`), cobrindo PCIe de Gen2 x8 a Gen4 x16.
- Análise comparativa entre as 5 máquinas produzida (`analysis/resultados-comparativos.md`,
  `analysis/analisar_campanhas.py`), incluindo a validação do throughput medido contra a banda teórica do
  link PCIe real de cada máquina — item central do experimento conforme o Prof. Lucas.
- Justificativa estatística de N=30 fortalecida com cálculo formal de CoV/n (Hoefler & Belli) a partir dos
  dados reais do piloto (`docs/metricas.md`).
- Extensão a AMD/ROCm **implementada** (`benchmark/gpu_transfer_benchmark_hip.cpp`,
  `scripts/gpu_transfer_preflight_rocm.sh`), com detecção automática de acelerador no job Slurm — sem
  intervenção manual para escolher entre NVIDIA e AMD. Sugerida explicitamente pelo Prof. Lucas
  ("talvez até em AMD").
- **Ainda não executado**: nenhuma campanha em hardware AMD real, por falta de acesso a um nó AMD do PCAD
  até o momento; nome de partição AMD/Tesla ainda não confirmado.

## Próximos passos

1. Identificar e reservar nó(s) AMD e nó(s) de classe "Tesla" do PCAD (nome de partição via `sinfo`/inventário do laboratório).
2. Compilar e validar `gpu_transfer_benchmark_hip.cpp` com `hipcc` em hardware AMD real (smoke test, análogo ao já feito para CUDA).
3. Rodar piloto curto (n≈10) na(s) máquina(s) nova(s) para recalcular CoV/N antes da campanha formal.
4. Executar campanhas formais (n=30) nas máquinas AMD/Tesla, com a mesma proveniência já usada nas NVIDIA.
5. Estender `analysis/analisar_campanhas.py`/`analysis/resultados-comparativos.md` com os novos dados.
6. Revisar proposta e apresentação da Etapa 1 com os resultados e a extensão multi-fabricante já implementada.

## Limitações conhecidas

O ambiente inicial (piloto RTX 3060) era uma VM; a topologia PCIe física completa, o posicionamento
físico de vCPU e a atividade de outras VMs podiam não estar visíveis nesse ambiente. As campanhas formais
já executadas rodam em hardware físico do PCAD (não em VM), mitigando essa limitação para os dados usados
nas conclusões — mas informações de topologia física não expostas pelo sistema operacional convidado/nó
(ex.: root port completo do PCIe) continuam registradas como indisponíveis quando não observáveis, nunca
inferidas.

---

## Correções metodológicas (04 de setembro de 2026)

### 1. Verificação de integridade H2D completa
- **Problema:** Apenas repetições ímpares (H2D-first) validavam H2D indiretamente via D2H subsequente.
- **Correção:** Implementada função `verify_h2d_post()` que verifica integridade de H2D após medição, fora da janela cronometrada, em ambos os branches (par e ímpar).
- **Documentação:** Nota de assimetria metodológica adicionada em `docs/metricas.md`.

### 2. Proveniência Git automática
- **Problema:** Campanhas locais tinham `git_revision=unavailable` porque `--source-git-commit` só era passado via Slurm.
- **Correção:** Função `capture_git_info()` em `scripts/coletar_campanha.py` faz fallback automático via `git rev-parse HEAD` + `status --porcelain`.

### 3. Plano de máquinas físicas do laboratório
- **Direcionamento:** Prof. Lucas (feedback verbal, 2026-09-04) orientou usar máquinas físicas com PCIe x4/x8/x16 e GPUs de outros fabricantes, em vez de simulação.
- **Documentação:** Seção adicionada em `docs/objeto-e-escopo.md` com procedimento de reserva de máquinas.

### 4. Campanha de validação versionada
- `campaigns/pos-correcao_20260904T041827Z/` commitada com protocolo corrigido.
