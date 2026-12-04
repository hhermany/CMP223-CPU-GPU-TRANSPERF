# Texto integral dos artefatos da Etapa 1


Transcrição automática para consulta; a paginação visual e as figuras permanecem nos originais.


## PDF — página 1


Medição Experimental do Custo de Transferência de Dados
entre RAM e GPURAM
HENRIQUE HERMANY, Universidade Federal do Rio Grande do Sul (UFRGS), Brasil
Este trabalho propõe medir o custo de transferir dados entre a memória principal (RAM) e a memória de
GPUs discretas (GPURAM) em plataformas reais do PCAD. O objeto principal é a transferência host-to-device
(H2D). Um microbenchmark próprio mede cópias bloqueantes CUDA/HIP sem kernels na janela cronometrada.
O desenho fatorial controla quatro fatores: tamanho total do buffer, modo da memória host (pageable ou
pinned), direção (H2D ou D2H) e granularidade da transferência, definida pelo número de chamadas usadas
para mover o mesmo volume total. O custo é representado pelo tempo e pelo throughput efetivo; a capacidade
PCIe nominal e o enlace observado são referências para interpretar a taxa obtida, sem serem tratados como
fatores causalmente isolados. As condições são randomizadas com seed registrada e o número de replicações
da campanha formal será dimensionado por plataforma a partir de novo piloto do desenho completo, para uma
meta comum de precisão relativa de 5% com 95% de confiança. Parâmetros do ambiente que possam afetar a
medição são controlados quando possível e, caso contrário, registrados como características observadas ou
limitações.
CCS Concepts: • Computer systems organization→ Heterogeneous (hybrid) systems.
Additional Key Words and Phrases: GPU, PCI Express, transferência de memória, H2D, D2H, throughput,
medição de desempenho
1 Problema, objetivo e limites do sistema
GPUs discretas mantêm memória própria. Assim, dados residentes na RAM precisam atravessar o
caminho host–dispositivo para chegar à GPURAM. Essa movimentação tem custo mensurável, e
a taxa obtida por uma operação de cópia não é determinada apenas pela capacidade nominal do
enlace PCIe [2, 5, 15].
Problema: a capacidade nominal do enlace PCIe não determina o custo efetivamente observado
de uma transferência RAM→GPURAM. Nas plataformas do PCAD, é necessário medir como o
tempo e o throughput efetivo de H2D variam com o volume transferido e com condições do próprio
mecanismo de transferência.
Objetivo: medir e caracterizar, por microbenchmark, o tempo e o throughput efetivo de transfe-
rências H2D, variando sistematicamente tamanho do buffer, modo da memória host e granularidade
das cópias. A direção inversa (D2H) será medida no mesmo desenho para quantificar assimetrias
do caminho. As plataformas GPU/PCIe disponíveis serão comparadas como sistemas completos,
usando capacidade nominal e estado observado do enlace para contextualizar os resultados.
A pergunta de pesquisa é:
Como o custo da transferência RAM→GPURAM varia com o tamanho do
buffer, o modo da memória host e a granularidade das cópias nas plataformas
do PCAD, e como esse comportamento se compara à direção inversa?
Neste trabalho, custo significa o tempo observado da transferência e o throughput efetivo derivado
desse tempo. O sistema medido começa com buffers já alocados, inclui exclusivamente as chamadas
bloqueantes necessárias para transferir o volume total definido por𝐵 e termina quando a última
chamada retorna. Alocação, inicialização, aquecimento, validação e kernels computacionais ficam
fora da janela cronometrada. Portanto, o objeto é o serviço de transferência entre RAM e GPURAM,
com H2D como foco principal, e não o desempenho fim a fim de uma aplicação.
Author’s Contact Information: Henrique Hermany, Universidade Federal do Rio Grande do Sul (UFRGS), Porto Alegre, RS,
Brasil, henrique.hermany@ufrgs.br.

## PDF — página 2


