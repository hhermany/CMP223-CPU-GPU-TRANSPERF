# Apresentação final: identidade visual e roteiro

**Regra principal:** a apresentação final **parte do deck da Etapa 2**
(`presentation/etapa2-final/CMP223-Etapa2-Apresentacao.pptx`), que vem da linha visual da Etapa 1. Não se cria
identidade nova. Mudam o conteúdo e o número de slides; o visual não muda. Uma versão feita do zero, com outras
cores e outro layout, foi rejeitada pelo autor em 21/11.

## Travas fixas (autor, 04/12/2026: reclamação grave e repetida)

O deck mudou de modelo, de identidade, de título e de pergunta de um pedido para outro. Isso acaba com o trabalho do
autor e não pode se repetir. Valem para qualquer pessoa ou agente:

1. **Um deck só:** `entrega-e3/slides/CMP223-E3-Apresentacao.pptx`, gerado por `entrega-e3/slides/gerar_slides_e3.py`,
   com a identidade da E2 abaixo. Nenhum deck paralelo, nenhum modelo novo.
2. **Título fixo, o da E2:** "Medição experimental do custo de transferência entre RAM e GPURAM".
3. **Pergunta fixa, palavra por palavra, a da proposta (igual na E2 e no relatório):** "Como o custo da transferência
   RAM→GPURAM varia com o tamanho do buffer, o modo da memória host e a granularidade das cópias nas plataformas do
   PCAD, e como esse comportamento se compara à direção inversa?" Não se reescreve e não se põe outra pergunta ao
   lado. "Qual placa copia mais rápido" é um resultado dentro dessa pergunta (o fator host), não uma segunda pergunta.
4. **De 6 a 8 slides**, só com o que o trabalho de fato fez: ambiente e projeto, verificação, tempo por host, modelo,
   memória e granularidade, dificuldades, conclusão e reprodução. Nada fora do escopo da pergunta e do tratamento
   dado a ela.
5. **Mudar só o que o autor pedir.** Título, pergunta, ordem e identidade não mudam sem pedido dele. Nenhum texto de
   slide é mexido de passagem, dentro de outra tarefa.
6. **Texto humano, não receita de IA.** O autor reconhece e rejeita o padrão de slide feito por IA:
   - proibido título-pergunta chamativo e resposta de efeito: "Qual host do PCAD copia mais rápido entre RAM e GPU?",
     "Depende do tamanho da cópia", "Como medimos: um projeto fatorial em 11 hosts", "Os 11 hosts, do pior para o
     melhor enlace PCIe", "E a pergunta que faltou", "Take away: …", "Resultado central", slogans ("Pinned compensa
     no grande");
   - título de slide é um rótulo seco do conteúdo, como em artigo ("Tempo de cópia por host em 4 KiB, 1 MiB e
     256 MiB");
   - frases curtas, com o número medido e a unidade, sem adjetivo e sem prosa de enchimento. O conteúdo do take away
     continua (o professor cobra), com o rótulo "Conclusão".
7. **Trava automática:** `python3 scripts/conferir_slides.py` tem de terminar em `SLIDES_CONFERIDOS_OK` antes de o
   deck ser entregue, mostrado ou commitado. Ela confere 2 e 3 palavra por palavra, 4, o corpo ≥ 14 pt, a
   identidade (Arial, C60000, 1E1E1E) e as frases proibidas de 6.

## Identidade visual (extraída do deck da E2)

- **Fonte:** Arial em tudo.
- **Cores:**
  - texto e caixas escuras em `1E1E1E`;
  - destaque vermelho em `C60000`;
  - branco `FFFFFF`;
  - cinza claro `F2F2F2`;
  - cinzas de apoio `5A5A5A` e `555555`;
  - vermelho claro `FF8A80` só sobre fundo escuro.
- **Fundo:** cinza claro em degradê, igual ao da E2.
- **Topo de cada slide:**
  - rótulo pequeno em vermelho e maiúsculas, indicando o requisito do enunciado (ex.: "REQUISITO 1 · AMBIENTE DE TESTE");
  - abaixo, o título em negrito, escuro: rótulo seco do conteúdo, sem pergunta e sem slogan (trava 6).
- **Caixas de destaque:** fundo escuro `1E1E1E`, título da caixa em vermelho e texto branco. Exemplo: a caixa
  "Pergunta de pesquisa (a mesma da proposta)".
- **Tabelas:** cabeçalho escuro com texto branco e linhas em cinza claro; vermelho para o que importa.
- **Rodapé:**
  - à esquerda, "CMP223 — Análise de Desempenho de Sistemas Computacionais · Etapa 3";
  - à direita, "Henrique Hermany · PPGC/UFRGS";
  - logo do INF no canto inferior direito;
  - faixa vermelha embaixo com "n/8".
- **Notas do apresentador** em cada slide, com "TEMPO SUGERIDO" e a fala.

## Roteiro (10 minutos, no máximo 8 slides, sem apêndice)

1. **Capa:** título e pergunta de pesquisa fixos (travas 2 e 3) e a conclusão em números.
2. **Ambiente e DOE:**
   - tabela dos 11 hosts, na ordem do enlace;
   - fluxo do job;
   - 160 condições, N = 30, J por host.
3. **Verificação das medidas:** taxa de rejeição, as duas campanhas e o que isso garante.
4. **Tempo por host:** em tempo com IC, eixo a partir do zero, 1º grupo por tamanho e memória.
5. **Forma das medidas:** histograma, média × mediana e robustez do ranking.
6. **Pinned × pageable e fracionamento:** diferença no mesmo job; recomendações com número.
7. **Dificuldades e soluções:** obrigatório, porque a E2 tirou 0 aqui.
8. **Conclusão e reprodução:** a mesma conclusão do slide 1, as recomendações e o comando de reprodução.

## Limites de conteúdo

- Pouco texto, leitura confortável no projetor: corpo ≥ 14 pt e título ≥ 24 pt.
- Cada slide responde a um requisito ou à pergunta. Uma lista de anomalias sem ligação com a pergunta não entra.
- Todo número vem dos CSVs de `entrega-e3/tabelas/` e é gerado por script. Nenhum número digitado à mão.
- O PDF tem as mesmas páginas do PPTX.
