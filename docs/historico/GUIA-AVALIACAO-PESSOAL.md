# Guia para escrever a avaliação pessoal (OPIN, peso 4 de 20) e a revisão do uso de IA

O rascunho está em azul em `report-etapa2/sections/10-andamento.tex` (parágrafo "O que as medições me ensinaram")
e em `report/sections/09-uso-de-ia.tex`. Use este guia para trocar o rascunho pelas suas palavras. Basta uma ou duas
frases por pergunta: o professor quer a sua leitura, não um resumo do relatório.

## Perguntas, com os fatos para apoiar a resposta

1. **O que você esperava antes de medir, e o que mudou?**
   - Fato: a mesma GTX 1080 Ti deu 3,2 GB/s no Beagle e 12,0 no Saude.
   - Fato: nas NVIDIA, a memória paginável foi até 13% mais rápida em H2D de até 16 KiB.
   - Pergunta para você: o que te surpreendeu mais?
2. **O que o piloto te ensinou sobre planejar um experimento?**
   - Fato: o piloto de 220 jobs definiu J por host, e a meta foi atingida em 99,4% das combinações.
   - Fato: a errata do custo trocou N = 100 por N = 30.
3. **Registrar a previsão antes valeu a pena?**
   - Fato: a previsão de 12 GB/s no Cidia falhou e levou ao diagnóstico.
   - Fato: a regra do Lunaris não detectava o próprio job lento e virou um desvio declarado.
4. **O que você faria diferente?** Ideias:
   - fixar a CPU no nó NUMA da GPU desde o início;
   - usar níveis de volume mais finos entre 16 KiB e 4 MiB;
   - medir a cópia pela CPU junto com a transferência;
   - pedir cedo aos administradores a configuração de PCIe.
5. **O que esse resultado diz a quem programa com GPU?**
   - Ideia: comparar o volume de cada chamada com o n½ da máquina.
   - Ideia: não supor que pinned é sempre melhor.
   - Ideia: fixar a CPU no soquete certo.
6. **Uso de IA: o que você revisou e decidiu?**
   - Exemplos: as decisões de cada campanha, a leitura do texto, a conferência dos números do resumo.
   - Cuidado: escreva só o que de fato fez.

## Tom

Primeira pessoa, frases curtas, um fato por frase. Evite adjetivos como "robusto" ou "significativo"; prefira o
número. É melhor admitir um erro de planejamento do que escondê-lo: isso conta a favor no critério OPIN.
