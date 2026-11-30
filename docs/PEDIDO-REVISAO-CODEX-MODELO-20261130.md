# Pedido de revisão ao Codex: o modelo do experimento (30/11/2026)

Contexto: na aula de 30/11 (Aula 25, modelos lineares múltiplos), o professor disse que construir o modelo do
experimento é o mais importante da disciplina, que será cobrado na Etapa 3 e que tem de estar na conclusão. Material:
`aula25-modelos-lineares-pt-br.pdf` (slides 16 a 31) e as anotações do autor (`AULA 30-11`: retirar do modelo os termos
sem asterisco e refazer a ANOVA; um modelo por métrica; `purrr`/`map`; heterocedasticidade, slide 21; LOESS não é
modelo). Peça nova: `entrega-e3/R/modelo_final.R`, no build; texto em `report/sections/05-resultados.tex` (seção 5.7,
"O modelo do experimento"), resumo, Figura M9 (corpo), M8 (complementar), caderno 7b e slide 5.

Revisar e registrar achados em `~/cmp223-revisao/ACHADOS.md` (R-021 em diante):

1. **Contas.** Reexecutar `modelo_final.R` nos dados do build e conferir `modelo-final-anova.csv`,
   `modelo-final-comparacao.csv`, `modelo-final-coeficientes.csv` e as macros `nMF*` do texto.
2. **Poda.** Com 68 mil médias de job, todos os termos da ANOVA saem com `***`. O texto poda pela fração da variação
   (1% e 0,1%), com o princípio da hierarquia. Isso está de acordo com a aula (slides 16, 25 e 26)? Há critério melhor?
3. **Escolha do modelo.** Seis classes de pedaço contra três, duas e nenhuma; o segundo regime de banda ficou de fora
   por reduzir pouco o erro (1,6% para cerca de 1,5%). O critério de parcimônia está claro e sem viés de escolha
   depois de ver o resultado? Seis classes é sobreajuste? (A validação é em jobs fora do ajuste, mas nas mesmas
   condições.)
4. **Heterocedasticidade.** Peso 1/t² nos modelos físicos e log t no estatístico: os resíduos (M8) confirmam?
5. **Interpretação física.** c0 do Poti2 não se distingue de zero; α cresce com o pedaço nas NVIDIA e cai nas AMD;
   β coerente com a banda medida (F5, ficha). O texto afirma alguma causa sem teste?
6. **Comparação justa.** A "tabela completa" (média por célula) está apresentada como referência, não como modelo?