2 Hermany
O protocolo classifica cada tentativa como concluída corretamente, concluída com erro detectável
de integridade ou não concluída. Essa classificação define quais observações podem alimentar as
métricas de desempenho, conforme a Seção 5.
2 Técnica e instrumento de medição
A técnica escolhida é medição em sistema real . O objeto existe, pode ser instrumentado e a
pergunta trata do custo efetivamente observado da transferência RAM→GPURAM; a medição
direta é, portanto, adequada ao problema [8].
O instrumento é um microbenchmark próprio que transfere um volume total conhecido𝐵 por
chamadas bloqueantes CUDA ou HIP. A simplicidade do instrumento é deliberada: computação,
alocação, inicialização, aquecimento e validação permanecem fora da janela cronometrada. A faixa
de 1 KiB a 256 MiB cobre várias ordens de grandeza, permitindo observar a transição entre regiões
dominadas por overhead e por transferência sustentada [5, 15, 22].
O modo da memória host é controlado pelo benchmark. Em NVIDIA, o nível pinned usa
cudaMallocHost e o nível pageable usa alocação convencional; no dispositivo usa-se cudaMalloc.
Em AMD, os correspondentes são hipHostMalloc, alocação convencional e hipMalloc. As cópias
usam cudaMemcpy ou hipMemcpy, com direção selecionada explicitamente pelo protocolo [2, 15, 18].
A granularidade𝐾 controla quantas chamadas são usadas para mover o mesmo volume total𝐵:
cada condição executa𝐾 cópias de aproximadamente𝐵/𝐾 bytes, preservando𝐵 constante. Esse fator
permite quantificar o custo fixo acumulado por chamada, coerente com modelos de transferência
que separam latência/overhead de custo proporcional ao volume [6, 22]. Antes da janela medida
o dispositivo é sincronizado; o campo elapsed_ms representa o tempo de parede observado pela
thread host para completar as𝐾 chamadas da condição.
Smoke tests, pilotos e campanhas de validação verificam o instrumento, a observabilidade da
plataforma e a variabilidade necessária ao dimensionamento das replicações; não constituem
resultados da campanha principal.
3 Plataformas experimentais
Os experimentos serão executados no PCAD, infraestrutura computacional do GPPD/UFRGS [4].
A comparação entre diferentes placas e fabricantes faz parte do escopo do estudo. A Tabela 1
separa a interface nominal documentada da GPU do enlace efetivamente observado nas verificações
preliminares. Essa distinção permite confrontar a capacidade de referência com a configuração
realmente disponível à cópia.
Tabela 1. Plataformas GPU e PCIe no escopo.
Host/partição GPU Backend Interface nominal Enlace observado
beagle GeForce GTX 1080 Ti CUDA Gen3 x16 [13] Gen2 x8
saude GeForce GTX 1080 Ti CUDA Gen3 x16 [13] Gen3 x16
cidia GeForce RTX 2080 Ti CUDA Gen3 x16 [14] Gen3 x16
poti GeForce RTX 4070 CUDA Gen4 x16 [20] Gen4 x16
tupi GeForce RTX 4090 CUDA Gen4 x16 [19] Gen4 x16
grace NVIDIA L40S CUDA Gen4 x16 [16] Gen4 x16
lunaris Radeon RX 7900 XT HIP Gen4 x16 [21] Gen4 x16
sirius Radeon RX 7900 XT HIP Gen4 x16 [21] Gen4 x16
hype5 Tesla K80 CUDA Gen3 x16 [10] Gen3 x16
draco Tesla K20m CUDA Gen2 x16 [9] Gen2 x16
blaise Tesla P100-SXM2-16GB CUDA PCIe x16 (SXM2) [11] Gen3 x16

## PDF — página 3


Medição Experimental do Custo de Transferência de Dados entre RAM e GPURAM 3
As características da memória das GPUs são registradas para caracterizar as plataformas e auxiliar
na interpretação dos resultados. Como variam junto com outras propriedades da máquina, não são
tratadas isoladamente como fatores experimentais.
Tabela 2. Subsistema de memória das GPUs.
GPU Memória Capacidade BW nominal
GeForce GTX 1080 Ti GDDR5X 11 GB 484 GB/s [13]
GeForce RTX 2080 Ti GDDR6 11 GB 616 GB/s [14]
GeForce RTX 4070 GDDR6X 12 GB 504 GB/s [20]
GeForce RTX 4090 GDDR6X 24 GB 1008 GB/s [19]
NVIDIA L40S GDDR6 ECC 48 GB 864 GB/s [16]
Radeon RX 7900 XT GDDR6 20 GB 800 GB/s [21]
Tesla K80 GDDR5 24 GB (2 ×12) 480 GB/s agreg. [10]
Tesla K20m GDDR5 5 GB 208 GB/s [9]
Tesla P100-SXM2-16GB HBM2 16 GB 732 GB/s [12]
O par beagle/saude é particularmente útil para caracterização: ambos utilizam GTX 1080 Ti,
porém foram observados com enlaces distintos (Gen2 x8 e Gen3 x16, respectivamente). Isso permite
uma comparação suplementar mantendo o modelo da GPU constante; como os hosts também
diferem em outras características, o contraste não será interpretado como efeito causal isolado de
geração ou largura PCIe.
As plataformas diferem também em CPU, memória, software e topologia. Por isso, modelo da
GPU, geração/largura PCIe e demais características da máquina são metadados de plataforma
usados na interpretação, não fatores primários manipulados. Na campanha principal, o estado do
enlace será associado ao PCI Bus ID reportado pelo benchmark e preservado junto à execução.
4 Fatores e desenho experimental
O desenho distingue fatores primários, deliberadamente manipulados para quantificar seus efeitos,
das características da plataforma e demais parâmetros que são controlados ou registrados [8]. A
Tabela 3 resume os quatro fatores primários.
Tabela 3. Fatores primários e níveis do desenho experimental.
Fator Níveis Papel experimental
Tamanho total𝐵 1 KiB, 4 KiB, 16 KiB, 64 KiB, 256 KiB, 1 MiB, 4 MiB, 16 MiB, 64 MiB,
256 MiB
volume total transferido
Memória host𝑀 pageable; pinned/page-locked caminho de memória do
host
Direção𝐷 H2D; D2H sentido da transferência
Granularidade𝐾 1; 4; 16; 64 chamadas fragmentação de 𝐵 em𝐾
cópias
Com𝑁𝐵 = 10,𝑁𝑀 = 2,𝑁𝐷 = 2 e𝑁𝐾 = 4, o fatorial completo contém
𝐶 =𝑁𝐵𝑁𝑀𝑁𝐷𝑁𝐾 = 160 (1)
condições por plataforma em cada replicação. Cada condição corresponde a uma combinação única
(𝐵,𝑀,𝐷,𝐾 ) e produz uma observação de uma única direção. A plataforma não integra esse produto:
cada máquina recebe o mesmo desenho e é comparada como sistema completo.
A ordem das 160 condições é pseudoaleatorizada em cada replicação com seed registrada. Assim,
direção, tamanho, modo de memória e granularidade são randomizados conjuntamente, reduzindo

