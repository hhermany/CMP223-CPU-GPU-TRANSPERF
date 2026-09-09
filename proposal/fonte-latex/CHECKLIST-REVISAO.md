# Checklist final - CMP223 Etapa 1 / V11 FINAL

## Escopo
- [x] Tema central: medir o custo RAM -> GPURAM em hardware real.
- [x] H2D é o objeto principal; D2H é caracterização complementar.
- [x] Sem Heat2D, tempo de kernel, speedup, StarPU, SimGrid ou modelagem do PCIe.
- [x] A proposta não apresenta resultados da campanha principal.

## Método e desenho
- [x] Medição direta por microbenchmark CUDA/HIP.
- [x] Memória host pinned/page-locked.
- [x] 10 níveis de tamanho, 1 KiB a 256 MiB.
- [x] Plataformas comparadas como máquinas completas, sem decomposição causal indevida.
- [x] Ordem pseudoaleatorizada e seed registrada.
- [x] $N_p$ dimensionado por plataforma com 95% de confiança e meta de 5% de erro relativo.
- [x] Valores decididos: 30 (beagle/cidia/poti/tupi/grace), 50 (lunaris/hype5), 60 (draco), 40 (blaise).
- [x] sirius permanece pendente de alocação própria; $N_p$ será definido pelo mesmo procedimento.

## Métricas
- [x] Tempo H2D/D2H: responsividade, LB.
- [x] Throughput efetivo: produtividade, HB.
- [x] PCIe nominal separado do enlace observado.
- [x] CV e IC95% usados para estabilidade/precisão, não como metas de desempenho.
- [x] Integridade H2D e D2H verificada byte a byte fora da janela cronometrada.

## Plataformas e PCIe
- [x] lunaris: Gen4 x16 observado.
- [x] sirius: enlace a confirmar em alocação própria.
- [x] blaise: Gen3 x16 observado.
- [x] beagle: Gen2 x8 observado, com máximo exposto x16, versus nominal Gen3 x16.

## Reprodutibilidade
- [x] Slurm aloca recursos; jobs da campanha principal solicitam exclusividade do nó.
- [x] Guix preserva manifesto/canais e ferramentas de usuário quando aplicável.
- [x] CUDA/ROCm e toolchain GPU permanecem dependências nativas do nó e são registrados.
- [x] Snakemake 7.7.0 foi validado via Guix/Slurm e adotado no workflow.
- [x] Dados brutos permanecem imutáveis; derivados são reconstruídos por código versionado.
- [x] Git, manifestos, comandos, logs e checksums preservam a cadeia de proveniência.

## Entrega
- [x] ACM Primary Article Template / acmart 2.14 / acmsmall.
- [x] Fontes separados para edição no Overleaf.
- [ ] Integrar `.tex` e PDF final em `proposal/` no repositório real.
- [ ] Recriar o `.tgz` a partir da tag/commit final após integrar a proposta e testar a compilação LaTeX a partir do pacote extraído.
