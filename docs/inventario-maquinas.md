# Inventário de máquinas e GPUs do laboratório PCAD

## Propósito

Este documento fixa **quais partições Slurm do PCAD correspondem a qual fabricante e classe de
GPU** — em particular, separa explicitamente "AMD" de "Tesla", que são coisas diferentes: Tesla é a
linha de GPU de datacenter da própria **NVIDIA** (K20m, K80, P100, V100, T4...), não uma marca AMD.
Sem esse documento, a extensão do projeto a "AMD e Tesla" pedida pelo Prof. Lucas fica ambígua sobre
que partições usar. O inventário abaixo resolve essa ambiguidade com dados reais do cluster, não
suposição.

## Fonte dos dados

Levantado em 2026-09-07 no frontend do PCAD (`gppd-hpc.inf.ufrgs.br`) com:

```bash
sinfo -N -o "%N %P %G"
scontrol show node <nome> | grep -i -E "gres|nodename"
```

`sinfo`/`scontrol` refletem o **hardware instalado** (coluna GRES) e o **estado de disponibilidade no
momento da consulta** (idle/alloc/mix/down) juntos. A classificação de fabricante/modelo abaixo é
estável — não muda entre consultas. O estado de disponibilidade muda o tempo todo (jobs entram e saem)
e deve ser reconsultado com o mesmo comando antes de reservar um nó, em vez de confiar no valor
registrado aqui.

## Tabela completa

| Nó | Partição | GPU (GRES) | Fabricante | Classe | Estado em 2026-09-07 |
|---|---|---|---|---|---|
| beagle | `beagle` | GeForce GTX 1080 Ti ×2 | NVIDIA | consumer/workstation | idle |
| cidia | `cidia` | GeForce RTX 2080 Ti ×2 | NVIDIA | consumer/workstation | mix |
| tupi1 | `tupi` | GeForce RTX 4090 ×1 | NVIDIA | consumer/workstation | alloc |
| tupi2 | `tupi` | GeForce RTX 4090 ×1 | NVIDIA | consumer/workstation | alloc |
| tupi3 | `tupi` | GeForce RTX 4090 ×1 | NVIDIA | consumer/workstation | alloc |
| tupi4 | `tupi` | GeForce RTX 4090 ×1 | NVIDIA | consumer/workstation | alloc |
| tupi5 | `tupi` | GeForce RTX 4090 ×1 | NVIDIA | consumer/workstation | idle |
| tupi6 | `tupi` | GeForce RTX 4090 ×1 | NVIDIA | consumer/workstation | alloc |
| grace1 | `grace` | L40S ×1 | NVIDIA | workstation/datacenter | idle |
| grace2 | `grace` | L40S ×1 | NVIDIA | workstation/datacenter | idle |
| poti1 | `poti` | GeForce RTX 4070 ×1 | NVIDIA | consumer/workstation | alloc |
| poti2 | `poti` | GeForce RTX 4070 ×1 | NVIDIA | consumer/workstation | idle |
| poti3 | `poti` | GeForce RTX 4070 ×1 | NVIDIA | consumer/workstation | alloc |
| poti4 | `poti` | GeForce RTX 4070 ×1 | NVIDIA | consumer/workstation | idle |
| poti5 | `poti` | GeForce RTX 4070 ×1 | NVIDIA | consumer/workstation | idle |
| saude | `saude` | GeForce GTX 1080 Ti ×3 | NVIDIA | consumer/workstation | idle |
| **blaise** | `blaise` | **Tesla P100** ×4 | **NVIDIA** | **datacenter (Tesla)** | alloc (ocupada) |
| **hype4** | `hype` | **Tesla K80** ×2 | **NVIDIA** | **datacenter (Tesla)** | down* (indisponível) |
| **hype5** | `hype` | **Tesla K80** ×2 | **NVIDIA** | **datacenter (Tesla)** | idle |
| hype1-3 | `hype` | nenhuma GPU declarada | — | — | idle/down* (sem GRES) |
| **draco1-7** | `shared` (`shared*`) | **Tesla K20m** ×1-2 cada | **NVIDIA** | **datacenter (Tesla), geração mais antiga** | idle |
| **lunaris** | `lunaris` | **Radeon RX 7900 XT** ×2 | **AMD** | **consumer (RDNA3)** | idle |
| **sirius** | `sirius` | **Radeon RX 7900 XT** ×1 | **AMD** | **consumer (RDNA3)** | idle, `TIMELIMIT=infinite` |
| bali2 | `shared*` | nenhuma GPU declarada | — | — | idle (sem GRES) |

