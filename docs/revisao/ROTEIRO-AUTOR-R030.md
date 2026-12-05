# Roteiro da parte do autor (R-030) — estado: PENDENTE, escrita do Henrique

Os trechos abaixo são a parte de autoria: interpretação, conclusões, recomendações e o item 5 da declaração de uso de
IA. Estão marcados de propósito, em azul no relatório (`\rascunho{...}`) e com `[REVISAR]` no caderno, com um rascunho
redigido pelo Claude em 03/12. Ficam marcados até o Henrique reescrever com as próprias palavras. O pacote final
recusa marcas (`PACOTE_COM_MARCAS` em `scripts/empacotar_etapa3_final.sbatch`); o pacote de 05/12 foi gerado com
`CMP223_ACEITA_MARCAS=1` só para validar a reprodução.

**Regra para escrever:** nenhum número digitado. No relatório use as macros (`\nFaixasLider`, `\nMFErroSeis{}`...);
no caderno, `` `r nm("nFaixasLider")` ``. Os valores atuais estão entre parênteses, só para referência (build 843385).
Escreva "diferença não detectada", nunca "empate". Toda afirmação diz a base: campanha 3, jobs aprovados.

**Depois de escrever:** tirar `\rascunho{` e o `}` que fecha o bloco; tirar `[REVISAR]`; avisar o Claude, que compila,
roda os quatro validadores, gera o pacote final sem `CMP223_ACEITA_MARCAS` e pede a revisão independente.

## Relatório (5 blocos)

| # | Onde | O que o trecho precisa dizer |
|---|---|---|
| 1 | `report/sections/05a-ranking-hosts.tex`, linha 29 (forma das medidas) | Por que a cauda fica à direita (há um piso: custo fixo + bytes/banda; interferência só aumenta o tempo); por que a média foi o estimador principal e a mediana vai junto; o que muda para quem usa a GPU. Números: `\nAssimetricas` (1.356) de 1.760 com assimetria > 1; líder igual pela média e pela mediana em `\nLiderIgualMediaMediana` (157) de 160 |
| 2 | `report/sections/07-conclusoes.tex`, linha 2 (conclusões) | Resposta direta à pergunta (ver lista abaixo) |
| 3 | `07-conclusoes.tex`, linha 5 (recomendações) | O que fazer na prática: agrupar cópias pequenas; quando usar pinned; medir em vez de usar a ficha técnica; comparar n½ com o tamanho da chamada |
| 4 | `07-conclusoes.tex`, linha 14 (lição de método) | O que o projeto ensinou sobre planejar e medir (piloto, réplica = job, regras antes da coleta, empacotamento com hash) |
| 5 | `report/sections/09-uso-de-ia.tex`, linha 7 (item 5, em 1ª pessoa) | Só afirme o que você fez de fato: ler o relatório, reescrever a interpretação, conferir números, aprovar planos e números de jobs |

### Seção 7: o que a conclusão tem de responder (pedido do revisor)

1. **Host líder em cada faixa** (K = 1, jobs aprovados): pinned CPU→GPU `\nFaixasLider` (Poti2 de 1 a 64 KiB; Tupi4
   em 256 KiB; Grace2 de 1 a 16 MiB; Sirius de 64 a 256 MiB); pageable CPU→GPU `\nFaixasLiderPag`; pinned GPU→CPU
   `\nFaixasLiderPinDtoH`; pageable GPU→CPU: Tabela de líderes (Tabela 3) e slide 1. Nunca lideram:
   `\nNuncaLideramLista`. Contagem: `\nLideresLista`.
2. **Quando a diferença não foi detectada:** o líder se distingue do 2º em `\nLiderDistinguivel` (134) das 160
   condições; nas outras `\nLiderNaoDistinguivel` (26), diferença não detectada (Welch, Holm nos 55 pares). Casos:
   slide 1 (Poti2 e Tupi4 nas cópias pequenas; Lunaris, Poti2 e Tupi4 em 256 KiB pageable GPU→CPU).