## PDF — página 4


4 Hermany
associação sistemática entre um nível e a posição temporal da execução. Cinco aquecimentos por
condição são descartados antes da medição.
O desenho fatorial permite estimar efeitos principais e interações, isto é, situações em que o
efeito de um fator depende do nível de outro. A análise priorizará𝑀×𝐾,𝐵×𝐾,𝐵×𝑀 e𝐵×𝐷 por
sua relação direta com overhead de chamada, regime de tamanho, memória host e assimetria de
direção.𝐵 e𝐾 serão tratados como quantitativos e𝑀 e𝐷 como qualitativos; interações adicionais
poderão ser descritas exploratoriamente sem ampliar o conjunto de fatores.
4.1 Replicação e dimensionamento amostral
Os valores de replicação obtidos em pilotos do desenho anterior não serão reutilizados. Um novo
piloto com o fatorial𝐵×𝑀×𝐷×𝐾, inicialmente com dez observações por condição, será executado
em cada plataforma antes da campanha formal. Para cada condição𝑐, o piloto fornece ¯𝑥𝑐 e desvio-
padrão amostral𝑠𝑐. Para 95% de confiança e meta de erro relativo𝑒 = 5%, projeta-se
𝑛𝑐,proj =
&𝑡0.975;𝑛0−1𝑠𝑐
𝑒 ¯𝑥𝑐
2’
. (2)
O número de replicações da plataforma será fixado antes da campanha formal de forma con-
servadora a partir das condições relevantes, sem parada opcional durante a coleta [ 3, 7]. Até a
conclusão desse piloto, a campanha formal permanece sem valor de replicação autorizado. Para
uma plataforma com𝑛𝑝 replicações fixadas, o total planejado é 160𝑛𝑝 observações válidas.
As replicações dentro de uma mesma alocação não serão automaticamente tratadas como obser-
vações independentes no sentido estatístico forte. A ordem efetiva de cada condição será preservada
para permitir verificar deriva temporal e dependência serial antes da inferência. Após a campanha,
a precisão de cada condição será verificada pela meia-largura relativa do IC95%:
ℎ95,% = 100
𝑡0.975;𝑛𝑝−1𝑠
√𝑛𝑝 ¯𝑥 . (3)
5 Métricas, resultados do serviço e cálculo
A seleção das métricas começa pelo resultado do serviço. Para cada tentativa, a cópia pode con-
cluir corretamente, concluir de forma incorreta ou não concluir. A Tabela 4 define o tratamento
operacional; somente transferências válidas entram nas métricas de desempenho [8].
Tabela 4. Resultados possíveis do serviço de transferência e tratamento na análise.
Resultado Critério operacional Tratamento
Concluído corretamente (done
correctly)
chamada retorna sucesso; em D2H, verificação
de integridade é PASS
entra em𝑇 e𝐵𝑊
Concluído incorretamente (done
incorrectly)
cópia retorna, mas a verificação D2H detecta
conteúdo incorreto
excluído das métricas de velocidade e
contabilizado como erro
Não concluído (cannot do) erro de alocação, runtime/cópia ou abortamento
do benchmark
excluído das métricas de velocidade e
contabilizado como falha
A integridade é verificada fora da janela cronometrada. Em D2H, o conteúdo retornado é com-
parado diretamente. Após H2D, o benchmark realiza uma cópia de verificação de volta ao host,
também fora da janela medida; eventual falha invalida a execução.
Para transferências válidas, o tempo é uma métrica de responsividade (LB, Lower is Better ) e o
throughput uma métrica de produtividade (HB, Higher is Better ). A Tabela 5 separa as métricas
principais H2D das correspondentes medidas complementares D2H.

## PDF — página 5