(Estados de `poti`/`tupi`/`cidia` acima refletem a consulta original de `sinfo` sem `-N`, cruzada com o
detalhamento por nó; reconsultar antes de assumir disponibilidade atual.)

## Classificação-resumo

- **NVIDIA, consumer/workstation** (já com campanha formal n=30 concluída — ver
  `analysis/resultados-comparativos.md`): `beagle`, `cidia`, `tupi` (`tupi3` usado), `poti` (`poti2`
  usado), `grace` (`grace1` usado). `saude` é a mesma classe (GTX 1080 Ti) mas ainda sem campanha
  formal própria.
- **NVIDIA, datacenter "Tesla"** — duas máquinas com **campanha formal concluída** (2026-09-07):
  `hype5` (Tesla K80, job 819665, N=50, 1000 medições, todas `operation_status=OK`, 20/20 condições
  dentro da meta de precisão de 5%) e `draco1` (Tesla K20m, a geração mais antiga do cluster — partição
  `shared`, job 819680, N=60, 1200 medições, todas `operation_status=OK`, 20/20 condições dentro da
  meta) — ver `analysis/resultados-comparativos.md`. `blaise` (Tesla P100, a opção mais forte
  tecnicamente) tem um piloto (N=10, job 819682) pendente na fila do Slurm, aguardando o nó liberar
  (estava ocupado por um job de outro usuário) — única extensão ainda pendente no inventário.
- **AMD/ROCm** — `lunaris` (2 GPUs): **campanha formal concluída** (job 819647, N=50, 1000 medições,
  todas `operation_status=OK`, 19/20 condições dentro da meta de precisão de 5%, maior eficiência de
  PCIe de pico entre as 8 máquinas já medidas — ver `analysis/resultados-comparativos.md`). `sirius`
  (1 GPU, livre, sem limite de tempo) segue como candidata caso se queira uma segunda máquina AMD.

Nota sobre `lunaris`/`sirius`: a Radeon RX 7900 XT é uma GPU **consumer** (arquitetura RDNA3), não da
linha "Instinct" (datacenter) da AMD. O suporte ROCm em GPUs consumer costuma funcionar, mas é
historicamente menos maduro/testado que nas Instinct — por isso o preflight
(`scripts/gpu_transfer_preflight_rocm.sh`) foi desenhado para degradar graciosamente (`rocm-smi` →
`amd-smi` → `lspci`/sysfs) em vez de presumir que todos os campos de uma ferramenta específica vão
existir.

## Como a detecção automática do job usa este inventário

O job Slurm (`jobs/pcad_transfer_formal.slurm`, gerado por `pcad/executar_campanha_pcad.py submit`) não
lê este arquivo — ele detecta o acelerador **dinamicamente** checando `command -v nvcc` /
`command -v hipcc` no `PATH` do node alocado, e roda a variante de benchmark/preflight correspondente,
exatamente como pedido: quem submete o job não precisa saber de antemão qual acelerador a partição tem.
Este documento serve para **auditoria e planejamento humano** — decidir qual partição reservar a
seguir, e para conferência cruzada: o job agora também registra explicitamente `GPU_MODEL=...` no log
(a partir de 2026-09-07), que deve bater com a linha correspondente desta tabela. Divergência entre o
`GPU_MODEL` logado e esta tabela é sinal de alocação errada ou de hardware trocado no laboratório — vale
investigar antes de aceitar os dados da campanha.

## Reconsultando o estado atual

Antes de reservar qualquer nó desta tabela, reconsulte a disponibilidade real:

```bash
sinfo -N -o "%N %P %G %t"
```

A coluna de estado (`%t`) muda constantemente; a coluna de GPU (`%G`) não deveria mudar entre consultas
— se mudar, é sinal de reconfiguração de hardware do laboratório e este documento deve ser atualizado.
