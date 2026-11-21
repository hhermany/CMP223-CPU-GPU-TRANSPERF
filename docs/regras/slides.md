# Apresentação final: identidade visual e roteiro

**Regra principal:** a apresentação final **parte do deck da Etapa 2**
(`presentation/etapa2-final/CMP223-Etapa2-Apresentacao.pptx`), que vem da linha visual da Etapa 1. Não se cria
identidade nova. Mudam o conteúdo e o número de slides; o visual não muda. Uma versão feita do zero, com outras
cores e outro layout, foi rejeitada pelo autor em 21/11.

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
  - abaixo, o título em negrito, escuro, com uma frase que já diz a mensagem.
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

1. **Capa:** a pergunta de pesquisa, a pergunta da E3 (qual host copia mais rápido) e o take away.
2. **Ambiente e DOE:**
   - tabela dos 11 hosts, do pior para o melhor enlace;
   - fluxo do job;
   - 160 condições, N = 30, J por host.
3. **Verificação das medidas:** taxa de rejeição, as duas campanhas e o que isso garante.
4. **Resposta central:** ranking em tempo com IC, eixo a partir do zero, líder por faixa de tamanho.
5. **Forma das medidas:** histograma, média × mediana e robustez do ranking.
6. **Pinned × pageable e fracionamento:** diferença no mesmo job; recomendações com número.
7. **Dificuldades e soluções:** obrigatório, porque a E2 tirou 0 aqui.
8. **Take away e recomendações:** as mesmas do slide 1, com o comando de reprodução.

## Limites de conteúdo

- Pouco texto, leitura confortável no projetor: corpo ≥ 14 pt e título ≥ 24 pt.
- Cada slide responde a um requisito ou à pergunta. Uma lista de anomalias sem ligação com a pergunta não entra.
- Todo número vem dos CSVs de `entrega-e3/tabelas/` e é gerado por script. Nenhum número digitado à mão.
- O PDF tem as mesmas páginas do PPTX.