Medição Experimental do Custo de Transferência de Dados entre RAM e GPURAM 5
Tabela 5. Métricas de desempenho.
Métrica Classe Util. Escopo Obtenção
𝑇H2D Responsividade LB principal tempo RAM →GPURAM; ms
𝐵𝑊H2D Produtividade HB principal Eq. 4; GB/s
𝜂link,H2D Eficiência HB principal Eq. 6; %
𝑇D2H Responsividade LB complementar tempo GPURAM →RAM; ms
𝐵𝑊D2H Produtividade HB complementar Eq. 4; GB/s
Para uma condição que transfere o volume total𝐵 em𝑇𝑑(𝐵,𝑀,𝐾) segundos, somando o tempo
das𝐾 chamadas bloqueantes, com𝑑∈{ H2D, D2H}, o throughput efetivo é
𝐵𝑊𝑑(𝐵,𝑀,𝐾) = 𝐵
𝑇𝑑(𝐵,𝑀,𝐾)× 10−9 [GB/s]. (4)
O throughput efetivo caracteriza a taxa observada entre RAM e GPURAM no caminho da
plataforma. A capacidade PCIe é usada como referência, sem ser confundida com a taxa obtida pela
operação. Para𝐿 lanes, taxa de sinalização𝑅 e eficiência de codificação𝜂enc,
𝐵𝑊PCIe,ref = 𝑅𝐿𝜂 enc
8 . (5)
Em Gen2,𝜂enc = 8/10; em Gen3 e Gen4, 𝜂enc = 128/130 [17]. A análise usará geração e largura
observadas na GPU efetivamente utilizada quando disponíveis.
Como indicador contextual, será calculada
𝜂link,𝑑(𝐵,𝑀,𝐾) = 100𝐵𝑊𝑑(𝐵,𝑀,𝐾)
𝐵𝑊PCIe,ref
. (6)
Esse indicador não isola o barramento PCIe: memória host, runtime, controladores e topologia
continuam fazendo parte do caminho observado.
A média será acompanhada de𝑠, coeficiente de variação𝐶𝑉 = 100𝑠/¯𝑥 e da precisão do IC95% dada
pela Eq. 3. Esses descritores avaliam estabilidade e precisão; não são novas metas de desempenho.
6 Parâmetros que podem afetar a medição
A lista de parâmetros relevantes é mais ampla que a lista de fatores. O objetivo é impedir que
variáveis do ambiente sejam confundidas com os efeitos de 𝐵,𝑀,𝐷 e𝐾 [8]. No PCAD, vários
parâmetros do sistema não podem ser modificados pelo usuário; por isso, a regra é controlar quando
o protocolo permite, observar quando a infraestrutura expõe a informação e declarar limitação
quando não há observabilidade suficiente.
Tabela 6. Parâmetros de entrada e de sistema relevantes ao caminho H2D/D2H.
Tipo Parâmetro Tratamento Registro/razão
Entrada 𝐵,𝑀,𝐷,𝐾 fatores primários níveis da Tab. 3
Entrada ordem; seed; warm-up controlados ordem conjunta randomizada; seed
registrada; 5 aquecimentos
Sistema plataforma/GPU/backend observado/comparado modelo, UUID/Bus ID, CUDA/HIP
Sistema PCIe gen./largura observado nominal + estado negociado da GPU
usada
Sistema CPU, SMT, NUMA observado lscpu/numactl; afinidade concedida pelo
Slurm
Sistema GPU térmica/energia observado se exposto P-state, temperatura, clocks/potência
Sistema driver/runtime/toolchain observado versões preservadas
Sistema memória/swap do host observado contexto de pressão de memória
Sistema topologia
física/ASPM/concorrência externa
limitação se invisível não inferidos sem observabilidade
administrativa

## PDF — página 6


6 Hermany
NUMA pode alterar o caminho entre memória host e GPU, porém o benchmark não força política
NUMA no PCAD; topologia e afinidade concedida pelo Slurm são registradas quando visíveis [1, 2].
CPU/SMT podem contribuir para o overhead host-side, sobretudo em cópias curtas, e por isso
são caracterizados, não manipulados. Estado térmico/energético da GPU, driver/runtime e pressão
de memória seguem a mesma regra. Os jobs formais solicitam exclusividade de nó para reduzir
interferência externa.
PCIe recebe atenção direta: geração e largura nominais servem apenas como referência, enquanto
o estado negociado é associado ao PCI Bus ID reportado pelo benchmark. Tipo/capacidade/largura de
banda da VRAM e características computacionais da GPU (clocks, núcleos e capacidade aritmética)
caracterizam as plataformas, mas não são fatores do desenho: não há kernel computacional na janela
medida e essas propriedades não são manipuladas independentemente do modelo de GPU. Quando
uma propriedade não puder ser observada sem privilégios administrativos, ela será declarada como
limitação, nunca inferida.
7 Ambiente, proveniência e reprodutibilidade
A reprodutibilidade será tratada como uma cadeia de evidências: cada observação deve poder ser
ligada à condição experimental, ao código, ao ambiente e aos dados que a produziram. A Tabela 7
resume os mecanismos já usados no projeto e a evidência preservada.
Tabela 7. Mecanismos de reprodutibilidade.
Camada Mecanismo Evidência preservada
Desenho Git + configuração fatores, níveis, seed, 𝑁𝑝 , warm-up e regras de validade
Execução Slurm + scripts nó/GPU, exclusividade, comando, timestamps, status e logs
Ambiente Guix + inventário manifesto/canais; OS/kernel, driver, CUDA/ROCm e
compiladores
Dados campanha + checksums CSV bruto, manifesto e integridade dos arquivos
Workflow/análise Snakemake + scripts bruto → derivados→ tabelas/figuras
O Slurm fornece a alocação do nó e da GPU; os jobs da campanha principal solicitam exclusividade
do nó. CUDA/ROCm, driver e compiladores de GPU pertencem ao ambiente do nó. O Guix declara
ferramentas de usuário e preserva manifesto/canais quando aplicável, sem substituir o toolchain
nativo da GPU. O Snakemake 7.7.0, validado dentro de uma alocação Slurm via Guix, orquestra
as dependências do workflow sem reimplementar a lógica dos scripts. Cada campanha registra,
quando observável, OS/kernel, identidade da GPU, PCIe, driver, runtime, compiladores, Python,
contexto Slurm e revisão Git. O manifesto preserva parâmetros, seed, comandos e status; checksums
verificam a integridade dos artefatos.
Dados brutos permanecem imutáveis. Limpeza, agregação, estatística, tabelas e figuras são
regeneradas por código versionado, mantendo a cadeia pergunta→ protocolo→ observação→
análise→ evidência apresentada. Falhas e exclusões permanecem registradas segundo as regras
definidas no protocolo.
8 Escopo da proposta e uso de IA
Esta entrega corresponde à Etapa 1. Ela define o objeto, a técnica de medição, os fatores, as métricas,
o dimensionamento de repetições e os controles possíveis. Não apresenta resultados da campanha
principal. Preflights, pilotos e campanhas de validação são usados apenas para validar o instrumento,
caracterizar o ambiente e fixar o protocolo da campanha principal.

