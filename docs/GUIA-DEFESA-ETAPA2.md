> Guia da candidata anterior. Consultar primeiro `PARECER-CRITICO-ETAPA2-20261026.md`; não usar o roteiro como aprovação acadêmica.

# Roteiro de dez slides para dez minutos

Arquivos ativos em `PROJETO.json`: PPTX e PDF com **dez slides totais, sem apêndices**. Modelo mais recente do VS Code: 26/10, 10h20. Detalhes completos nas notas do PowerPoint.

## Resposta direta sobre os jobs

- **Parcial da Etapa 2:** o enunciado não fixa mínimo de jobs. O parecer crítico posterior retirou a certificação de prontidão; seleção dos resultados, demonstração dos métodos e direção da final exigem revisão.
- **Piloto v3:** J20/N30 por configuração; 220 jobs nas onze. 15 completos/72.000 observações e fila vazia no recorte de 26/10, 19h05 BRT; 205 por concluir.
- **Campanha final:** J ainda não fixado. O piloto estima níveis de variação e custo; fixar N/J/seed antes da coleta final, mantendo o piloto fora dessa estimativa.
- **J históricos por GPU:** projeções condicionais v2, não orçamento v3 ou jobs restantes. Não atribuir20/48/21/28/63/22 a uma regra de Jain.

## Por que vinte no piloto?

Kalibera/Jones(2013),§9.1, orienta iniciar com 20 e usar 30 se possível, sem impor número universal. Aplicamos critério de planejamento declarado: limite superior individual de 95% de σ ≤1,4s, sob normalidade. Menor P=19; arredondamos 20. Em P20, o fator é 1,3704; em P8, 1,797; em P3, 4,415. A tolerância 1,4 é escolha explícita do projeto, não garantia ou lei da literatura. A meta de precisão da média é outro cálculo: h=t×CV_jobs/√J≤5%, por condição, IC95% individual. Aumentar N dentro do mesmo job não substitui replicação entre alocações.

Exemplo v3 preservado: Cidia, 1 KiB/pageable/D2H/K1,N30/J3: média 0,007399544ms; desvio entre médias 0,000650954ms; CV 8,7972%; h 21,85%. Mantido esse CV, J15 projeta h 4,872%. A grande sensibilidade com J3 impede tratar 15 como orçamento final. Fonte: `manuscript/fundamentacao-20261026/`.

A escolha formal compara J(N)×[custo de início+N×custo da grade], além de distribuição, sequência, dependência e estabilidade. Fontes e pressupostos: `FUNDAMENTACAO-AMOSTRAGEM.md`. Não existe quantidade exata capaz de garantir de antemão o IC futuro em todas as condições.

## Roteiro e ritmo

Não ler as onze linhas da tabela de J. Explicar a amplitude e os cinco casos sem projeção. Não ler as notas técnicas durante a fala. A divisão abaixo soma **9min20s**, com 40s de margem; não é um ensaio humano já realizado.

| Slide | Assunto | Tempo | Acumulado |
|---|---|---:|---:|
| 1 | Objeto e escopo | 30s | 0:30 |
| 2 | Comparativo: execução | 60s | 1:30 |
| 3 | Comparativo: validação e Git | 55s | 2:25 |
| 4 | Memória e chamadas | 50s | 3:15 |
| 5 | Histograma Draco | 55s | 4:10 |
| 6 | Instrumento e emendas | 55s | 5:05 |
| 7 | Precisão e modelos | 65s | 6:10 |
| 8 | J histórico por configuração | 80s | 7:30 |
| 9 | Piloto, progresso e Slurm | 65s | 8:35 |
| 10 | Etapa 2 → Etapa 3 | 45s | 9:20 |

## 1. Objeto e escopo — 30s

O estudo mede o custo de transferir dados entre RAM e GPU. A pergunta é como volume, memória do host, direção e número de chamadas se associam ao tempo até conclusão. Vou mostrar o que avançou desde a proposta, os limites encontrados e como planejamos a coleta final.

## 2. Comparativo: execução — 60s

A proposta não foi substituída. Executamos as onze configurações, incluindo Draco e Sirius, usando CUDA nas NVIDIA e HIP nas AMD. O cruzamento dos quatro fatores gera 160 condições por configuração. Também conferimos tempo e banda: a banda é calculada a partir do mesmo tempo, portanto não é uma segunda evidência independente.

## 3. Comparativo: validação e Git — 55s

Os resultados obrigaram a rever a suficiência da amostra e a força do teste de integridade. Os modelos quantitativos também foram testados fora dos jobs usados no ajuste. Houve um problema de continuidade: o PDF e os slides entregues coincidiam com a tag, mas partes do Git do tar descreviam desenhos antigos. Corrigimos a entrada atual e arquivamos o histórico para evitar que uma retomada escolha o plano errado.

## 4. Memória e chamadas — 50s

