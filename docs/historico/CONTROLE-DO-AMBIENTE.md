# Controle do ambiente: fatores que influenciam as medições e o que não controlamos

Este documento lista os fatores de hardware, sistema operacional e configuração que influenciam o tempo de cópia entre CPU e GPU nas medições da campanha formal (formal-20261028), e diz para cada um se foi controlado, observado ou não controlado. A análise foi feita a partir dos 442 pacotes da campanha (manifest.json, state-before.json, state-after.json, gpu_identity.txt, pcie_query.txt, pci_devices.txt e numa.txt de cada job), lidos diretamente dos arquivos versionados em dados/campanhas/formal-20261028. Quando uma afirmação vem de uma leitura direta dos arquivos, ela é dita assim. Quando é uma hipótese, ela é marcada como hipótese e fica pendente de verificação.

Uma premissa geral precisa ser dita primeiro. A campanha não fixa clock de GPU, não fixa frequência de CPU, não altera configuração de BIOS nem de kernel, e não tem acesso administrativo aos nós. O que o coletor faz é registrar o estado do sistema antes e depois de cada job, e registrar a identidade e o enlace PCIe de cada GPU. Por isso, a maior parte deste documento trata de fatores observados e não controlados. O controle que de fato existe é o da alocação (nó exclusivo, uma GPU, uma CPU permitida, sem virtualização), da ordem de execução (sorteio por semente) e da integridade dos dados (sentinela e conferência byte a byte).

## O que é controlado de fato

A alocação é exclusiva: cada job pede nó exclusivo, uma GPU e uma CPU, com 4 GB de memória. Todos os 442 jobs rodaram em máquinas físicas, sem virtualização, segundo o campo virtualization dos manifestos (valor none em todos os hosts).

A ordem das condições é aleatorizada a cada repetição, com semente fixa por job. Isso espalha no tempo os efeitos de aquecimento, de estado do driver e de deriva térmica, de modo que não se confundem com um tamanho ou modo específico.

A CPU de medição é a primeira CPU permitida ao job, e esse número fica registrado. Em todos os 442 jobs, essa CPU foi a de número 0 (collector_affinity igual a [0]). Isso é controle de afinidade, mas não é controle de localização: a CPU 0 não é escolhida em função da GPU, como detalho na seção de NUMA.

A integridade é conferida em cada cópia. A sentinela garante que uma cópia que não aconteceu não passa como válida, e a conferência byte a byte garante que os dados chegaram corretos antes de a linha ser gravada.

## Fatores observados, com a evidência de cada um

### Topologia NUMA e posição da GPU em relação à CPU de medição

Este é o fator mais importante que não controlamos. A CPU de medição é sempre a de número 0, e a GPU fica em nós NUMA diferentes conforme o host. Nos pacotes, o campo numa_node do PCIe confirmado mostra que a GPU está no nó 0 em Beagle, Blaise e Saude; no nó 1 em Draco3, Hype5 e Grace2; sem informação de NUMA (valor -1) em Lunaris, Sirius, Poti2 e Tupi4; e sem leitura nenhuma no Cidia, pelo motivo descrito mais adiante. Nos hosts em que a GPU está no nó 1, a cópia atravessa o barramento entre sockets para chegar à memória do host associada à CPU 0 ou, no caso de memória pageable, à memória alocada no nó da CPU 0. Isso aumenta a latência e reduz a vazão de forma que não é do dispositivo, e sim da topologia. O Grace2 é o caso mais claro: são 144 CPUs em dois nós NUMA (0 a 1), a GPU L40S está no nó 1, e a CPU de medição está no nó 0. Esse efeito já foi medido separadamente em um estudo de afinidade (dados/campanhas/numa-20261102), e os resultados desse estudo são usados no relatório como limite de interpretação. Na campanha formal, a afinidade não foi controlada, por decisão do plano: a CPU é a primeira permitida, sem consulta ao nó da GPU. O comando numactl não está instalado em dez dos onze hosts, e por isso a topologia NUMA não foi registrada nesses hosts; só o Grace2 traz a topologia completa no pacote.

### Governador de frequência e frequência da CPU