## PDF — página 7


Medição Experimental do Custo de Transferência de Dados entre RAM e GPURAM 7
O escopo é deliberadamente restrito ao custo de mover dados entre RAM e GPURAM. H2D é o
objeto principal; D2H é complementar. O estudo não mede tempo de kernel, speedup CPU–GPU ou
desempenho fim a fim de uma aplicação. A comparação entre placas, fabricantes e configurações
PCIe segue o mesmo microbenchmark e não atribui causalidade isolada quando outras características
da plataforma variam simultaneamente.
ChatGPT, Claude Code e Perplexity foram utilizados de forma passo a passo, como apoio ao
planejamento, revisão de texto, desenvolvimento de scripts e auditoria documental. Foram forneci-
dos aos agentes trechos de código, documentação, referências e saídas de comandos necessárias às
tarefas. Sugestões são incorporadas somente após revisão humana e, quando aplicável, validação
por compilação, execução, logs ou dados reais; o registro detalhado de uso permanece no repositório.
As decisões científicas, a execução das campanhas e a interpretação dos resultados permanecem
sob responsabilidade do autor.
Referências
[1] Advanced Micro Devices, Inc. 2024. AMD GPUOpen: Affinity, Placement, and Order. https://gpuopen.com/learn/amd-lab-notes/amd-
lab-notes-affinity-affinity_part1/. Acessado em 2026-09-08.
[2] Advanced Micro Devices, Inc. 2026. HIP Documentation: Host Memory. https://rocm.docs.amd.com/projects/HIP/en/latest/how-
to/hip_runtime_api/memory_management/host_memory.html. Acessado em 2026-09-08.
[3] Andy Georges, Dries Buytaert, and Lieven Eeckhout. 2007. Statistically Rigorous Java Performance Evaluation. In Proceedings of
OOPSLA. doi:10.1145/1297027.1297033
[4] Grupo de Processamento Paralelo e Distribuído, UFRGS. 2026. Infraestrutura de Computação do GPPD/PCAD. https://gppd-hpc.inf.
ufrgs.br/#orga971cf5. Acessado em 2026-09-10.
[5] Mark Harris. 2012. How to Optimize Data Transfers in CUDA C/C++. https://developer.nvidia.com/blog/how-optimize-data-transfers-
cuda-cc/. Acessado em 2026-09-08.
[6] Roger W. Hockney. 1994. The Communication Challenge for MPP: Intel Paragon and Meiko CS-2. Parallel Comput. 20, 3 (1994), 389–398.
doi:10.1016/S0167-8191(06)80021-9
[7] Torsten Hoefler and Roberto Belli. 2015. Scientific Benchmarking of Parallel Computing Systems: Twelve Ways to Tell the Masses When
Reporting Performance Results. In Proceedings of the International Conference for High Performance Computing, Networking, Storage and
Analysis. doi:10.1145/2807591.2807644
[8] Raj Jain. 1991. The Art of Computer Systems Performance Analysis: Techniques for Experimental Design, Measurement, Simulation, and
Modeling. Wiley.
[9] NVIDIA Corporation. 2012. Tesla K20 GPU Active Accelerator Board Specification. https://www.nvidia.com/content/PDF/kepler/tesla-
k20-active-bd-06499-001-v03.pdf. PCI Express Gen2 x16; acessado em 2026-09-08.
[10] NVIDIA Corporation. 2015. Tesla K80 GPU Accelerator Board Specification. https://www.nvidia.com/content/dam/en-zz/Solutions/Data-
Center/tesla-product-literature/Tesla-K80-BoardSpec-07317-001-v05.pdf. PCI Express Gen3 x16; acessado em 2026-09-08.
[11] NVIDIA Corporation. 2016. Tesla P100 GPU Accelerator. https://www.nvidia.com/en-us/data-center/tesla-p100/. A variante para
servidores otimizados para NVLink usa SXM2 e a documentação informa interconexão PCIe x16; acessado em 2026-09-08.
[12] NVIDIA Corporation. 2016. NVIDIA Tesla P100 GPU Accelerator Data Sheet. https://www.nvidia.com/content/dam/en-zz/Solutions/
Data-Center/tesla-p100/pdf/nvidia-tesla-p100-datasheet.pdf. SXM2; 16 GB CoWoS HBM2; 732 GB/s; acessado em 2026-09-08.
[13] NVIDIA Corporation. 2017. GeForce GTX 1080 Ti User Guide. https://www.nvidia.com/content/geforce-gtx/gtx_1080_ti_user_guide.pdf.
PCI Express 3.0 x16; acessado em 2026-09-08.
[14] NVIDIA Corporation. 2018. GeForce RTX 2080 Ti User Guide. https://www.nvidia.com/content/geforce-gtx/GEFORCE_RTX_2080Ti_
User_Guide.pdf. PCI Express 3.0 x16; acessado em 2026-09-08.
[15] NVIDIA Corporation. 2026. CUDA C++ Best Practices Guide: Data Transfer Between Host and Device. https://docs.nvidia.com/cuda/cuda-
c-best-practices-guide/. Acessado em 2026-09-08.
[16] NVIDIA Corporation. 2026. NVIDIA L40S GPU Specifications. https://www.nvidia.com/en-us/data-center/l40s/. PCIe Gen4 x16: 64
GB/s bidirectional; acessado em 2026-09-08.
[17] PCI-SIG. 2026. PCI Express Base Specification. https://pcisig.com/specifications. Acessado em 2026-09-08.
[18] Carl Pearson, Abdul Dakkak, S. Hashash, Cheng Li, I-Hsin Chung, Jinjun Xiong, and Wen mei W. Hwu. 2019. Evaluating Characteristics
of CUDA Communication Primitives on High-Bandwidth Interconnects. In Proceedings of the 10th ACM/SPEC International Conference
on Performance Engineering. doi:10.1145/3297663.3310299
[19] PNY Technologies. 2022. GeForce RTX 4090 24GB VERTO: Product Specifications. https://www.pny.com/pny-geforce-rtx-4090-24gb-
verto-triple-fan-led. Bus Type: PCI-Express 4.0 x16; acessado em 2026-09-08.
[20] PNY Technologies. 2023. GeForce RTX 4070 12GB VERTO: Product Specifications. https://www.pny.com/geforce-rtx-4070-12gb-verto-
dual-fan. Bus Type: PCI-Express 4.0 x16; acessado em 2026-09-08.
[21] SAPPHIRE Technology. 2022. PULSE AMD Radeon RX 7900 XT 20G GDDR6. https://www.sapphiretech.com/en/consumer/pulse-
radeon-rx-7900-xt-20g-gddr6. Interface: PCI-Express 4.0 x16; acessado em 2026-09-08.
[22] Ben van Werkhoven, Jason Maassen, Frank J. Seinstra, and Henri E. Bal. 2014. Performance Models for CPU-GPU Data Transfers. In
2014 14th IEEE/ACM International Symposium on Cluster, Cloud and Grid Computing . 11–20. doi:10.1109/CCGrid.2014.16

