# Auditoria do enlace PCIe de todas as GPUs: geração, largura e banda (plano registrado antes da coleta, 03/11/2026)

**Pergunta.** Para cada host, a banda com memória fixada é explicada pela geração e pela largura (lanes) negociadas no
caminho entre a GPU e a CPU? Onde não é, o que se pode descartar?

**Coleta** (`coletar.sbatch`, um job exclusivo por host, com todas as GPUs do nó):
1. Para cada GPU: a cadeia PCIe inteira até a CPU (GPU, switches/pontes e porta raiz), com geração e largura atuais e
   máximas de cada elo (`/sys`), nó NUMA e grupo IOMMU.
2. Para cada GPU, com a CPU do nó NUMA da GPU: o binário da campanha formal daquele host, N = 10, 3 aquecimentos, K = 1,
   64 e 256 MiB, fixada e paginável. Durante as cópias, a cada 0,2 s, geração e largura atuais da GPU e do elo acima.

**Nominal por elo:** taxa por via × vias × codificação (8b/10b em Gen1 e Gen2; 128b/130b em Gen3 e Gen4). O nominal do
caminho é o do elo mais lento.

**Previsões:**
- **L1, enlace explica a banda.** Nos hosts sem anomalia, a banda fixada de 256 MiB fica entre 75% e 90% do nominal do
  caminho (faixa observada na formal em Gen2, Gen4 e no Saude). Fora dessa faixa, o enlace não basta para explicar.
- **L2, Beagle.** A GPU da formal (05:00.0) negociou ×8. Se a porta raiz acima dela tiver largura máxima ×8, o slot tem
  8 lanes ligadas (configuração física); se tiver ×16, a GPU negociou abaixo do possível. Se a outra GPU do Beagle
  (42:00.0) negociar ×16, sua banda fixada deve ficar perto do dobro (≥ 5,5 GB/s).
- **L3, Hype5.** A Tesla K80 tem duas GPUs na mesma placa, atrás de um switch PCIe: o elo mais lento do caminho é o
  ×16 do switch para a CPU, e as duas GPUs devem dar a mesma banda.
- **L4, GPUs do mesmo host.** GPUs iguais no mesmo host, com o mesmo caminho nominal, dão banda igual (diferença < 5%).

**Regra de relato.** Cada host recebe uma linha: caminho negociado, nominal, medido, % do nominal, e "explicado pelo
enlace" (L1) ou "não explicado", com o que foi descartado. Exploratório; não altera a campanha formal.

## Desvio declarado durante a coleta (03/11/2026, antes de ver as bandas dos hosts afetados)

No Lunaris (AMD), o script filtrou as GPUs com ROCR_VISIBLE_DEVICES e HIP_VISIBLE_DEVICES ao mesmo tempo, e a ordem do
ROCm não segue a ordem PCI: a medição gravada como 0000:03:00.0 foi feita na 0000:43:00.0 (o CSV do benchmark registra o
barramento), e a segunda falhou. Correção: um só filtro por fabricante e conferência do barramento no CSV; a análise
identifica a GPU pelo barramento do CSV. O Lunaris é medido de novo. As GPUs NVIDIA usam CUDA_DEVICE_ORDER=PCI_BUS_ID e
não são afetadas; o barramento do CSV confere isso.
