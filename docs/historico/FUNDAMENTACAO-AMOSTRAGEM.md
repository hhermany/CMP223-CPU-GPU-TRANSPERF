# Quantos testes, observações e jobs: fundamento e decisão

Revisão de 26/10/2026, motivada pela crítica do autor à justificativa vaga do PPT. O plano J8 já submetido permanece como proveniência; **oito não é o encerramento científico do dimensionamento**. A revisão está fixada em `workflow/plano-amostragem-v3-revisado-20261026.json`; sua implantação operacional ainda está pendente. Uma projeção não submete novos jobs automaticamente.

## 1. Pergunta e meta

Medimos o tempo até completar **B bytes RAM↔GPU, divididos em K chamadas**, em configuração física/protocolo identificados. Não medimos leitura de arquivos, aplicações ou custo monetário. Resposta principal: média aritmética da latência por condição. `GB/s = B/(tempo_ms × 10^6)` transforma o mesmo tempo; não constitui replicação ou evidência independente.

A proposta entregue escolheu **IC individual de 95% com semi-amplitude relativa de até 5%**. São escolhas de precisão do projeto. Não são valores obrigatórios de Jain, poder de teste, equivalência ou cobertura conjunta das 160 condições.

## 2. Quatro contagens diferentes

| Quantidade | Conta e justificativa | Alcance |
|---|---|---|
| 160 condições/plataforma | 10 tamanhos × 2 memórias × 2 direções × 4 níveis K; desenho entregue | Diferentes tratamentos, não réplicas da mesma resposta |
| N30 no piloto | 30 janelas por condição dentro de uma alocação: 4.800 observações/job | Compartilham contexto; não são 30 alocações |
| J jobs | J médias por condição, cada job com peso igual | IDs diferentes não provam independência |
| 264 casos adversariais/backend | Cobertura combinatória de falhas, detalhada na seção 7 | Testes funcionais, fora da amostra de desempenho |

Onze configurações e nove modelos continuam no estudo. Modelos repetidos não eliminam Beagle/Saude ou Lunaris/Sirius. Partição é rota de alocação; não cria outra plataforma ou réplica.

## 3. O que estava fundamentado no Git

`desenho-experimental.md`, seção Granularidade, documenta o piloto **Poti2/820374**, N10, K=1/2/4/8/16/32/64/128 e três tamanhos. O ajuste `T≈αK+GB` estimou custo por chamada/byte. K=1/4/16/64 preserva espaçamento geométrico e contraste entre fracionamentos a B constante. B=1KiB…256MiB em passos ×4 cobre 18 ordens binárias de volume. É compromisso de cobertura/custo; o piloto de uma RTX4070 não demonstra resolução ótima em todas as GPUs. Regimes e resíduos precisam ser verificados.

`metricas.md`, seção Número de repetições, registra pilotos **819536/819607/819658/819679/819682** do desenho antigo: **pinned/K1, 20 condições**. CVs e margens motivaram N30/N50/N60 e N40 proposto. Não dimensionaram a grade atual nem a variação entre jobs. A alegação antiga de que SHOC usa “10–30 tipicamente” não foi demonstrada pela fonte e foi retirada como fundamento atual. Não atribuímos a Jain uma regra “30 resolve”.

## 4. Literatura aplicável