Todos os hosts NVIDIA e AMD usam o driver acpi-cpufreq com governador performance, que pede a frequência máxima, mas não a fixa. O campo scaling_max_freq varia de 2,0 GHz (Draco3) a 3,8 GHz (Lunaris), conforme o modelo da CPU. O Grace2 usa o driver cppc_cpufreq, também com governador performance, e frequência máxima próxima de 3,36 a 3,38 GHz. Os valores de frequência corrente são registrados antes e depois de cada job, mas não durante a janela medida. Portanto, a frequência que a CPU teve enquanto copiava não é conhecida com precisão, e a comparação entre hosts mistura diferenças de CPU com diferenças de frequência.

### Turbo (boost) da CPU

O boost está ligado (valor 1) em Beagle, Blaise, Cidia, Draco3, Hype5, Lunaris, Poti2, Saude, Sirius e Tupi4, e desligado (valor 0) apenas no Grace2. Isso significa que a frequência de cópia depende da temperatura e da carga térmica do pacote de CPU, que variam entre jobs e entre hosts, e que não são registradas durante a medição.

### Balanceamento automático de NUMA (numa_balancing)

O parâmetro /proc/sys/kernel/numa_balancing vale 1 em Beagle, Blaise, Cidia, Draco3 e Grace2, e 0 em Hype5, Lunaris, Poti2, Saude, Sirius e Tupi4. Quando está ligado, o kernel migra páginas de memória entre nós NUMA em segundo plano, o que pode mudar a localização da memória pageable durante a medição. Essa diferença entre hosts é uma configuração de sistema que não foi escolhida pela campanha e que afeta justamente os hosts de dois nós.

### Multithreading simultâneo (SMT)

O SMT está ativo em todos os hosts, exceto no Grace2 (ARM, sem SMT). Quando dois threads lógicos dividem um núcleo, a CPU de medição compartilha recursos com outro thread. A campanha não pede a exclusividade do núcleo físico, e o coletor só registra se o SMT está ativo. Isso não parece ter efeito grande sobre cópias por DMA, mas não foi medido.

### Memória transparente de páginas grandes (THP)

O modo THP é madvise em todos os hosts, o que significa que páginas grandes só são usadas quando o programa pede. O benchmark não pede, então a memória pageable usa páginas de 4 KiB. A memória pinned é alocada pela API da GPU e pode usar outra política. A diferença entre pageable e pinned, portanto, mistura o efeito do modo de memória com o efeito do tamanho das páginas. Esse ponto está declarado no relatório, mas nunca foi separado.

### Fonte de tempo do kernel (clocksource)

A fonte de tempo do kernel é tsc em todos os hosts x86, e arch_sys_counter no Grace2. Isso é relevante porque o steady_clock do C++ depende do relógio monotônico do sistema. A fonte tsc é rápida e estável em CPUs modernas; a arch_sys_counter também é estável. Não há indício de problema de relógio nos dados, mas isso não foi testado diretamente.

### Driver da GPU e versão do CUDA ou do ROCm

As versões do driver NVIDIA variam por host: 450.248.02 em Draco3 e Hype5 (placas Kepler, K20m e K80), 545.23.08 em Beagle e Cidia, 550.54.15 em Blaise e Saude, e 590.44.01 em Poti2, Tupi4 e Grace2. As versões do kernel também variam: 6.1.0-45, 6.1.0-49 e 6.1.0-52 em hosts x86, 6.12.85 em Tupi4 e 6.1.38 no Grace2. Como cada host tem seu próprio par de driver e kernel, o efeito do hardware não pode ser separado do efeito da versão do software só com esses dados. Qualquer comparação entre plataformas inclui essa confusão.

### Modelo da GPU e geração do barramento

Os modelos são muito diferentes entre si: Tesla K20m e K80 (arquitetura Kepler, de 2012 e 2014), Tesla P100 (Pascal, com NVLink), GeForce GTX 1080 Ti (Pascal), GeForce RTX 2080 Ti (Turing), GeForce RTX 4070 e RTX 4090 (Ada), L40S (Ada, classe servidor) e Radeon RX 7900 XT (RDNA 3, AMD). A geração máxima do enlace PCIe, lida do sysfs, vai de Gen 2 (5 GT/s, Draco3) a Gen 4 (16 GT/s, Tupi4, Poti2, Lunaris, Sirius e Grace2). Essa diferença é de hardware e é a principal explicação para a diferença de vazão entre plataformas, antes de qualquer configuração. O Draco3 usa uma placa Gen 2 com largura x16, e por isso sua vazão máxima teórica é metade da de uma placa Gen 3 com a mesma largura.