## PPTX — ppt/slides/slide1.xml


PROPOSTA
Medição
 Experimental do
Custo
 de
Transferência
 de Dados entre RAM e GPURAM
CMP223 — Comp. Sys. Perf. Analysis · Etapa 1
Henrique Hermany · PPGC/UFRGS
Objeto
Transferência
 RAM → GPURAM
Custo
 da
transferência
 de dados entre
memória
 principal (RAM) e
memória
 de GPU
discretes

(GPURAM)
Etapa 1
Problema · objeto · fatores · métricas · DoE · controles · reprodutibilidade
Mediç
ões

experimenta
is

em

sistemas
 reais
 do
PCAD
(infraestrutura computacional do GPPD/UFRGS)

## PPTX — ppt/slides/slide2.xml


OBJETO E ESCOPO
Problema
,
objetivo
 e
pergunta
 de
pesquisa
CMP223 — Comp. Sys. Perf. Analysis · Etapa 1
Henrique Hermany · PPGC/UFRGS
Problema
GPUs discretas possuem memória própria. Para que a GPU utilize dados que estão na RAM, esses dados precisam ser transferidos para a memória da GPU através do caminho host–dispositivo.



A capacidade nominal do enlace PCIe não determina, sozinha, o custo efetivamente observado dessa transferência.
Objetivo
Pergunta de pesquisa
Medir e caracterizar o tempo e o throughput efetivo das transferências RAM → GPURAM (H2D), considerando:

a) tamanho total dos dados transferidos;
b) modo da memória do host:
pageable
 ou
pinned
;
c) granularidade: número de cópias usado para transferir o mesmo volume total.

d) a transferência inversa, GPURAM → RAM (D2H), também será medida para verificar se o custo muda conforme a direção da transferência.
Como o
custo
 da
transferência
 RAM→GPURAM varia com o
tamanho
 do buffer, o modo da
memória
 host e a
granularidade
 das
cópias

nas

plataformas
 do PCAD, e
como
 esse
comportamento
 se
compara
 à
direção

inversa
?

## PPTX — ppt/slides/slide3.xml


MEDIÇÃO
Sistema
medido
 e
instrumento
CMP223 — Comp. Sys. Perf. Analysis · Etapa 1
Henrique Hermany · PPGC/UFRGS
RAM
H2D
GPURAM
D2H
RAM
→
→
→
→
Microbenchmark

Transfere um volume total conhecido B entre RAM e GPURAM por chamadas bloqueantes CUDA ou HIP.
Como a
transferência
 é
realizada
O volume total
B
 é dividido em
K

chamadas (granularidade
) de aproximadamente
B/K bytes
.
CUDA
cudaMallocHost  (memória host pinned)
malloc  (memória host pageable)
cudaMalloc  (memória da GPU)
cudaMemcpy  (cópia host ↔ dispositivo)
HIP
hipHostMalloc
  (
memória
 host pinned)