- [Jain, cap.13, material oficial2017, slides9 e34–35](https://www.cse.wustl.edu/~jain/cse567-17/ftp/k_13cs.pdf): relaciona dispersão, confiança, erro e quantidade de observações. Aqui os graus de liberdade correspondem às médias de jobs. O exemplo do autor tem parâmetros próprios; não foi lido o livro integral.
- [Kalibera e Jones, ISMM2013, §§9.1–9.3, equações2–4](https://kar.kent.ac.uk/33611/45/p63-kaliber.pdf): repetição em níveis, variância/custo e experimento inicial separado da estimativa final. Fundamenta separar N/J e escolher N pelo custo total. A §9.1 sugere 20 inicialmente e 30 quando possível; é orientação, não um mínimo universal.
- [Van Werkhoven et al., CCGrid2014, §V.A](https://www.cs.vu.nl/~bwn200/papers/werkhoven-ccgrid2014.pdf): microbenchmark CPU–GPU, parâmetros por direção e confronto previsão/medição. A seção informa médias de muitas execuções, sem quantidade explícita. Não fornece N30/J20 para o PCAD. Streams/overlap e faixa16MB–1GB diferem das nossas chamadas síncronas a B total constante.
- [SHOC, BusSpeedDownload CUDA, código consultado em26/10](https://github.com/vetter/shoc/blob/master-2025/src/cuda/level0/BusSpeedDownload.cu): tamanhos, opção pinned, passagens configuráveis e eventos CUDA. É comparação do serviço; sua janela difere da nossa, que inclui chamadas/espera com relógio do host. Não importamos uma contagem de passagens.
- [NIST, intervalo para o desvio](https://www.itl.nist.gov/div898/handbook/prc/section2/prc231.htm): incerteza da dispersão sob normalidade. [NIST, predição de observação futura](https://www.itl.nist.gov/div898/handbook/pmd/section5/pmd512.htm): distingue duração futura de incerteza sobre a duração média.

PDFs Jain/Kalibera/vanWerkhoven e seções citadas conferidos; hashes, URLs e alcance no registro de fontes. Um benchmark semelhante fundamenta serviço/modelagem, mas não substitui medir variância e duração locais.

## 5. Cálculo de J, com exemplo real

Para uma condição c, `X_jc = média das N latências no job j`. A estimativa é a média dos J valores X_jc, com pesos iguais. Sob médias de jobs independentes, estáveis e distribuição apropriada:

`h_rel(c,J) = t(0,975; J−1) × s_jobs(c) / [√J × média_jobs(c)]`.

Buscamos o menor inteiro J com projeção≤0,05; para a grade completa no mesmo job, usamos o máximo entre160, identificando a condição determinante.

**Exemplo v3, Cidia, 1KiB/pageable/D2H/K1, três jobs N30:**

- Média=0,007399544ms; desvio das médias=0,000650954ms; CV=8,7972%.
- Com J3: `4,30265 × 0,087972/√3 = 21,85%` de semi-amplitude.
- Mantido esse CV, J14 ainda fica acima de5%; **J15 projeta4,872%**.
- O CV foi estimado com dois graus de liberdade. Limites superior95% do desvio e inferior95% da média produzem sensibilidade **J323**. Os limites paramétricos têm cobertura conjunta de pelo menos90% por condição sob os pressupostos; não garantem largura futura nem cobertura simultânea160.

Portanto,15 não pode ser declarado amostra suficiente com base nesses três jobs. O contraste15/323 justifica melhorar a estimativa da dispersão. Dados: oito jobs completos/38.400 observações em `v3-review-20261026.tar.gz`, com SHA256 irmão; contas em `manuscript/fundamentacao-20261026/`.

As projeções históricas **20/48/21/28/63/22** usam três jobs **v2**, N30, pior condição, t prospectivo e **variância×1,2** (desvio×√1,2). O fator foi uma sensibilidade escolhida, sem exigência de Jain. A tabela permanece para explicar a evolução; não representa jobs restantes nem orçamento transferível ao v3.

## 6. Revisão de J8 e escolha de N/J

**Piloto inicial revisado: J20/N30/160 condições por plataforma.** A orientação de Kalibera/Jones dá um ponto de partida. Acrescentamos um critério declarado para planejar a dispersão: limite superior unilateral95% `s × √[(P−1)/χ²(0,05;P−1)]` no máximo1,4s. Sob o modelo normal, são necessários **P19**; arredondamos para **P20**. Fatores:4,415 com P3;1,797 com P8;1,370 com P20. O teto1,4 é uma tolerância de planejamento nossa, não requisito da literatura. O cálculo é individual e não valida normalidade/independência nem garante que20 jobs finais bastem.

N30 segue a orientação de experimento inicial quando viável e oferece série para diagnósticos internos/ordem. **Não é ainda o N ótimo formal.** Jobs v3 completos compatíveis podem integrar o piloto revisto; todos ficam fora da média final. Fontes, janela, warm-up e N permanecem identificados. O snapshot em uso por jobs ativos não é alterado; o plano original não é rebatizado retroativamente como escolha estatística.

No modelo residual independente, `Var(média_job_N) = σ²_entre + σ²_dentro/N`. O objetivo é minimizar `J(N) × [c_início + N × c_grade]`, sujeito à precisão projetada de todas as 160 condições. A forma de dois níveis de Kalibera/Jones dá `N≈ceil √[c_início × σ²_dentro/(c_grade × σ²_entre)]`; custo e variância precisam corresponder ao mesmo nível. Dependência exige covariâncias; não aplicar uma solução iid se os diagnósticos a contradisserem.

Calculamos **sensibilidade exploratória dos prefixos N1/5/10/20/30 dos mesmos jobs**. Na Cidia, N10 projeta89 jobs/7,67h; N30 projeta15/3,83h. Em Sirius, a projeção pontual favorece outra alocação do esforço. Poucos jobs e instabilidade impedem chamar isso de ótimo confirmado. Prefixos não são novas coletas nem justificativa para descartar observações. Recalcular no piloto fixado; sem suporte do modelo, conservar N30 e relatar custo/limites, sem anunciar uma otimização artificial.

Antes da campanha formal: fixar N/J/seeds/controles/população, registrar sensibilidade e executar o tamanho previsto. Ao final, relatar as larguras obtidas e condições insuficientes. Não parar por significância ou prolongar até resultado conveniente. Se houver deriva/correlação entre alocações, revisar unidade/blocos e dimensionamento. Ter vários IDs não demonstra independência ou representatividade de outros dias.

## 7. Contagem dos testes funcionais

Por backend, fora da amostra de desempenho:

- Falhas:2 warm-ups(0/5) ×3 volumes(1KiB/4KiB/1MiB) ×2 memórias ×2 direções ×11 combinações K/falha=**264 casos**.
- Os11 são skip-all/skip-first em K1 e essas duas falhas mais rotação dos segmentos em K4/K16/K64:2+3+3+3. Rotação em K1 seria identidade, não caso negativo.
- Controles:2 warm-ups ×2 seeds=4 invocações corretas. Cada uma tem2 repetições ×4 volumes(inclui256MiB) ×2 memórias ×2 direções ×4K=128 linhas: **512 observações positivas**.

Isso cobre omissão, omissão parcial e ordenação nos fatores relevantes, não todas as falhas possíveis ou sua probabilidade física. O verificador legado aceitar22 falhas não demonstra falha das cópias históricas. Validação limpa v3:833261/CUDA e833262/HIP.

## 8. Workload e tempo Slurm

Um job N30 tem **4.800 janelas e102.000 chamadas medidas**. A soma de B é171.798.528.000bytes, aproximadamente160GiB. Aquecimento acrescenta dez cópias de B por janela; preparação mais uma; pós-check H2D mais meia em média. Total: **12,5× o payload medido**, aproximadamente1,953TiB de bytes solicitados nas APIs e **157.200 chamadas de cópia**. É contabilidade de chamadas, não tráfego PCIe físico medido. Existem também alocação/pinning, CPU, sincronização, compilação e metadados.

| Host | Jobs completos às18:22BRT | Duração Slurm | Soma de janelas de um exemplo | Próximo limite para o mesmo N30 |
|---|---:|---|---:|---|
| Cidia | 5 | 15min18–21s | 32,47s(job833264) | 20min |
| Saude | 2 | 14min16–18s | Decomposição no companion | 20min |
| Sirius | 3 | 3min55–56s | 10,85s(job833266) | 10min |
| Draco3 | 2 | 22min41–42s; timeout anterior preservado | 833275/833277 completos | 30min |

Para um job futuro do mesmo protocolo/N/host: `U99 = média(T) + t(0,99;P−1) × s(T) × √(1+1/P)`, predição normal unilateral99% **individual**, com pelo menos dois jobs estáveis. Acrescentar120s de finalização/preservação; arredondar para cima em5min, mínimo10min. Reserva e arredondamento são política de engenharia; probabilidade condicional não cobre uma bateria inteira. Não há garantia contra timeout sob falhas ou mudança ambiental.

Draco não recebeu duração de outra GPU por analogia. O timeout20min é limite inferior, preservado separadamente. As duas tentativas com teto provisório60min completaram em1362/1361s. A predição superior99% é1389,06s; com120s de reserva e arredondamento chega a1800s, **30min**. Contabilidade e CSVs íntegros das12 coletas/57.600 observações estão em `v3-progress-20261026.tar.gz`; o arquivo irmão traz SHA256. `analysis/planejar_janelas.py` reproduz `workflow/janelas-v3-20261026.json`, consumido pelo dispatcher, sem limites universais fixos. A retenção de novas submissões continua até implantar o plano J20. Os outros sete hosts precisam de tempo próprio do protocolo corrigido. Não reduzir N, aquecimento ou verificação para caber no limite.

J20/N30 nos ritmos observados custa aproximadamente **5,11h Cidia,4,76h Saude,1,31h Sirius e7,56h Draco**, podendo ocorrer em paralelo em hosts distintos. São horas de execução serial por host, excluindo fila/falhas. `--time` limita execução após iniciar; prazo de calendário inclui espera. Respeitar QoS normal10 tarefas submetidas/5 executando, uma coleta exclusiva por host; não trocar QoS para contornar limites.

## 9. Gráficos e métricas

O PDF recebido contém um checklist de **representação gráfica**, não define N/J ou valida o estimando. Aplicação em `REVISAO-METRICAS-E-GRAFICOS.md`: histogramas com massa por classe0–1, bins justificados/sensibilidade/ECDF; eixos com quantidade/unidade; origem ou escala log explicitamente justificada; poucas séries e marcadores distinguíveis em preto e branco; médias com IC/unidade amostral; extremos preservados. Min–max e desvio não serão rotulados como IC. APIs geram figuras a partir dos CSVs reais, com fonte/hash e comentário científico.

## 10. Alteração da apresentação e vínculo com a Etapa3

O PPT passa a mostrar as contagens, a derivação com dados reais, a revisão de J8, o custo N/J, benchmarks comparáveis com diferenças de janela e a tabela Slurm observado/solicitado. Preserva o comparativo Etapa1→2, achados, emendas e onze plataformas. A Etapa3 precisa fechar por host: validade técnica, campanha fixada executada, incerteza efetiva, modelos por regimes/interações e limites das recomendações. A parcial não declara a campanha final concluída.


Atenção ao aquecimento: cinco pares por condição são o protocolo herdado e explicitado, não uma quantidade universal estabelecida pela literatura. Os testes0/5 verificam integridade nessas preparações; não demonstram equilíbrio térmico, ausência de deriva ou suficiência do warm-up para todaGPU. A revisão da sequência e do estado permanece necessária antes da inferência final.