### Negociação do enlace PCIe (geração e largura)

Quando o enlace é negociado abaixo do máximo, a vazão cai. Nos pacotes, o estado do enlace aparece de duas formas. O sysfs (current_link_speed e current_link_width) é lido pelo coletor depois do benchmark, para o barramento que o benchmark usou. O nvidia-smi (pcie.link.gen.current e pcie.link.width.current) é consultado depois do benchmark também. Em quase todos os jobs, o enlace está no máximo: o enlace atual iguala o máximo, com largura x16. Há duas exceções que merecem registro. Em Cidia, o sysfs não foi lido em nenhum dos 41 jobs (valor unavailable), e por isso o estado do enlace do Cidia depende só do nvidia-smi. Na GPU sem carga do Cidia (segunda placa, barramento D8:00.0) e na segunda placa do Hype5 (barramento 84:00.0), o enlace aparece em Gen 1 no momento da leitura. Isso é provavelmente o comportamento normal de gerenciamento de energia em repouso, mas como a leitura é feita depois do benchmark, o estado durante a medição não é conhecido.

### Falha de leitura do sysfs no Cidia

A leitura de geração e largura via sysfs falhou nos 41 jobs do Cidia. O campo sysfs_path do manifesto vale unavailable, e a GPU medida aparece no CSV com o barramento 0000:AF:00.0. A causa mais provável é a letra maiúscula em AF: o sysfs do Linux usa letras minúsculas (af:00.0), e o coletor procura o caminho com o identificador exatamente como veio do CSV. Essa é uma hipótese, com alta confiança, e precisa ser verificada no próprio Cidia com um comando de listagem do sysfs e um teste do coletor. Enquanto isso não for feito, a afirmação correta é que o enlace do Cidia foi registrado só pelo nvidia-smi, e não pelo sysfs. Esse é um defeito de coleta que deve ser corrigido antes de qualquer nova campanha.

### Clock e potência da GPU

O nvidia-smi registra, depois da janela medida, o estado da GPU: pstate P0, clock de núcleo corrente (por exemplo 705 MHz na K20m, 1.845 MHz na RTX 2080 Ti, 2.520 MHz na L40S), temperatura (de 35 °C na P100 a 71 °C na RTX 2080 Ti) e potência instantânea, além do limite de potência (de 149 W na K80 a 450 W na RTX 4090). Esses valores são de um instante, lido logo após o último job de cópia, e não refletem o estado durante as cópias. Não há amostragem de clock durante a janela medida, e por isso não sabemos se a GPU manteve o clock nominal ou se entrou em redução por temperatura ou por potência durante as cópias. O coletor também não fixa clock nem limite de potência, e as ferramentas de administração necessárias para isso não estão disponíveis ao usuário. Este é um fator não controlado e não medido durante a janela.

### Persistência, modo de computação e outros parâmetros da GPU

O modo de persistência aparece como Enabled nos pacotes, o que mantém o driver carregado e evita a latência de inicialização. Não foram registrados o modo de computação (padrão, exclusivo de processo ou proibido), o ECC, nem o estado do MIG. Esses parâmetros podem alterar a latência de criação de contexto, que fica fora da janela, mas não foram verificados.

### Configurações de BIOS e firmware

Não há nenhum registro de configuração de BIOS nos pacotes. Os fatores de BIOS que afetam a transferência CPU-GPU são estes, e nenhum foi registrado nem controlado. Above 4G Decoding e Resizable BAR determinam se a GPU mapeia a memória inteira no espaço de endereço, o que afeta o acesso DMA a buffers grandes. O modo de gerenciamento de energia do PCIe (ASPM) e o estado de energia da CPU (C-states) afetam a latência de acordar o barramento. A configuração de NUMA na BIOS (NPS, ou a opção de interleaving de memória) muda a topologia que o kernel enxerga. O controle de frequência e de turbo da BIOS define o teto de frequência que o governador pode pedir. A posição física da placa no slot (x16 ou x8 eletricamente, e o slot ligado a qual CPU) não é registrada pelo coletor, embora o lspci mostre o barramento. Nenhum desses parâmetros pode ser lido pelo usuário sem acesso administrativo, o que está fora do escopo da campanha.

### Política de ASPM e gerenciamento de energia do PCIe

