# Cola da apresentação (gerada pelo build)

Gerada por `scripts/gerar_cola.py` a partir de `entrega-e3/tabelas/numeros.csv` a cada `sbatch entrega-e3/construir.sbatch`.
Não editar `entrega-e3/COLA-APRESENTACAO.md`: editar `entrega-e3/cola/COLA-template.md`. Base: campanha 3
({nVerInicio} a {nVerFim}), jobs aprovados, salvo onde dito. Números entre colchetes vêm de diagnósticos fora do build,
com a fonte ao lado.

## Host mais rápido em cada faixa de tamanho (pinned e pageable, CPU→GPU e GPU→CPU, uma chamada)

- Pinned: {nFaixasLider}.
- Pageable: {nFaixasLiderPag}.
- GPU→CPU, pinned: {nFaixasLiderPinDtoH}. GPU→CPU, pageable: {nFaixasLiderPagDtoH}.

- 1 KiB: {nLiderUmKiB} em {nTempoLiderUmKiB} µs. 1 MiB: {nLiderUmMiB} em {nTempoLiderUmMiB} µs. 256 MiB: {nLiderDuzentosMiB} em {nTempoLiderDuzentosMiB} ms ({nVazaoLiderDuzentosMiB} GB/s).
- **Por quê:** em cópias pequenas manda o custo fixo de cada chamada; nas grandes, a largura do enlace.
- **As AMD são o extremo:** as mais lentas em 1 KiB ({nTempoAMDUmKiBMin} a {nTempoAMDUmKiBMax} µs) e as mais rápidas em 256 MiB.
- **Nas 160 condições, quem é 1º:** {nLideresLista}. Nunca lideram: {nNuncaLideramLista}.
- **O 1º se distingue do 2º?** Em {nLiderDistinguivel} das 160 condições, sim (Welch com Holm nos 55 pares); nas outras {nLiderNaoDistinguivel}, a diferença não foi detectada (não é empate).

## Slide por slide: a frase e o número

| Slide | Frase | Número na ponta da língua |
|---|---|---|
| 1 | Pergunta da proposta; tabela com o host mais rápido por memória, direção e faixa de tamanho, e onde a diferença para o 2º não foi detectada. | as faixas acima |
| 2 | 11 hosts, 160 condições sorteadas a cada repetição, 30 vezes por job; a réplica é o job. | de {nJMin} a {nJMax} jobs aprovados por máquina, dimensionados por piloto; {nProjJobsReal} jobs, {nProjRepeticoes} ordens, todas distintas |
| 3 | Regras R1 e R2 no fim de cada job, por conta, sem inspeção visual. | {nVerReprovados} de {nVerJobs} reprovados ({nVerTaxaRejeicao}%) e repostos; meta de ±5% em {nMetaAtingida} de 1.760 combinações |
| 4 | Tempo de cada host em 4 KiB, 1 MiB e 256 MiB, com IC95%. | {nLiderUmKiB} {nTempoLiderUmKiB} µs em 1 KiB; {nLiderDuzentosMiB} {nTempoLiderDuzentosMiB} ms em 256 MiB |
| 5 | t = Σₛ [B/K ∈ s]·(fₛ + (K−1)·nₛ) + B/β(B): custo da primeira chamada e de cada chamada seguinte pelo tamanho do pedaço, bytes divididos pela banda (nós em {nVCNos}). | erro mediano de {nVCTeste}% nos jobs fora do ajuste (v4: {nVCTesteVQuatro}%), contra {nMFErroHockney}% do modelo de 3 parâmetros e {nMFErroAnovaUm}% da ANOVA |
| 6 | Diferenças no mesmo job: pageable − pinned e K chamadas − 1. | pinned economiza de {nGanhoPinnedHtwoDMin} a {nGanhoPinnedHtwoDMax} ms em 256 MiB (CPU→GPU); nas cópias pequenas a pageable é mais rápida por {nPageableVenceMin} a {nPageableVenceMax} µs; dividir 1 KiB em 64 chamadas custa de {nFracUmKiBMin} µs a {nFracUmKiBMax} ms a mais |
| 7 | Seis dificuldades, cada uma com a solução e o arquivo. | |
| 8 | Quantas condições cada host lidera por faixa de tamanho, recomendações e o comando que refaz tudo. | `sbatch entrega-e3/construir.sbatch` |

## Perguntas prováveis e a resposta curta