malloc  (
memória
 host pageable)

hipMalloc
  (
memória
 da GPU)

hipMemcpy
  (
cópia
 host ↔
dispositivo
)
Janela cronometrada
Entra:
somente
 o tempo das
K

chamadas
 de
cópia
.
Fora da janela
Não

entram
:
alocação
 ·
inicialização
 · warm-up ·
validação
 · kernels
computacionais
O tempo
medido

representa
 o
serviço
 de
transferência
 entre RAM e GPURAM.

## PPTX — ppt/slides/slide4.xml


PCAD / GPPD-UFRGS
Plataformas

experimentais
CMP223 — Comp. Sys. Perf. Analysis · Etapa 1
Henrique Hermany · PPGC/UFRGS
Host
GPU
Backend
PCIe nominal
Enlace observado
beagle
GTX 1080 Ti
CUDA
Gen3 x16
Gen2 x8
saude
GTX 1080 Ti
CUDA
Gen3 x16
Gen3 x16
cidia
RTX 2080 Ti
CUDA
Gen3 x16
Gen3 x16
poti
RTX 4070
CUDA
Gen4 x16
Gen4 x16
tupi
RTX 4090
CUDA
Gen4 x16
Gen4 x16
grace
L40S
CUDA
Gen4 x16
Gen4 x16
lunaris
RX 7900 XT
HIP
Gen4 x16
Gen4 x16
sirius
RX 7900 XT
HIP
Gen4 x16
Gen4 x16
hype5
Tesla K80
CUDA
Gen3 x16
Gen3 x16
draco
Tesla K20m
CUDA
Gen2 x16
Gen2 x16
blaise
Tesla P100-SXM2
CUDA
PCIe x16 (SXM2)
Gen3 x16
beagle × saude
Ambos
utilizam
 o
mesmo

modelo
 de GPU (
GTX 1080 Ti
)
, mas
foram

observados

com enlaces PCIe
diferentes
.
Esse

contraste

será

analisado
 de forma
suplementar
,
sem

atribuir

eventuais

diferenças

apenas

ao
 enlace PCIe.
O
mesmo

desenho
 experimental
será

executado

em

cada

plataforma
.

## PPTX — ppt/slides/slide5.xml


DOE
Desenho

fatorial

completo
CMP223 — Comp. Sys. Perf. Analysis · Etapa 1
Henrique Hermany · PPGC/UFRGS
Fatores são as variáveis alteradas deliberadamente para medir seu efeito sobre o tempo e o throughput da transferência.
B
 —
tamanho
 total
transferido
10 níveis
1 KiB · 4 KiB · 16 KiB · 64 KiB · 256 KiB
1 MiB · 4 MiB · 16 MiB · 64 MiB · 256 MiB
O
que
 varia
: volume total
transferido
.
M
 —
memória
 do host
2 níveis
pageable · pinned/page-locked
O que varia: como a memória RAM usada na transferência é alocada.
D
 —
direção
2 níveis
H2D · D2H
O que varia: sentido da transferência.
K
 —
granularidade
4 níveis
1 · 4 · 16 · 64 chamadas
O que varia: em quantas cópias o mesmo volume total B é dividido.
Fatorial completo
10 × 2 × 2 × 4 = 160 combinações por plataforma
Cada
combinação
 de B, M, D e K define
uma

condição
 experimental.
O
mesmo
 conjunto de 160
condições
 é
executado

em

cada

plataforma
 do PCAD.

## PPTX — ppt/slides/slide6.xml


DOE
Randomização
,
interações
 e
replicação
CMP223 — Comp. Sys. Perf. Analysis · Etapa 1
Henrique Hermany · PPGC/UFRGS
1. Como uma replicação é executada
160 condições
ordem
pseudoaleatória
5 warm-ups
por condição
1 medição
por condição
→
→
→
A seed é registrada para reproduzir a ordem.
A ordem muda a cada replicação para reduzir viés temporal.
2. Por que usar um desenho fatorial?
Todas as combinações dos quatro fatores são testadas. Isso permite medir efeitos individuais e verificar interações.
Interação: o efeito de um fator depende do nível de outro.
Interações prioritárias
M × K  memória × granularidade
B × K  tamanho × granularidade
B × M  tamanho × memória
B × D  tamanho × direção
3. Quantas vezes repetir?
O número de replicações não será escolhido arbitrariamente.
1. Piloto
10 observações por condição e por plataforma.
2. Estimativa
a variabilidade do piloto determina a quantidade necessária.
3. Meta
IC 95% com erro relativo de até 5%.
4. Campanha formal
o número de replicações é fixado antes da coleta.
Sem parada opcional
A coleta não será encerrada porque os resultados “já parecem suficientes”.
A ordem temporal será preservada para verificar dependência entre medições.
As
repetições

não

serão

assumidas

independentes

automaticamente
.

## PPTX — ppt/slides/slide7.xml


MÉTRICAS
O
que

medimos
,
como

calculamos
 e
quando
 a
observação
 é
