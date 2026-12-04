# Perguntas-guia para o texto do autor (E3)

Todo o texto abaixo é do autor. O construtor só prepara as perguntas e os números de apoio: cada número já está
em `entrega-e3/tabelas/numeros.csv`, e o nome da macro aparece entre parênteses.
Prazo sugerido: até 06/12. Assim sobra tempo para a revisão, o pacote e o ensaio.

## 1. Relatório, Seção 5.1: o bloco `\rascunho` sobre média e mediana

- Por que o tempo de cópia tem cauda à direita? Pense no que só pode atrasar uma cópia, e nunca adiantá-la.
- Em quantas condições o líder é o mesmo pela média e pela mediana (`nLiderIgualMediaMediana`)? Isso muda a resposta?
- Por que a média, e não a mediana, é a estimativa principal? Lembre o critério da Aula 20: o total tem significado.

## 2. Relatório, Seção 7: conclusões e recomendações (critério CONCL, peso 4)

- **Take away numa frase:** qual host copia mais rápido? Use `nFaixasLider` (líder por faixa de tamanho) e
  `nNuncaLideramLista`.
- **Hipóteses:** H1 (granularidade), H2 (pinned mais rápida), H3 (regimes por tamanho). Para cada uma:
  - resistiu ou foi refutada, e com que número (`nHolmGranMaisLento` de `nHolmGranTotal`; `nHolmHdoisKUm` de
    `nHolmHdoisKUmTotal`);
  - o que mudou em relação à proposta.
- **Recomendações práticas:** as 6 do texto atual estão em macros. Mantém as 6? Qual é a mais útil para quem programa?
- **Limitações:** o que tu dirias que o estudo não permite concluir? Pontos de partida:
  - sistemas completos, e não GPUs isoladas;
  - o Cidia abaixo do enlace, sem causa identificada;
  - R1 reprova pela significância da tendência, não pelo tamanho dela.
- **Modelo (Aulas 23 a 25):**
  - os resíduos (Figuras M1 a M4 do material complementar) sustentam o uso dos IC?
  - a interação com o host foi necessária (`nModInteracaoAICMenor` de 4): o que isso diz sobre ler o ranking por condição?
  - (anotações de 23/11 e 25/11) Se algum host mostra resíduo em curva, em funil ou com tendência pela ordem (M1, M3 e M4),
    o que explica: falta um fator (ex.: o regime da pageable), faltou controle (afinidade, estado do nó) ou a forma do
    modelo está errada? Onde há funil, qual condição é o "bom" e qual é o "ruim", e por quê?
  - Quais fatores "conversam entre si" (`nAlocInteracoesTop`) e o que isso significa para quem programa?

## 3. Relatório, Seção 9: uso de IA (exigência do enunciado, seção 5.3: os 6 itens)

1. Quais agentes e modelos foram usados?
2. Em que condições: autonomia plena ou passo a passo, e em que partes?
3. Que dados foram fornecidos (repositório, dados brutos, materiais da disciplina)?
4. Que critério tu usaste para aceitar, rejeitar ou editar uma resposta? Dá um exemplo real de rejeição.
5. Como foi a verificação humana (o que tu conferiste com os próprios olhos)?
6. Quais seções, códigos e resultados foram produzidos com IA?

**Decisão tua:** o texto atual nomeia duas ferramentas de IA. Isso conflita com a regra "nada no Git mostra que duas
IAs foram usadas", e o enunciado pede que o agente seja identificado. Diz qual redação vale.

## 4. Caderno `entrega-e3/caderno/caderno-e3.Rmd` (critério LIT, peso 4)

Campos "Interpretação do autor" nas seções 2, 3, 4, 5, 6, 7, 7b e 8. Em cada campo, 2 ou 3 frases bastam: o que
o resultado logo acima mostra e o que isso significa para a pergunta. O professor tirou nota da E2 por falta do .Rmd;
na E3 ele avalia a interpretação humana nele.

## 5. Apresentação (tua)

- Resposta pronta e ensaiada para "qual placa copia mais rápido?": por faixa de tamanho, com o tempo e o IC.
- Slide de dificuldades: problema, solução e arquivo que comprova (DIFF teve nota 0 na E2).
- Declaração de uso de IA também nos slides.

## 6. Repositório

- No GitHub, o branch padrão `main` está parado em 11/09. Decide: fazer o merge de `etapa3` em `main` ou mudar o
  branch padrão para `etapa3`.
