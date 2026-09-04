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

Transferências bloqueantes H2D e D2H realizadas por CUDA entre memória host pinned/page-locked e memória da GPU.

## Técnica principal

Medição experimental em sistema real por microbenchmark CUDA.

## Métricas

- Tempo de transferência em segundos.
- Throughput efetivo em GB/s.
- Status da operação CUDA.
- Integridade da transferência D2H por verificação de padrão.

## Fatores e parâmetros

- Tamanho do buffer.
- Direção: H2D ou D2H.
- GPU, fabricante, driver e versão CUDA.
- Geração e largura PCIe expostas.
- Número de repetições.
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

## Próximos passos

1. Revisar proposta e apresentação da Etapa 1.
2. Confirmar acesso ao PCAD e às partições GPU.
3. Executar campanha piloto via Slurm.
4. Fixar parâmetros da campanha formal.
5. Executar campanhas comparáveis em diferentes plataformas disponíveis.
6. Produzir análise e figuras apenas a partir dos dados coletados.

## Limitações conhecidas

O ambiente inicial é uma VM. A topologia PCIe física completa, o posicionamento físico de vCPU e a atividade de outras VMs podem não estar visíveis. O projeto registrará o ambiente observável e não inferirá características não observadas.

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