válida
CMP223 — Comp. Sys. Perf. Analysis · Etapa 1
Henrique Hermany · PPGC/UFRGS
Tₕ₂d
Responsividade · menor é melhor (LB)
Tempo RAM→GPURAM · ms
BWₕ₂d
Produtividade · maior é melhor (HB)
BW = B / T × 10⁻⁹  [GB/s]
ηlink,H2D
Indicador contextual · maior é melhor (HB)
100 × BW efetivo / BW PCIe,ref
Uso da capacidade de referência; não isola o PCIe.
T / BW D2H
Direção inversa · complementar
T e BW em D2H quantificam a assimetria do caminho.
Validade da observação
•
transferência válida + integridade PASS → entra em T e BW
•
erro de integridade → registrado; excluído das métricas de velocidade
•
falha/abortamento → registrado e contabilizado como falha
Precisão e estabilidade
média · desvio-padrão · CV · IC95%
Desvio-padrão, CV e IC95% descrevem estabilidade e precisão; não são métricas de desempenho.
Validação
 e
verificação
 de
integridade

ficam
 fora da
janela

cronometrada
.

## PPTX — ppt/slides/slide8.xml


CONTROLE EXPERIMENTAL
O que manipulamos, controlamos, observamos e não podemos afirmar
CMP223 — Comp. Sys. Perf. Analysis · Etapa 1
Henrique Hermany · PPGC/UFRGS
Fatores do desenho são manipulados; condições do ambiente são controladas quando possível e registradas quando observáveis.
Fatores manipulados
Fatores do desenho
•
B — tamanho
•
M — memória host
•
D — direção
•
K — granularidade
Controlados no protocolo
•
ordem pseudoaleatória + seed
•
5 warm-ups por condição
•
job com exclusividade de nó
Observamos e registramos
•
GPU / backend / Bus ID
•
PCIe nominal e negociado
•
CPU / SMT / NUMA
•
driver / runtime / toolchain
•
memória / swap
•
P-state / temperatura / clocks*
* quando disponíveis. Podem afetar a medição, mas não são fatores primários.
Declaramos como limitação
•
topologia física não visível
•
ASPM sem privilégio
•
concorrência externa não observável
•
política NUMA não forçada
O que não puder ser observado não será inferido.
Regra

metodológica
:
controlar

quando

possível
 ·
observar

quando

disponível
 ·
declarar

limitações
 ·
nunca

inferir
 o
que

não

foi

observado
.

## PPTX — ppt/slides/slide9.xml


PROVENIÊNCIA
Reprodutibilidade: da condição experimental à evidência
CMP223 — Comp. Sys. Perf. Analysis · Etapa 1
Henrique Hermany · PPGC/UFRGS
1. Desenho
Git + configuração
B, M, D, K · níveis · seed
Np · warm-ups · validade
→
2. Execução
Slurm + scripts
nó/GPU · exclusividade
comando · timestamps · logs
→
3. Ambiente
Guix + inventário
OS/kernel · driver/runtime
CUDA/ROCm · compiladores
→
4. Dados
campanha + checksums
CSV bruto · manifesto
status · integridade
→
5. Análise
Snakemake + scripts
bruto → derivados
estatística → tabelas/figuras
Princípios de auditoria
• dados brutos permanecem imutáveis
• derivados são reconstruídos por código versionado
• revisão Git, seed, parâmetros, comandos e status ficam no manifesto
• falhas e exclusões permanecem registradas
• nenhuma edição manual de tabelas ou figuras derivadas
Papel das ferramentas
Slurm aloca nó/GPU e reduz interferência; Guix declara ferramentas de usuário; Snakemake orquestra dependências. Driver/CUDA/ROCm permanecem nativos.
Transparência no uso de IA
ChatGPT · Claude Code · Perplexity:
apoio

em

planejamento
, scripts e auditoria.
Todo conteúdo utilizado é revisado e validado antes de ser incorporado ao trabalho.
Pergunta → protocolo → observação → análise → evidência apresentada
Objetivo: qualquer conclusão apresentada deve poder ser rastreada e reconstruída.

## PPTX — ppt/slides/slide10.xml


REFERÊNCIAS
Fundamentação essencial
CMP223 — Comp. Sys. Perf. Analysis · Etapa 1
Henrique Hermany · PPGC/UFRGS
Método, rigor e estatística
Jain (1991)
método de avaliação, métricas, fatores e desenho experimental.

Hoefler & Belli (SC’15)
rigor científico na coleta, repetição e relato de desempenho.

Georges, Buytaert & Eeckhout (OOPSLA’07)
variabilidade, replicação e inferência estatística.

Hockney (1994)
modelo de comunicação com custo fixo e custo proporcional ao volume.
Transferência
 CPU–GPU e
comunicação
van Werkhoven et al. (CCGrid’14)
referência central para custo CPU↔GPU e overhead/granularidade.

Pearson et al. (ICPE’19)
caracterização sistemática de primitivas de comunicação CUDA.

NVIDIA — CUDA Best Practices / Data Transfers
pinned vs. pageable, batching e semântica das transferências.

AMD HIP · PCI-SIG · documentação oficial das GPUs
APIs, memória host, PCIe e capacidades nominais usadas na caracterização.
Núcleo

científico
: Jain · Hoefler & Belli · Georges et al. · Hockney · van Werkhoven et al. · Pearson et al.
PCAD/GPPD-UFRGS e documentação NVIDIA/AMD/PCI-SIG caracterizam o ambiente; não substituem a literatura científica.
