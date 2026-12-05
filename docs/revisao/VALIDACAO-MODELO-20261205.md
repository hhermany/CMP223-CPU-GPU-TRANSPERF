# Validação do modelo do experimento — 05/12/2026

Pergunta do Henrique: o modelo está adequado e validado, dentro das boas práticas e do que foi ensinado (Aulas 23–25, Jain cap. 14–15)?

**Veredito curto.** O modelo `t = c0 + Σ α_s·K·[B/K ∈ s] + B/β` (6 classes de pedaço, WLS com peso 1/t², um ajuste por host × memória × direção, inferência por job) está **adequado para as NVIDIA** (erro mediano 1,4% fora do ajuste) e é **uma aproximação para as AMD** (5,8%), por causa de um caminho próprio do HIP para cópias pequenas que o modelo não tem termo para representar. Ele se sustenta em outras divisões dos jobs e prevê **uma campanha independente** (28/10) com 1,7% de erro, contra um piso de 0,8% (a própria média de cada célula da campanha final). As limitações encontradas foram corrigidas no texto ou declaradas; nenhuma muda as conclusões.

Base: campanha final, todos os jobs (a sensibilidade aos aprovados está na Seção C de sensibilidade); validação externa: campanha de 28/10, 406 jobs. Script: `entrega-e3/R/validacao_modelo.R` (no pipeline `construir.sbatch`), saídas `entrega-e3/tabelas/modelo-validacao-*.csv` e `V1-validacao-modelo-por-host.pdf`; macros `nMV*` em `numeros.tex`.

## Checklist (Aulas 23–25 / Jain) com evidência

| # | Item ensinado | Verificação feita | Resultado | Situação |
|---|---|---|---|---|
| 1 | Modelo derivado do conhecimento do sistema | Termos: custo fixo c0, custo por chamada α dependente do tamanho do pedaço, banda β. Conferência física: β fica abaixo da banda do enlace em todas as 44 configurações (29% a 89% do enlace; 0 acima) | Coerente | OK |
| 2 | Validação fora da amostra | Ajuste nos jobs ímpares, previsão dos pares (a do relatório): 1,55% | Erro pequeno | OK |
| 3 | Robustez da divisão | Pares→ímpares 1,58%; 5 dobras por job dentro do host 1,56% | Mesma ordem | OK (novo) |
| 4 | Validação externa | Modelo da campanha final prevendo a de 28/10: 1,73% (NVIDIA 1,60%, AMD 5,01%); piso 0,82% | Prevê outra campanha | OK (novo) |
| 5 | Erro por subgrupo (não esconder onde erra) | NVIDIA 1,4%, AMD 5,8%; pior configuração declarada; Lunaris HIP pinned CPU→GPU K=1: 41,4–41,7 µs até 16 KiB e 14,7 µs em 64 KiB | AMD é aproximação | Declarado no texto (novo) |
| 6 | Linearidade (resíduo × x) | Painéis M10–M12 e 44 painéis por configuração | Sem curvatura sistemática nas NVIDIA; desvio nas AMD em pedaços pequenos (item 5) | OK/declarado |
| 7 | Homoscedasticidade / pesos | CV entre jobs: 1,74% em células pequenas, 0,12% em grandes → variância relativa não é constante; 21 das 44 configurações com escala-locação inclinada. Refeito com peso 1/variância medida: 1,32% | Hipótese do peso é aproximada, conclusão não muda | Declarado (novo) |
| 8 | Normalidade (QQ) | QQ do ajuste final | Caudas pesadas → inferência não usa normal: CR1 por job + bootstrap de jobs inteiros (4000) | OK |
| 9 | Independência (resíduo × ordem) | 11 painéis por ordem de execução; teste de tendência temporal por célula na campanha de 28/10 (com início dos jobs) | 0 configurações com tendência; 0 com dependência | OK (novo teste) |
| 10 | Unidade de inferência | Jobs como unidade (média por job), Wald F(q, G−1) com vcov agrupado | Correto; poucos clusters em Blaise (9) e Sirius (12) | Ressalva declarada |
| 11 | IC × intervalo de previsão | Cobertura do IP95% nos jobs de validação: 93,9% (85,3% a 100% por configuração) | Próximo do nominal | OK (novo) |
| 12 | Parcimônia (AIC / F aninhado) | 3 → 6 classes por Wald; AIC só descritivo (supõe independência). Um α por pedaço (13 classes): 1,33%, mesma ordem que 6 classes (1,56%) | 6 classes mantidas; critério escrito | OK |
| 13 | Multicolinearidade | Correlação entre estimativas até 0,99 (c0 com α da menor classe); mas metades dos jobs dão β com diferença ≤1% e α ≤7% | Estimativas estáveis; c0 sozinho não interpretável | Declarado (novo) |
| 14 | Interpretação dos coeficientes | c0 negativo em 5 das 44 configurações (ex.: Poti2 pinned CPU→GPU, −0,027 µs, IC −0,050 a −0,004) | Só c0+α tem leitura física (latência de uma chamada: 3,3 a 41,0 µs) | Texto corrigido (novo) |
| 15 | Extrapolação | Faixa: 1 KiB a 256 MiB, K de 1 a 64; texto não extrapola | OK | OK |
| 16 | R² | Não reportado como prova de qualidade (Aula 24: R² alto não valida modelo) | Erro de previsão no lugar | OK |
| 17 | LOESS só exploratório | Usado só em diagnóstico, nunca em conclusão | OK | OK |
| 18 | Reprodutibilidade | Todos os números do modelo saem de `sbatch entrega-e3/construir.sbatch`; uma reanálise independente, escrita fora do pipeline nesta verificação, bateu com os números do pipeline | OK | OK |

