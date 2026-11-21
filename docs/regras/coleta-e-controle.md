# Regras de coleta, controle e workload (aulas 1 a 13, anotações do autor, feedback do professor)

Valem para o benchmark, o workload no Slurm e toda campanha. Cada regra cita a fonte, que está em
`~/cmp223-fontes/texto/` ou nas anotações do autor (`~/cmp223-fontes/original/Anotacoes/`).

## O que se mede (feedback do professor após a E1, `Feedback Lucas`; aulas 2 e 4)

1. Programa próprio em CUDA e HIP: memória pinned ou pageable, cópia, sincronização e cronômetro em volta. Mede-se
   só a transferência, sem aplicação e sem biblioteca que esconda a sincronização.
2. Fatores que mais pesam, segundo o professor: o enlace (geração e lanes x4, x8, x16), a placa e o tamanho dos
   dados.
3. É um benchmark. O medido se compara com a banda anunciada do enlace.
4. O nó fica alocado só para o experimento e é liberado no fim. Nada de VM nem de simulação de PCIe.
5. Métrica de tempo, de taxa e de recurso, escolhida antes (aula 4). Estuda-se a média **e** a variabilidade.
   Prefere-se métrica de baixa variabilidade e sem redundância.
6. Nada de "jogos de razão" (aula 2). Uma razão muda de conclusão conforme a referência; por isso as comparações
   são por diferença.

## Abordagem sistemática (aulas 2, 3 e 9; anotações das aulas 2, 3 e 9)

1. Objetivo e sistema delimitados antes de medir. Postura de júri: não escolher métrica nem carga para favorecer
   um resultado.
2. Parâmetros e fatores:
   - parâmetros são tudo o que afeta o desempenho;
   - fatores são os parâmetros que o estudo varia, com níveis;
   - fatores secundários são observados e registrados.
3. Projeto fatorial completo, para ver interações. Nunca um fator por vez.
4. Ordem aleatória com semente registrada, para absorver anomalias e permitir a reprodução.
5. Réplicas até o histograma ficar legível. Toda média tem incerteza.
6. Metodologia em duas fases (aula 13, ERAD/RS 2020):
   - **Fase 1, controle e coleta:** automática, guiada por um projeto experimental gravado em CSV;
   - **Fase 2, análise:** a posteriori, fora da plataforma, também automática.

## Controle da plataforma (aula 13, ERAD/RS 2020; anotações das aulas 3, 6 e 13)

1. **Reduzir a complexidade do sistema**, porque não se controla o indeterminismo nem as anomalias:
   - processo fixado num núcleo (binding), de preferência no nó NUMA da GPU, para evitar migração;
   - frequência e turbo: verificar; quando não se puder fixar (sem root), registrar antes e depois.
2. **Fatores não controlados são registrados**, nunca ignorados: o que não se fixa, observa-se e grava-se junto
   dos dados.

## Registro automático a cada experimento (aula 13; anotação da aula 13, itens 0 e 1)

1. A cada job, o workload grava junto dos dados, sem intervenção manual:
   - **hardware:** topologia (`lstopo`), dispositivos PCI (`lspci`), enlace da GPU (geração e largura no sysfs),
     memória (`lsmem`), frequência e governor da CPU, NUMA, GPU (`nvidia-smi` ou `rocm-smi`), `dmidecode` quando
     acessível;
   - **software:** módulos (`lsmod`), bibliotecas do binário (`ldd`), compilador e versão, driver, variáveis de
     ambiente, commit e hash do fonte e do binário;
   - **execução:** comando executado (impresso antes de rodar), stdout e stderr de cada passo, identificador único
     do experimento e diretório próprio.
2. Pinning e afinidade registrados: a CPU usada e o nó NUMA da GPU.
3. As informações de cada máquina testada ficam no Git, com o projeto.
4. Figuras e tabelas são geradas por script a partir dos dados do próprio experimento, com a origem de cada figura
   rastreável (repetição, job, campanha).
5. Software rastreável: Guix no PCAD (aulas 5 e 13).

## Checagem antes de medir (anotação da aula 13, item 4; aulas 11 e 13; pedido do autor)

O workload precisa funcionar em qualquer nó e verificar antes de medir. Se alguma checagem falhar, o job não mede
e registra o motivo:

- uma única GPU visível;
- fabricante detectado e compilador correspondente (`nvcc` ou `hipcc`) presente;
- enlace PCIe da GPU lido do sistema e conferido contra o esperado do host;
- nó alocado com exclusividade;
- CPU fixada e nó NUMA registrado;
- relógio do cronômetro conferido (preflight de pares vazios; aula 11: resolução e sobrecarga do monitor).

## Medição (aulas 11 e 12)

1. O monitor tem sobrecarga, resolução e domínio. O cronômetro mede só a região da cópia, com resolução declarada
   e sobrecarga medida à parte. Não há instrumentação dentro da janela cronometrada.
2. Rastreamento (trace) fica desligado na campanha formal, para não perturbar a medida.

## Réplicas e aquecimento (aula 22; anotação de 18/11)

- As repetições precisam ser independentes. O aquecimento é feito **dentro do mesmo job e do mesmo processo**,
  antes das medidas formais, e gravado à parte (`warmup-rounds.csv`). Assim, o nó não é liberado entre o aquecimento
  e as medidas.
- Cada job faz o seu próprio aquecimento, porque entre dois jobs o nó pode ir para outro usuário.
- No fim de cada job, os gráficos em R (sequência, lag, histograma, QQ) e as regras R1/R2 decidem se o job entra.

## Entrega (aula 1; anotação da aula 13)

- Diretório inteiro versionado em Git, entregue em `.tgz`, com tudo o que é preciso para avaliar.
- Não usar Excel.
- A anotação da aula 13 cita também o envio da Etapa 3 ao File Center da RNP (até 50 GB por arquivo). O autor
  decide se usa.