A política de ASPM do kernel está em default em todos os hosts. Em default, o enlace pode entrar em estados de baixo consumo entre transferências. Isso é uma das explicações para o enlace aparecer em Gen 1 em repouso (ver a seção de negociação do enlace). Durante uma sequência de cópias, o enlace deve voltar ao máximo, mas o tempo de retorno não foi medido.

### Recursos compartilhados do nó

A campanha pede nó exclusivo, o que impede outros jobs do Slurm no mesmo nó. Não há registro de outros usuários no sistema operacional durante a medição, nem de tráfego de rede ou de disco. O coletor registra carga (loadavg) e pressão (PSI) antes e depois, mas não durante. Um processo de outro usuário com acesso à mesma GPU não é possível dentro da alocação exclusiva, e por isso esse fator é tratado como controlado. A carga do sistema operacional fora do job não é controlada.

### Virtualização

Todos os hosts reportam virtualização nenhuma (none). Não há hipervisor, e por isso o efeito de um vizinho de máquina virtual não existe nesta campanha. Essa é uma das poucas garantias de hardware dos dados.

### Versões de software do benchmark e do compilador

O binário é compilado no próprio nó, com nvcc ou hipcc, e a versão do compilador é registrada. Como os nós têm versões diferentes do compilador e do CUDA, o código de máquina pode variar entre hosts, mesmo com o mesmo fonte. O hash do binário fica registrado em cada job. Essa variação é pequena para cópias, porque o gargalo é a API e o barramento, e não o código do benchmark, mas não foi quantificada.

## Fatores que aparecem nos dados e precisam de tratamento

Há uma variação de tempo entre jobs do mesmo host que a análise do piloto P20 já mediu, e que a campanha formal usa para fixar J. Essa variação inclui o efeito de todos os fatores acima que mudam de um job para outro (temperatura, estado de energia do enlace, deriva de frequência). Ela não é um erro: é a própria incerteza que a campanha quer capturar. Mas ela não pode ser atribuída a um fator específico sem medições adicionais.

Os fatores que distinguem plataformas, como geração do barramento, modelo da GPU, posição NUMA, versão do driver e versão do kernel, estão confundidos entre si: cada host tem uma combinação própria. Por isso, a comparação entre plataformas descreve o conjunto de hardware e software de cada host, e não o efeito isolado de cada fator. Essa limitação precisa aparecer em qualquer conclusão comparativa.

## O que faria diferença controlar, em ordem de impacto estimado

A posição da CPU de medição em relação à GPU vem primeiro: é o fator com efeito já medido no estudo de afinidade do repositório (até 2,2 vezes na cópia pageable D2H do Grace2, e até 8% com pinned no Cidia), e o controle é simples (escolher a CPU do nó NUMA da GPU, que o próprio coletor já sabe fazer em modo numa_design). Em seguida vem a amostragem do clock e da temperatura durante a janela, que mostraria se há redução de desempenho dentro da medição. Depois vem a padronização de driver e de kernel entre hosts, que exige acesso administrativo. Depois vem o registro da configuração de BIOS, em especial Resizable BAR, Above 4G Decoding, ASPM e NUMA. Por último vem o registro da topologia NUMA com numactl em todos os hosts, que é barato e falta em dez dos onze.

## Ações recomendadas antes de nova coleta

Corrigir a leitura do sysfs para aceitar identificadores em maiúsculas, e testar no Cidia. Instalar numactl ou usar lscpu para registrar a topologia NUMA em todos os hosts. Registrar a posição NUMA da GPU e a CPU de medição em cada job. Amostrar clock, temperatura e potência a cada segundo durante a janela, com um processo separado que não compita com o benchmark, como o modo de diagnóstico do coletor já faz em outros estudos. Registrar a versão do driver e do kernel no próprio manifesto, o que já é feito, e incluir na análise como covariável. Pedir ao administrador do PCAD o registro das configurações de BIOS relevantes para cada host.

## Limites desta análise

A análise usa apenas os metadados gravados pelo coletor. Não há medição direta dos parâmetros de BIOS, dos clocks durante a janela, nem da temperatura durante as cópias. As afirmações sobre NUMA usam a topologia registrada no Grace2 e a posição da GPU nos demais hosts, e não uma medição de tempo com CPU e memória forçadas a cada nó, que é o que o estudo de afinidade separado fez. As hipóteses marcadas aqui precisam de verificação no próprio host antes de virarem conclusão.
