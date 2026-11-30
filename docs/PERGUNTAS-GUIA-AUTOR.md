# Perguntas-guia para o texto do autor (29/11/2026)

O texto destes lugares é do Henrique (critério LIT: "interpretação humana"). Aqui estão só perguntas e os números que
sustentam a resposta, tirados das tabelas do build 841836 (campanha 3, jobs aprovados). Responda com as suas palavras,
em poucas frases; não precisa responder a todas as perguntas.

## 1. Relatório, seção 05a, parágrafo "Forma das medidas, média ou mediana" (marca `\rascunho` na linha 32)

- Por que o tempo de uma cópia tem cauda à direita (nunca há uma cópia "mais rápida que o hardware", mas há
  interrupções que atrasam)?
- O que significa, para quem usa a GPU, a média ficar acima da mediana?
- Por que a média continua sendo a resposta certa para o custo total? (O tempo de várias cópias se soma; a Aula 20
  diz que a escolha depende do tipo da variável, do significado do total e da forma.)
- Apoio: o líder é o mesmo pela média e pela mediana em 157 de 160 condições (`decisoes-ranking.csv`).

## 2. Relatório, seção 07, Conclusões e recomendações (hoje é rascunho de agente: assuma ou reescreva)

- Em uma frase: qual máquina copia mais rápido, e por que depende do tamanho?
- Quais 3 recomendações você daria a quem programa com GPU? Cada uma com o número e o IC. Candidatas, já no texto:
  - pinned nas cópias grandes (economiza de 2,63 a 49,5 ms em 256 MiB, CPU→GPU);
  - não dividir cópias pequenas (1 KiB em 64 chamadas custa de 207 µs a 1,31 ms a mais);
  - prender o processo à CPU do nó NUMA da GPU (Grace2: 11,2 contra 24,5 ms).
- O que você recomendaria à administração do PCAD (Beagle num slot ×8, Cidia abaixo do enlace)? Isso pode ir para o
  material complementar se faltar espaço.
- O que você aprendeu sobre avaliação de desempenho que levaria para outro trabalho?
- **Obrigatório (aula de 30/11): o modelo do experimento na conclusão.** Em uma ou duas frases: o tempo de uma cópia é
  t = c0 + α·K + B/β, em que o custo de cada chamada α depende do tamanho do pedaço B/K; o modelo prevê os jobs que não
  entraram no ajuste com erro mediano de 1,6% (contra 8,0% sem o pedaço e 19,1% de um modelo só
  estatístico). O que isso diz a quem programa: o custo de cada chamada e a banda são os dois números que importam, e o
  modelo dá os dois para cada máquina (seção 5.7).

## 3. Relatório, seção 09, item 5 (Verificação humana; marca `\rascunho` na linha 7)

- O que você leu e conferiu pessoalmente? (Por exemplo: os slides, cada figura contra a regra dos eixos, os números
  do resumo contra as tabelas.)
- Que respostas dos agentes você rejeitou ou mandou refazer, e por quê? (Exemplos registrados no caderno datado: o deck
  de 21/11 com identidade nova; o mapa de posições F9 que levava à leitura errada; os builds na campanha errada, A12;
  figuras com razão no eixo.)
- Que decisões foram só suas? (Refazer a campanha, a regra de verificação, o limite de 15 páginas, as figuras do
  corpo.)
- Como você garante que entende cada número que vai apresentar? (A cola da `entrega-e3/CONFERENCIA-FINAL.md`.)

## 4. Caderno `entrega-e3/caderno/caderno-e3.Rmd`: 12 campos "Interpretação do autor"

As perguntas estão em cada campo, entre colchetes. Ordem sugerida, da mais importante para a menos:

1. Seção 4 e 4b (ranking e competição): a resposta à pergunta da E2, por faixa de tamanho.
2. Seção 6b (diferenças no mesmo job): quando vale pinned, quanto custa dividir.
3. Seção 5b (dois picos): a média vale? por que a mediana vai ao lado?
4. Seção 3 (verificação): o que os jobs reprovados ensinam (Saude e Blaise com deriva).
5. Seção 7 e 7c (modelo e testes registrados): o que um teste que não confirma ensina.
6. As demais (forma, boxplot, configuração média, NUMA, conclusão e limitações).

Para escrever: abra o `.Rmd` num editor, troque o texto entre `_[` e `]_` pelo seu, e me avise. Eu rodo o build, que
renderiza o HTML com o seu texto.