## Achados novos (antes não documentados)

1. **Célula estável fora do modelo no Draco3** (nas duas campanhas): pinned CPU→GPU 64 KiB com K=4 fica 4,1× acima do previsto (4,1 em 28/10), K=16 2,2× (2,2); pageable CPU→GPU 256 KiB com K=4 2,0× (2,1). Não é ruído: repete entre campanhas. Declarado em C (validação adicional).
2. **Mudança entre campanhas no Draco3** pageable CPU→GPU 64 KiB (K = 1, 4, 16): a campanha final é 3,0 a 4,9 vezes a média de 28/10. Única mudança desse porte; registrada.
3. **Classe "1 KiB" é "até 1 KiB"**: inclui pedaços de 16 B a 1 KiB. Rótulo corrigido em figura (≤1), relatório, caderno e slides.

## Correções aplicadas (commit desta verificação)

- `entrega-e3/R/validacao_modelo.R` novo, chamado por `construir.sbatch`; macros entram por `numeros.R`.
- Relatório: Seção 5 resume o erro por fabricante e a validação externa; complementar ganha a seção "Validação adicional do modelo escolhido" (figura V1); exemplo do Poti2 diz que c0 é negativo e sem leitura física sozinho; classe "até 1 KiB".
- `modelo_final.R`: rótulo "≤1" e c0 do exemplo com 3 casas (antes "−0,00").
- Caderno: tabela e figura da validação adicional.
- Slide 8: "erro 1,4% (NVIDIA), 5,8% (AMD) fora do ajuste; 1,7% em outra campanha".

## Limitações que ficam (declaradas)

- AMD: aproximação (5,8%); um termo para o caminho de cópias pequenas do HIP exigiria um modelo por runtime, fora do escopo e sem dados de outra AMD com HIP diferente.
- Peso 1/t² é aproximado; peso pela variância medida melhora o erro (1,32%) sem mudar conclusões. Mantido 1/t² por simplicidade e por já estar validado.
- CR1 com 9–12 clusters pode subestimar o erro-padrão em Blaise e Sirius.
- A interpretação desses resultados (conclusão e recomendações) é parte do Henrique: os `\rascunho` e `[REVISAR]` continuam marcados.

## Pedido ao revisor (Codex)

Verificar de forma independente: (a) que as validações reproduzem a partir dos dados brutos; (b) que nenhum número do texto foi digitado à mão; (c) se algum item do checklist acima ficou sem evidência suficiente; (d) se as frases novas do relatório e do slide 8 estão corretas e com base declarada.
