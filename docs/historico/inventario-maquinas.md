# Inventário de máquinas e GPUs do laboratório PCAD

> **Correção em 26/10/2026:** a Etapa 1 e a tabela completa abaixo identificam Sirius com Radeon RX 7900 XT ×1, igual ao modelo listado em Lunaris. Há nove modelos distintos no inventário; Sirius não acrescenta um décimo. Um manifesto de execução do Sirius reporta o rótulo genérico `AMD Radeon Graphics`, mas isso não altera o mapeamento físico da partição. Há baterias técnicas B/M/D/K conhecidas para os nove modelos, incluindo Tesla P100/Blaise e Tesla K20m/Draco3 em `shared`. Dimensionamento formal continua pendente. O estado de disponibilidade da tabela é histórico; este arquivo não é consulta ao vivo do PCAD. Ver `docs/historico/ERRATA-CONTEXTO-2026-10-26.md`.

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

Uma segunda consulta, dessa vez **sem nenhum filtro** (a consulta original passou por `grep` em alguns
pontos do levantamento), foi feita depois para confirmar que a tabela abaixo cobre literalmente todo node
do PCAD, sem omissão — ver a seção "Confirmação de cobertura completa dos modelos de GPU do PCAD" mais
abaixo.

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

## Confirmação de cobertura completa dos modelos de GPU do PCAD (2026-09-07)

Pergunta levantada pelo Henrique: será que a metodologia de "uma medição por classe de hardware" (ver
"Classificação-resumo" abaixo) realmente cobre **todos** os modelos de GPU que existem no PCAD, ou existe
hardware fora do escopo já mapeado que ainda não apareceu nesta tabela? Para responder com certeza, sem
depender de suposição, foi feita uma nova consulta **sem nenhum filtro**:

```bash
sinfo -N -o "%N %P %G %t"
```

Essa consulta retornou 32 linhas — um node por linha, cobrindo literalmente todo node do PCAD nesse
momento, sem nenhuma omissão. A análise dessas 32 linhas confirma duas coisas.

**1) Homogeneidade de hardware dentro de cada partição com múltiplos nodes.** Preocupação original: será
que, por exemplo, dentro de `tupi` (tupi1 a tupi6), algum node tem uma placa diferente dos demais?

| Partição | Nodes com GPU | Modelo | Homogênea? |
|---|---|---|---|
| `tupi` | tupi1–tupi6 (todos) | RTX 4090 | Sim — mesmo modelo e mesma contagem (1 GPU) em todos os 6 |
| `poti` | poti1–poti5 (todos) | RTX 4070 | Sim — mesmo modelo e mesma contagem em todos os 5 |
| `grace` | grace1–grace2 (todos) | L40S | Sim — mesmo modelo em ambos |
| `hype` | apenas hype4 e hype5 (hype1/hype2/hype3 sem GPU) | Tesla K80 | Modelo igual entre os dois que têm GPU; a partição em si é mista |
| `shared` (`shared*`) | draco1–draco7 (bali2 sem GPU) | Tesla K20m | Modelo igual em todos; contagem varia — draco1–draco6 têm 1 GPU cada, draco7 tem 2 |

Confirmado: nenhuma das partições homogêneas (`tupi`, `poti`, `grace`) esconde um node com hardware
diferente. `hype` e `shared` já eram tratadas como não-homogêneas antes desta consulta — por isso os jobs
de validação usaram `--nodelist=hype5` e `--nodelist=draco1` explicitamente, nunca deixando o Slurm escolher
livremente dentro da partição — e esta consulta apenas confirma isso com números exatos, incluindo o
detalhe novo de que `draco7` tem 2 GPUs onde `draco1`–`draco6` têm 1 (mesmo modelo K20m; a campanha
de validação real usou `draco1`, que tem 1 GPU, então não é afetada por essa diferença).

**2) Cobertura de modelos de GPU distintos no PCAD inteiro.** Levantando cada modelo único que aparece
nas 32 linhas:

| Modelo | Onde existe no PCAD | PCIe máx. (spec do fabricante) [ref.] | PCIe medido no PCAD | Testado com campanha real? |
|---|---|---|---|---|
| GeForce GTX 1080 Ti | `beagle`, `saude` | Gen3 x16 [14] | **Gen2 x8** (`beagle` — abaixo do spec) | Sim — via `beagle` |
| GeForce RTX 2080 Ti | `cidia` | Gen3 x16 [15] | Gen3 x16 | Sim |
| GeForce RTX 4090 | `tupi1`–`tupi6` | Gen4 x16 [16] | Gen4 x16 | Sim — via `tupi3` |
| GeForce RTX 4070 | `poti1`–`poti5` | Gen4 x16 [17] | Gen4 x16 | Sim — via `poti2` |
| L40S | `grace1`, `grace2` | Gen4 x16 [18] | Gen4 x16 | Sim — via `grace1` |
| Radeon RX 7900 XT (AMD) | `lunaris`, `sirius` | Gen4 x16 [19] | Gen4 x16 | Sim — via `lunaris` |
| Tesla K80 | `hype4` (down, indisponível), `hype5` | Gen3 x16 [20] | Gen3 x16 | Sim — via `hype5` |
| Tesla K20m | `draco1`–`draco7` | Gen2 x16 [21] (travado no VBIOS da placa) | Gen2 x16 | Sim — via `draco1` |
| **Tesla P100** | **`blaise` — único node do PCAD inteiro com esse modelo** | Gen3 x16 [22] | **Gen3 x16** (`8.0 GT/s x16`, bus `0000:05:00.0`, piloto job 819682) | Sim — via `blaise` |

