# Desenho experimental

## Objeto e operações

O objeto de estudo é a transferência entre RAM e GPURAM.

As operações medidas são:

```text
H2D: RAM -> memória da GPU
D2H: memória da GPU -> RAM
```

**H2D é o objeto do tema e a análise principal**, por ser a direção
explicitamente mencionada no tema aprovado (“Measure the cost of
transferring data from RAM to GPURAM”). D2H é coletada sob o mesmo
protocolo, a mesma grade de tamanhos e o mesmo $N_p$, mas como
**caracterização complementar** — direção não é tratada como dimensão
científica co-principal da pergunta de pesquisa.

## Campanha piloto

A campanha piloto inicial utilizou uma NVIDIA GeForce RTX 3060 (VM Sisyphus) e,
em seguida, uma NVIDIA GeForce RTX 4070 no nó `poti4` do PCAD (job 819536),
sempre com memória host pinned/page-locked.

Os parâmetros do piloto serviram para validar:

- o instrumento;
- a automação;
- a coleta de proveniência;
- o comportamento básico das medições;
- o cálculo do coeficiente de variação usado para justificar o `n` da campanha
  de validação (ver `docs/metricas.md`).

Eles não constituíram o desenho definitivo da campanha de validação — esse desenho
está registrado nas seções abaixo e já foi executado (ver "Estado" ao final
deste documento).

## Tamanhos do piloto

```text
1024
4096
16384
65536
262144
1048576
4194304
16777216
67108864
268435456
```

A grade candidata segue progressão geométrica de fator 4, cobrindo de 1 KiB a
256 MiB. Ela investiga várias ordens de grandeza: tamanhos pequenos, nos quais
overheads podem dominar o tempo observado, e tamanhos maiores, nos quais o
throughput pode se aproximar de um regime sustentado.

Essa grade é uma escolha de projeto para amostrar a curva de desempenho; não
deve ser interpretada como prova de limiares universais. Estes são os níveis
efetivamente usados nas campanhas de validação executadas (ver "Estado" ao final).

## Repetições e aquecimento

A campanha de validação usa **5** aquecimentos por tamanho e direção e seed
**22301**, em todas as máquinas. O número de repetições **não é mais um valor
único fixo para todo o projeto**: é decidido por máquina/arquitetura, a partir
de um procedimento uniforme de duas etapas (piloto curto → projeção; campanha
de validação → verificação da precisão real atingida), detalhado em
`docs/metricas.md`, seção "Número de repetições". Valores decididos até o
momento: **N=30** para as 5 máquinas NVIDIA "consumer" já medidas, **N=50**
para a campanha de validação AMD (`lunaris`) e para `hype5` (Tesla K80), **N=60**
para `draco1` (Tesla K20m).

Essa mudança (2026-09-07) corrige uma limitação da versão anterior deste
desenho: o N=30 usado nas 5 campanhas NVIDIA foi decidido a partir da projeção
de um único piloto (`poti4`) e presumido como suficiente para qualquer
máquina, com uma "margem de segurança" única. A verificação retroativa da
precisão real atingida (não apenas projetada) mostrou que essa margem **não**
se sustentava para os dados reais do `cidia` (7 de 20 condições abaixo da meta
de 5% de precisão) — ver `docs/metricas.md` para a tabela completa e a
correção metodológica.

Valores usados em testes e pilotos são identificados explicitamente como tais
nos próprios diretórios de campanha (`campaigns/piloto-*`, `campaigns/teste-*`)
e não são combinados com os dados da campanha de validação em nenhuma análise.

## Ordem de execução

A seed é registrada em cada campanha (`manifest.json` e `command.txt`).

Na campanha piloto original (RTX 3060 / Sisyphus), a ordem dos níveis de
tamanho foi randomizada uma vez e todas as repetições de cada tamanho foram
executadas antes do próximo nível. Essa limitação foi considerada ao
interpretar aquele piloto e **corrigida** antes da campanha de validação.

