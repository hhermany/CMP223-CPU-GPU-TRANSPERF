# Defesa da evolução do experimento

Deck ativo: `PROJETO.json`,17 slides principais e12 apêndices. A duração precisa ser ajustada ao tempo informado pelo professor; nenhum ensaio foi declarado realizado. Fonte das contas: `FUNDAMENTACAO-AMOSTRAGEM.md`.

## Linha da apresentação

Executamos o desenho proposto, preservando onze configurações. Os dados mostram efeitos condicionais de memória/chamadas e dificuldades reais de precisão, instrumentação e modelagem. A Etapa2 corrige essas escolhas com evidência e estabelece o que precisa ser fechado na final.

| Slide | O que explicar |
|---|---|
| 1–2 | Custo de mover dados antes do processamentoGPU; cópiaRAM↔GPU, K chamadas e espera final. Não é leitura de arquivo ou DMA isolado. |
| 3–4 | Quais compromissos da proposta foram executados e quais precisaram de revisão. |
| 5 | Pinned menor em61–80/80 pares e K>1 mais lento em114–120/120 contrastes por host; descrições com exceções, não leis universais. |
| 6 | Extremo preservado, escolha pós-coleta do exemplo de maior CV, sensibilidade de bins/ECDF. Não identificar uma causa sem evidência. |
| 7 | Nenhuma das seis plataformas históricas J3 atingiu a meta em todas as 160 condições. |
| 8–9 | Fraqueza do verificador, falhas injetadas, v3 limpo e emendas de janela/warm-up/N/J. Não alegar falha física histórica. |
| 10 | B/K quantitativos,5.760 previsões em jobs retidos e inadequação dos dois modelos globais. |
| 11 | 160 tratamentos; N observações internas; J médias de jobs; casos funcionais separados. |
| 12 | ExemploCidia:CV8,797%; J3 dá21,85%; J15 projeta4,872%; incerteza do piloto leva a sensibilidade323. Portanto ainda não sabemos que15 bastam. |
| 13 | PilotoJ20/N30: orientação de Kalibera/Jones e critério declarado para dispersão. O número não é a amostra final; escolher N/J pelo custo e precisão. |
| 14 | Onze configurações; cenários históricos não são jobs restantes ou dimensionamentov3. |
| 15 | Tempo de cópia não dimensiona sozinho o Slurm: preparação/verificação dominam boa parte da duração. Mostrar observado versus solicitado e a situação Draco. |
| 16 | Recorte operacional de12jobs preservados, datado; plano revisto e o que falta implementar. Não usar o slide como fila ao vivo. |
| 17 | Rastreabilidade, responsabilidades/IA e entrega final: campanhas fixadas, incerteza real, regimes/interações e recomendações com alcance. |

## Respostas que precisam estar prontas

**Por que tantos jobs?** A unidade para o IC é a média da alocação. Aumentar N reduz uma parcela da variação; não elimina a variação entre alocações. A necessidade depende da dispersão, da meta e do custo, não de haver nove modelos ou de uma regra universal de30.

**Por que20 no piloto?** A §9.1 de Kalibera/Jones sugere 20/30 inicialmente. Nosso critério adicional usa o limite95% do desvio: fator≤1,4 exige19 sob normalidade, arredondado20. A tolerância é uma decisão declarada nossa. Não valida pressupostos ou garante a campanha final.

**Por que manter N30 inicialmente?** Orientação de experimento inicial viável, série para diagnósticos e dados existentes. O N formal será avaliado pelo custo total, sem promover prefixos exploratórios a novos experimentos. No exemploCidia, reduzirN10 pode exigir mais jobs e mais horas totais.

**Qual é o J final?** Ainda não está fechado para v3. Há fórmula, critério e piloto definidos; a tabela v2 e o exemploJ15 não provam suficiência. A parcial precisa demonstrar esse progresso sem simular uma conclusão que depende da campanha futura.

**Como chegamos a30min em Draco?** O timeout20min foi preservado. Duas tentativas com teto60min completaram em22min42/41s. A predição superior99% deu1389,06s; +120s e arredondamento5min resulta30min. É uma estimativa condicional do mesmo workload, sem incluir fila ou garantir ausência de falhas.

**Por que IC95%/5%?** É o compromisso de precisão individual da proposta. Não é obrigação de Jain ou probabilidade de todas as 160 condições simultaneamente estarem corretas.

**O histograma satisfaz o checklist?** Mostra probabilidade por classe, bins explícitos, unidades e extremo. A aparência é sensível ao N/binning; ECDF e sequência acompanham. Médias/IC têm N/J e estimando identificados.

**Quando encerramos um host?** Coleta fixada executada, validade técnica examinada, ICs/contrastes e eventual insuficiência relatados. Não remover condições difíceis nem continuar até sair um resultado conveniente.

Antes de apresentar, localizar o CSV de uma figura, refazer uma conta de J, explicar janela/warm-up e distinguir o que é observado, projetado e pendente. Revisão humana e envio ao Moodle não foram realizados pelo agente.