As referências `[14]`–`[22]` apontam para a documentação oficial de cada fabricante, listada em
`docs/historico/referencias.md`, seção "Especificações oficiais de hardware (geração/lanes PCIe por modelo de
GPU)". O `beagle` é o único caso, entre as 8 máquinas já medidas, em que o link PCIe real fica abaixo do
máximo suportado pela própria placa segundo o fabricante — nas outras sete, incluindo o `draco1` (cujo
teto de Gen2 é da própria placa Tesla K20m, não da topologia do laboratório), o link medido bate
exatamente com o spec. Detalhamento completo do throughput nominal vs. efetivamente medido (GB/s,
eficiência) em `analysis/resultados-comparativos.md`, seção "Achado principal".

## Retrato histórico das campanhas de setembro — não é o estado atual da Etapa 2

Os números e estados de validação desta seção foram registrados em setembro de 2026. Eles descrevem
o plano antigo de validação por host e não substituem a auditoria posterior da Etapa 1, dos jobs e da
cobertura por modelo em `docs/historico/AUDITORIA-CRUZADA-ETAPA1-GIT-HANDOVERS-2026-10-25.md`. A bateria técnica
B/M/D/K de Blaise/P100 e Draco3/K20m aparece em evidências posteriores; isso não equivale a campanha
formal dimensionada. A cobertura física dos nove modelos está identificada; o rótulo genérico de runtime em uma coleta do Sirius não cria um décimo modelo.

Confirmado também: `gpu:p100` aparece em **uma única linha** das 32 — a do `blaise`. Não existe nenhum
outro node em nenhuma outra partição do PCAD com Tesla P100, então não há atalho possível para essa
pendência: fechar o inventário depende especificamente do `blaise` ficar livre, não de "qualquer node com
P100 livre em algum lugar". **Atualização (2026-09-08)**: o nó já liberou e o piloto (N=10, job 819682)
já foi concluído com sucesso, com N=40 decidido a partir do CoV real observado — ver `docs/historico/metricas.md`.
Falta só a campanha de validação em si.

**Conclusão registrada em setembro (histórica e supersedida para o estado atual)**: naquele retrato, oito
dos nove modelos então inventariados tinham campanha chamada de validação executada, e a extensão do
P100 em `blaise` era descrita como pendente. A auditoria da Etapa 2 encontrou depois uma bateria técnica
B/M/D/K para P100 (N=10) e para K20m (N=10 em `shared`). Ela ainda exige dimensionamento formal e protocolo
uniforme. A identificação de Sirius como RX 7900 XT está confirmada na Etapa 1 e na tabela completa; portanto, não se deve reutilizar a frase abaixo sobre o “único
pendente” como conclusão vigente.

## Classificação-resumo

- **NVIDIA, consumer/workstation** (já com campanha de validação n=30 concluída — ver
  `analysis/resultados-comparativos.md`): `beagle`, `cidia`, `tupi` (`tupi3` usado), `poti` (`poti2`
  usado), `grace` (`grace1` usado). `saude` é a mesma classe (GTX 1080 Ti) mas ainda sem campanha
  de validação própria.
- **NVIDIA, datacenter "Tesla"** — duas máquinas com **campanha de validação concluída** (2026-09-07):
  `hype5` (Tesla K80, job 819665, N=50, 1000 medições, todas `operation_status=OK`, 20/20 condições
  dentro da meta de precisão de 5%) e `draco1` (Tesla K20m, a geração mais antiga do cluster — partição
  `shared`, job 819680, N=60, 1200 medições, todas `operation_status=OK`, 20/20 condições dentro da
  meta) — ver `analysis/resultados-comparativos.md`. `blaise` (Tesla P100, a opção mais forte
  tecnicamente) já tem piloto concluído (N=10, job 819682, N=40 decidido — ver `docs/historico/metricas.md`);
  falta a campanha de validação em si — única extensão ainda pendente no inventário.
- **AMD/ROCm** — `lunaris` (2 GPUs): **campanha de validação concluída** (job 819647, N=50, 1000 medições,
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