Na campanha de validação, cada repetição percorre os níveis de tamanho em uma ordem
determinística randomizada a partir da seed (implementado em
`benchmark/gpu_transfer_benchmark.cu`, replicado identicamente em
`benchmark/gpu_transfer_benchmark_hip.cpp`). Assim, observações de cada
tamanho ficam distribuídas ao longo da campanha.

Para cada tamanho, a direção executada primeiro alterna entre repetições:

```text
repetição ímpar: H2D -> D2H
repetição par:   D2H -> H2D
```

A alternância reduz a associação sistemática entre direção e posição dentro da
repetição.

## Comparações entre plataformas

A unidade de comparação é a campanha completa.

Devem ser registradas, quando observáveis:

- GPU;
- fabricante;
- driver;
- runtime/toolkit;
- CPU;
- memória;
- NUMA;
- virtualização;
- geração PCIe observada;
- largura PCIe observada;
- contexto do escalonador.

Fabricante, GPU e largura PCIe não serão tratados como fatores causais
independentes quando outras características da plataforma também variarem.

Diferenças entre campanhas serão interpretadas como diferenças entre
configurações observadas, salvo quando houver desenho experimental que isole
explicitamente um fator.

## Estado da execução (atualizado 2026-09-07)

**Nota de escopo:** tudo listado nesta seção é trabalho de validação do
instrumento e da metodologia (piloto e campanhas de validação/dimensionamento
de $N$), preparatório para a campanha formal da Etapa 2 — não é a campanha
formal em si, e os dados abaixo não são apresentados como resultado final de
tese.

Executadas e analisadas: campanhas de validação (N=30) em 5 máquinas NVIDIA do PCAD
— `beagle` (GTX 1080 Ti, Gen2 x8), `poti2` (RTX 4070, Gen4 x16), `cidia`
(RTX 2080 Ti, Gen3 x16), `tupi3` (RTX 4090, Gen4 x16) e `grace1` (L40S,
Gen4 x16, CPU ARM Grace). Ver `analysis/resultados-comparativos.md` para a
comparação completa, incluindo a validação do throughput medido contra a banda
teórica de cada configuração PCIe e uma observação não totalmente explicada no
`cidia` (eficiência de pico abaixo do esperado, e a única máquina cuja
precisão real não atinge a meta de 5% em 7 das 20 condições — ver
`docs/metricas.md`), registrada como limitação em aberto em vez de atribuída
a uma causa não verificada.

Inventário completo de GPUs por partição do PCAD (NVIDIA "consumer", NVIDIA
"Tesla" e AMD) em `docs/inventario-maquinas.md`.

AMD/ROCm: implementado (mesmo protocolo, via
`benchmark/gpu_transfer_benchmark_hip.cpp`, detectado automaticamente pelo job
Slurm sem intervenção manual — ver `docs/objeto-e-escopo.md`), **validado em
hardware real** via smoke test em `lunaris` (job 819607) e **campanha de validação
concluída** (job 819647, N=50, 1000 medições, todas `operation_status=OK`;
19/20 condições atingem a meta de precisão de 5% — ver `docs/metricas.md` e
`analysis/resultados-comparativos.md`). Maior eficiência de PCIe de pico
observada entre as 8 máquinas medidas (~87%).

Nós de classe "Tesla" (NVIDIA datacenter — `blaise`, `hype5`, `draco1-7`, ver
`docs/inventario-maquinas.md`): duas máquinas com **campanha de validação
concluída** (2026-09-07) — `hype5` (Tesla K80, job 819665, N=50, 1000
medições, todas `operation_status=OK`, 20/20 condições dentro da meta de
precisão de 5%) e `draco1` (Tesla K20m, job 819680, N=60, 1200 medições,
todas `operation_status=OK`, 20/20 condições dentro da meta) — ver
`docs/metricas.md` e `analysis/resultados-comparativos.md`. A terceira,
`blaise` (Tesla P100), já tem piloto real concluído (N=10, job 819682, pior
caso CoV=11,85%, N=40 decidido — ver `docs/metricas.md`); a campanha de
validação com N=40 ainda não foi executada — única extensão ainda pendente
no momento.