- **"Por que o eixo começa em zero?"** Com a origem fora do zero, a diferença entre máquinas parece maior ou menor do que é (Aula 19, Jain).
- **"Por que não usou razão?"** Uma razão muda de conclusão conforme a referência (Aula 2); as comparações são pela diferença no mesmo job (Aula 21, blocking).
- **"Por que média e não mediana?"** O tempo total das cópias soma, e o histograma veio antes. A mediana vai ao lado: o líder é o mesmo nas duas em {nLiderIgualMediaMediana} de 160 condições.
- **"E os jobs reprovados?"** Ficam guardados. Com todos os jobs, o líder é o mesmo em {nLiderIgualAprovadosTodos} de 160 condições.
- **"Por que dois picos?"** {nPicosTotal} de {nPicosCondicoes} combinações têm dois picos. Em {nPicosAnterior}, o pico depende da cópia feita logo antes ({nPicosExUmHost}, {nPicosExUmCond}: {nPicosExUmDif} µs {nPicosExUmSinal} depois de uma cópia grande); em {nPicosEntreJobs}, cada job fica num pico; em {nPicosDeriva}, o tempo deriva no job; em {nPicosSem} não achei associação ({nPicosSemHypeCinco} no Hype5). A ordem é sorteada, então a média não tem viés; a causa física não foi testada.
- **"O modelo funciona?"** t = Σₛ [B/K ∈ s]·(fₛ + (K−1)·nₛ) + B/β(B), escolhido por protocolo registrado depois de uma análise exploratória que já tinha visto um modelo da mesma família nos jobs pares ({nVCCand} candidatos, validação cruzada repetida em outra campanha, 1 EP pareado): confirmação condicionada, não cega. É o melhor candidato dentro da grade e do protocolo registrados e está na borda da grade (9 classes ou um nó a mais erram centésimos de ponto a menos, avaliados depois). Prevê os jobs que não entraram no ajuste com erro mediano de {nVCTeste}% ({nVCTesteNvidia}% NVIDIA, {nVCTesteAmd}% AMD; {nVCExterno}% na campanha de 28/10); o pior caso é {nVCPiorConf} ({nVCPiorErro}%). O tamanho B explica {nMFVarB}% da variação, K {nMFVarK}%, B×K {nMFVarBK}% e o host {nMFVarHost}%. Exemplo: Poti2, pinned, CPU→GPU, pedaços de até 2 KiB: primeira chamada {nVCPotiPrimUm} µs, cada seguinte {nVCPotiSegUm} µs; pedaços de 16 MiB ou mais: {nVCPotiPrimOito} e {nVCPotiSegOito} µs. A causa do degrau não foi confirmada.
- **"O relógio pesa na medida?"** Medido nos {nRelogioHosts} hosts: um par de leituras do `steady_clock` custa de {nRelogioParMin} a {nRelogioParMax} ns, contra {nRelogioMenorTempo} µs da menor cópia medida (no máximo {nRelogioFracMax}% dela).
- **"O projeto do experimento está no código?"** Sim: `entrega-e3/R/projeto.R` gera as {nProjCondicoes} condições e os {nProjJobsPlano} jobs do plano, e confere no build as sementes dos {nProjJobsReal} jobs realizados ({nProjReposicoes} reposições) e as {nProjPermutacoesOk} ordens.
- **"Por que prender o processo numa CPU?"** No Grace2, a cópia pageable GPU→CPU de 256 MiB leva {nNumaPagLocalGraceDois} ms com a CPU do nó NUMA da GPU e {nNumaPagCpuZeroGraceDois} ms com a CPU 0.
- **"Por que a Beagle é tão lenta?"** A GPU medida está num slot Gen2 de 8 lanes: {nVazaoFichaBeagle} contra {nVazaoFichaSaude} GB/s da Saude, com a mesma GPU. [A outra GPU do mesmo nó, num slot de 16 lanes, entrega 6,22 GB/s: `docs/ACHADOS-E3.md`, B13.]
- **"E a Cidia?"** Entrega {nVazaoFichaCidia} GB/s em Gen3 ×16. Placa, slot, enlace e afinidade foram descartados. [Um kernel lendo a memória do host chega a 11,7 GB/s pelo mesmo enlace: `docs/ACHADOS-E3.md`, B11.] O limite está no motor de cópia; o resto só com os administradores.
- **"Que ferramentas usou?"** CUDA/HIP (benchmark), Slurm (todos os jobs), Guix (todo o R), R/tidyverse, RMarkdown (caderno), Python só com a biblioteca padrão, Git e LaTeX. Snakemake e Nix ficaram na Etapa 1.
- **"Usou IA?"** Sim, Claude Code e ChatGPT/Codex, em autonomia supervisionada: cada resultado em commit, nenhum número sem script; a interpretação e as decisões são minhas (seção 9 do relatório).
