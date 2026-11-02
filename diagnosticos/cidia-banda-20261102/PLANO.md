# Diagnóstico: por que o Cidia entrega 7,3 GB/s num enlace Gen3 ×16? Plano registrado antes da coleta (02/11/2026)

**Fato.** Na campanha formal, a banda com memória fixada em 256 MiB, K = 1, foi de 7,3 GB/s (H2D) e 7,9 GB/s (D2H) no
Cidia (RTX 2080 Ti), contra 12,0 e 13,2 GB/s no Saude (GTX 1080 Ti), também Gen3 ×16. Com a CPU no nó NUMA da GPU
(campanha NUMA), o Cidia chegou a 7,9 GB/s: a afinidade explica só 8%. A GPU (0000:af:00.0) está ligada direto à porta
raiz A da CPU 1 (ae:00.0), sem switch PCIe, e o enlace lido depois dos jobs é Gen3 ×16. H2D e D2H caem na mesma proporção.

**Tipo.** Diagnóstico exploratório, sem efeito sobre a campanha formal. Sem acesso administrativo, não dá para ler o
MaxPayload/MaxReadReq (espaço de configuração estendido) nem desligar o IOMMU; essas causas só podem ser indicadas.

**Coleta** (`coletar.sbatch`, um job exclusivo por host, as duas GPUs do Cidia):
1. Estado: `/proc/cmdline`, `/sys/class/iommu`, grupo IOMMU da GPU, velocidade e largura do enlace da GPU e da porta
   raiz (sysfs), `nvidia-smi -q` completo antes e depois (contadores de replay do PCIe), memória por nó NUMA e `lspci -vvv`
   (o que um usuário comum vê).
2. Medição: o mesmo binário da formal (SHA256 conferido), N = 10, 3 aquecimentos, pinned e pageable, K = 1,
   B = 16, 64 e 256 MiB, em cada GPU × CPU (a primeira CPU do nó NUMA 1 e a CPU 0). Durante as cópias, a cada 100 ms,
   amostra a geração e a largura do enlace; a cada 1 s, a vazão PCIe informada pelo driver.
3. Controle: o mesmo no Saude (uma GPU, CPU 0).

**Hipóteses e previsões:**
- **H1, problema da GPU ou do slot.** Prevê: a outra GPU do Cidia (d8:00.0, outra porta raiz) entrega ≥ 11 GB/s.
  Se as duas ficarem perto de 7,5 GB/s, H1 é descartada e a causa é da plataforma.
- **H2, o enlace cai durante a cópia.** Prevê: geração < 3 ou largura < 16 nas amostras durante as cópias.
- **H3, erros no enlace.** Prevê: aumento dos contadores de replay do PCIe da GPU durante a coleta.
- **H4, IOMMU traduzindo DMA.** Indício, não prova: IOMMU ativo no Cidia (`intel_iommu=on` sem `iommu=pt`, ou grupo
  IOMMU do tipo DMA) e não no Saude.
- **H5, afinidade NUMA.** Já medida: a CPU local é cerca de 8% mais rápida; não explica 7,3 contra 12.
- **H6, limite do conjunto CPU/porta raiz (Xeon Silver 4208, Cascade Lake).** Explicação residual se H1 a H4 forem
  descartadas; não é testável sem outra plataforma igual.

**Regra de relato.** Relatar as hipóteses descartadas e as compatíveis, sem afirmar causa além do que os dados mostram.

## Extensão registrada antes da coleta (02/11/2026, depois de ver só o estado do Cidia e do Saude, sem as medições)

**Visto até aqui:** no Cidia o IOMMU está ativo e a GPU está num grupo do tipo `DMA-FQ` (DMA traduzido); no Saude não
há grupos IOMMU. A linha de boot é igual nos dois (sem `intel_iommu`/`iommu=pt`).

**Teste entre hosts (H4b).** Ler o mesmo estado (grupos IOMMU, tipo do grupo da GPU, linha de boot) em todos os hosts
disponíveis, com `estado-iommu.sbatch` (um job curto por host, sem medição). **Previsão:** se a tradução DMA reduz a
banda, os hosts com GPU em grupo `DMA`/`DMA-FQ` ficam abaixo dos pares da mesma classe de enlace na campanha formal
(Gen3 ×16: Saude 12,0; Blaise 10,1; Hype5 9,1; Cidia 7,3 GB/s, H2D fixada em 256 MiB; Gen4 ×16: 23,9 a 28,0 GB/s).
Se um host com tradução DMA ficar no topo da classe, ou um sem tradução ficar no fundo, H4 perde força. Continua sendo
associação: sem desligar o IOMMU (exige administrador), a causa não fica provada.