3. **Pinned × pageable:** em 256 MiB, pinned economiza de `\nGanhoPinnedHtwoDMin` a `\nGanhoPinnedHtwoDMax` ms
   (CPU→GPU); nas cópias pequenas a pageable é mais rápida por `\nPageableVenceMin` a `\nPageableVenceMax` µs (até
   16 KiB, nas NVIDIA).
4. **H2D × D2H:** os líderes mudam com a direção nos tamanhos grandes (Lunaris lidera GPU→CPU de 1 a 256 MiB pinned;
   Grace2 e Sirius lideram CPU→GPU). A figura G2 (direção) e a Tabela 3 dão os casos.
5. **Efeito de K (granularidade):** dividir 1 KiB em 64 chamadas custa de `\nFracUmKiBMin` µs (`\nFracUmKiBMinHost`) a
   `\nFracUmKiBMax` ms (`\nFracUmKiBMaxHost`); K maior é mais lento que K = 1 em `\nHolmGranMaisLento` (1.310) de
   `\nHolmGranTotal` (1.320) comparações (Holm). O custo de cada chamada α da ficha (modelo de 3 parâmetros) vai de `\nAlfaMin` a `\nAlfaMax` µs entre as
   configurações; no modelo final, α depende do tamanho do pedaço (slide 5).
6. **O que o modelo explica e o que não explica:** t = c0 + α(B/K)·K + B/β erra `\nMFErroSeis`% nos jobs fora do
   ajuste (3 parâmetros `\nMFErroHockney`%, ANOVA `\nMFErroAnovaUm`%); pior configuração `\nMFPiorConf`
   (`\nMFPiorErro`%). Não explica a causa do degrau do custo por chamada nem as diferenças entre hosts (sistema
   completo).
7. **Limitações que impedem conclusões causais:** comparação entre sistemas completos (GPU, CPU, enlace, driver mudam
   juntos); Cidia é associação com o caminho DMA, com confundidores não isolados; sem acesso administrativo ao IOMMU,
   uncore e PCIe; estimativas valem para os jobs aprovados (sensibilidade: `\nSensCondAcimaUm` de 1.760 combinações
   mudam mais de 1%).

## Caderno `entrega-e3/caderno/caderno-e3.Rmd` (20 marcas)

| Linha | Bloco | Pergunta-guia |
|---|---|---|
| 19 | comentário de cabeçalho | Tirar ou trocar por "Interpretação do autor" quando todos estiverem reescritos |
| 50 | visão geral dos hosts | O que a ordem dos hosts já antecipa? |
| 94 | verificação e reprovados | Por que Saude reprova mais (`nVerPorHost`)? O que é deriva dentro do job? |
| 107 | aquecimento | O efeito da 1ª repetição (`nAqTaxaRepUm` contra `nAqTaxaOutras`%) muda o líder? (`nAqLiderIgual` de 160) |
| 130 | forma das medidas | Por que média e não mediana? |
| 153 | ranking por tamanho | Quem lidera em cada faixa e por quê (custo fixo × banda) |
| 178 | líder × 2º | Em quantas o líder se distingue (`nLiderDistinguivel`)? |
| 194 | boxplot | O que o boxplot mostra que a média com IC não mostra? |
| 213 | bimodalidade | Os dois picos invalidam a média? (`nPicosTotal` condições, `nPicosAnterior` explicadas pela cópia anterior) |
| 227 | configuração média | Por que não descrever uma "máquina média"? (`nConfMediaSemHost`) |
| 245 | pinned × pageable | A partir de que tamanho pinned compensa? |
| 253 | NUMA (Grace2) | O que muda com a CPU no soquete oposto? (`nNumaPagCpuZeroGraceDois` × `nNumaPagLocalGraceDois`) |
| 261 | α, β, n½ | O que cada parâmetro significa para quem programa? |
| 305 | resíduos do modelo de 3 parâmetros | O que a forma dos resíduos indicou? |
| 342 | modelo final | O que o modelo explica e com que erro? |
| 358 | testes que não confirmaram | O que se aprende de uma hipótese não confirmada? |
| 362 | Take away | Uma frase que responda à pergunta de pesquisa |
| 364 | Recomendações | Três recomendações práticas |
| 366 | Limitações | O que impede conclusão causal |