Nas onze campanhas suplementares, pinned apresentou menor média em 61 a 80 dos 80 pares por plataforma. Para o mesmo volume, mais chamadas foram mais lentas em 114 a 120 dos 120 contrastes. Isso sustenta duas tendências descritivas, com exceções. Não permite afirmar que pinned sempre ajuda nem que identificamos isoladamente um efeito causal da GPU.

## 5. Histograma Draco — 55s

Este histograma vem de trinta tempos reais no Draco. Vinte e nove ficam na primeira classe e um chega a aproximadamente 0,601 milissegundo. A média sobe para 0,0826, enquanto a mediana fica em 0,0654. O extremo foi mantido. Ele mostra por que um número arbitrário de repetições pode gerar um planejamento instável; não identificamos a causa desse pico.

## 6. Instrumento e emendas — 55s

No teste adversarial, o verificador antigo aceitou 22 falhas injetadas por backend; o protótipo forte detectou as mesmas 22. Os controles passaram. Isso identifica uma fraqueza do teste, sem provar que as cópias antigas estavam erradas. A versão limpa foi depois validada com uma matriz maior. Também registramos a janela real e o aquecimento real, mantendo os resultados históricos separados da nova preparação.

## 7. Precisão e modelos — 65s

A meta de precisão foi verificada entre médias de jobs. Nenhuma das seis plataformas com três jobs cumpriu as 160 condições; o melhor caso teve 139. N30 significa trinta observações por condição dentro de cada job. J mede alocações. Um job sozinho não estima a variação entre alocações. Os modelos globais também falharam: o linear previu tempos não positivos e o logarítmico teve erros medianos de aproximadamente 54 a 64 por cento.

## 8. J histórico por configuração — 80s

Aqui estão as projeções históricas para as onze configurações. Elas variam de vinte a sessenta e três jobs onde há três alocações comparáveis; nas demais não temos projeção segura. Não são jobs que faltam nem uma garantia. A conta relaciona a dispersão entre médias de jobs, a confiança e o erro de cinco por cento. Usamos a pior condição e uma sensibilidade de variância de vinte por cento. Como o instrumento mudou, esses números precisam ser recalibrados para v3.

## 9. Piloto, progresso e Slurm — 65s

O piloto foi revisto para vinte jobs por configuração, totalizando 220. Esse é o orçamento inicial para estimar variância e custo, não a amostra final suficiente. No recorte há 15 completos, sem jobs restantes na fila. O critério declarado limita o limite superior do desvio a 1,4 vezes o desvio observado, sob normalidade; com vinte jobs ele fica em 1,37. O tempo Slurm considera o job inteiro. Draco completou duas execuções em cerca de 22 minutos e 42 segundos; o próximo limite calculado é 30 minutos. Isso não impede a entrega parcial da Etapa 2.

## 10. Etapa 2 → Etapa 3 — 45s

A Etapa2 entrega resultados preliminares rastreáveis e validação do método, incluindo o que não funcionou. Para a final, falta concluir o piloto, fixar a amostragem antes da campanha, medir por host e avaliar precisão e modelos por regimes. Os dados, fontes e cálculos estão preservados para retomada e reprodução. A IA auxiliou o trabalho; a interpretação e a defesa continuam sendo responsabilidade do autor.

## Perguntas que não podem mudar a conclusão

**As cópias históricas falharam?** Não foi demonstrado. Foi demonstrado que o teste antigo podia aceitar falhas injetadas. Os tempos diagnósticos estão fora do benchmark.

**O que foi corrigido no Draco?** O timeout de 20min foi preservado. Duas tentativas sob teto de 60min completaram em 22min42s/22min41s. O próximo limite calculado é 30min, incluindo duração completa, predição individual de 99%, reserva de 120s e arredondamento de 5min. Não foi ainda validada uma execução sob teto de 30min; fila é prazo de calendário separado.

**Podemos encerrar alguma GPU?** A cobertura técnica existe em todas as onze, mas nenhum host foi declarado cientificamente encerrado por apenas terminar jobs. A suficiência de precisão da campanha final ainda deve ser avaliada.

**Como reproduzir?** Extrair o `.tgz` validado e executar `python3 scripts/reproduzir_candidata_etapa2.py --out DESTINO_NOVO`, com dependências declaradas. Isso confere hashes, 3.200 médias, 33 figuras, tabelas,séries nativas e evidência v3; não repete fisicamente as GPUs nem todos os scripts R históricos.

**Por que só dois gráficos no deck?** Dez minutos exigem uma seleção. Os outros gráficos, ECDFs, sequência e dispersão estão nos cadernos, gerados das observações completas; não foram descartados nem convertidos em apêndices extras.

Referências completas por slide estão em `apresentacao-10min-20261026/notas.json` e nas notas do PPTX. Revisão/ensaio do autor e Moodle continuam identificados separadamente.
