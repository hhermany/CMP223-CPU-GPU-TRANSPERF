# Investigação: os resíduos com forma invalidam o experimento? (26/11/2026)

Pedido do autor: não registrar só o achado. Explicar a causa e o efeito, decidir se o experimento está ruim, defender
a decisão e ajustar o que for preciso (experimento, métrica, fator ou modelo).

Arquivos desta investigação: `manuscript/etapa3-campanha3/investigacao-residuos/`. Scripts:
`analysis/forma_custo_pedaco_entre_campanhas.R`, `entrega-e3/R/custo_por_pedaco.R`, `entrega-e3/R/modelo.R` (seção 7),
`analysis/comparar_ambiente_campanhas.py`, `analysis/diff_estado_jobs.py`, `scripts/ab_versoes_benchmark.sbatch`.

## 1. O que um resíduo quer dizer neste experimento

Resíduo é medida menos previsão. Ele mistura duas fontes que precisam ser separadas:

- **erro do experimento:** ruído de medida, deriva do nó ao longo da campanha, alocações anômalas, falta de controle;
- **erro do modelo:** o sistema faz algo que a fórmula não descreve (forma errada ou fator ausente).

Aula 24 e anotação de 25/11: se o modelo não captura os resíduos, ou o modelo é inadequado, ou faltou controle
experimental, ou um fator não foi incorporado. Os testes abaixo separam essas três hipóteses. Cada um diz qual
resultado acusaria o experimento.

| Teste | Se o problema fosse o experimento | Se o problema fosse o modelo | Resultado |
|---|---|---|---|
| T1. Resíduo × ordem de execução dos jobs (M3), 11 hosts | tendência ou ondas ao longo da campanha | nada pela ordem | nenhuma tendência; \|ρ\| ≤ 0,07 |
| T2. Verificação de cada job (R1/R2, regras registradas antes) | muitos jobs com tendência ou dependência | taxa baixa, sem relação com a forma | 57 de 485 reprovados, guardados e repostos; a média dos reprovados não difere da dos aprovados além da precisão |
| T3. Resíduos de jobs diferentes na mesma condição (M1) | espalhados, de sinais diferentes | agrupados, mesmo sinal em todos os jobs | agrupados: nas 507 condições com resíduo médio de 1 desvio ou mais, a mediana da fração de jobs com o mesmo sinal é 100% |
| T4. A forma se repete numa campanha independente (28/10 × 22/11)? | não: ruído não se repete | sim: comportamento do sistema | sim: correlação 0,996 entre os acréscimos por chamada das duas campanhas (660 pares: memória pinned, 11 hosts, 2 direções, 10 tamanhos, K = 4, 16 e 64) |
| T5. Pôr o fator suspeito no modelo melhora a previsão de jobs que o ajuste não viu? | não (seria sobreajuste) | sim | sim: AIC menor em 22 de 22 casos; erro nos jobs pares menor em 21 de 22 |

**Conclusão:** a forma dos resíduos é do modelo, não do experimento. As medidas são reprodutíveis entre campanhas
feitas com um mês de intervalo, não derivam ao longo da coleta, e a forma desaparece quando o fator que faltava entra
no modelo. Nenhum job precisa ser descartado por causa dos resíduos.

## 2. Qual é o fator que faltava, e por quê

O modelo t = c0 + αK + B/β supõe que cada chamada custa o mesmo α, qualquer que seja o tamanho do pedaço c = B/K.
A diferença medida no mesmo job (blocking, Aula 21), [t(K) − t(1)]/(K − 1), mostra que não (G4, 11 hosts):

- **NVIDIA (9 hosts):** o acréscimo por chamada é constante até cerca de 1 a 4 KiB, muda de patamar entre 16 e 64 KiB
  e sobe devagar nos pedaços maiores.
- **AMD (Lunaris, Sirius):** cerca de 20 µs até 16 KiB e cerca de 11 µs a partir de 64 KiB. O sentido é o contrário.

**Mecanismo (NVIDIA), com fonte externa:** Yan, Karlin e Grant (arXiv 2604.26889, 2026) leram o fluxo de comandos do
driver NVIDIA (CUDA 13.0, A40, PCIe Gen4 ×16). Em H2D, abaixo de 24 KiB, o driver usa "inline DMA": os dados vão
embutidos no pushbuffer e o motor de computação os escreve. A partir de 24 KiB, usa DMA direto pelo motor de cópia.
São dois caminhos com custos fixos diferentes, e a troca fica exatamente entre os pedaços de 16 e 64 KiB em que o
nosso G4 muda de patamar. Nossos hosts usam outra GPU e outro driver; a coincidência do limiar é evidência
compatível, não prova.

**AMD:** não achei fonte pública que dê o limiar de troca de caminho no HIP. A mudança abrupta entre 16 e 64 KiB tem a
mesma assinatura de troca de mecanismo, mas fica como hipótese não testada. Para testar: rodar com
`HSA_ENABLE_SDMA=0`, que desliga os motores de DMA na ROCm, e ver se o degrau some.

**Ligação com um achado anterior (B4):** em 01/11, a alocação lenta do job 833832 (Lunaris, pageable D2H) também
dependia de B/K e não de B. O tamanho de cada chamada é um fator que o desenho tratava como consequência de B e K, e
não como fator.

## 3. O que foi ajustado

- **Experimento:** nada. Os testes T1 a T4 não acusam o experimento.
- **Métrica:** nada. O tempo do buffer inteiro continua a resposta. O acréscimo por chamada é uma diferença no mesmo job
  (blocking), não uma métrica nova.
- **Fator:** o tamanho do pedaço c = B/K passa a ser declarado como fator derivado de B e K. Ele não exige coleta nova,
  porque o fatorial completo já cobre c de 16 B a 64 MiB.
- **Modelo:** o modelo corrigido é t = c0 + Σ α(classe de c)·K + B/β, linear nos parâmetros, com c em classes de
  potências de 4 (Aula 25: fator categórico com interação). Comparação com o de 3 parâmetros, ajuste nos jobs ímpares
  e teste nos pares:

| | Modelo de 3 parâmetros | Modelo com α(c) |
|---|---|---|
| Erro mediano nos jobs pares, AMD | 11% a 21% | 1,0% a 7,9% |
| Erro mediano, Poti2 e Tupi4, H2D | 9,9% e 9,3% | 4,8% e 4,0% |
| Erro mediano, Cidia H2D | 5,3% | 1,2% |
| AIC menor | — | 22 de 22 |
| Erro menor nos jobs que o ajuste não viu | — | 21 de 22 (a exceção é o Draco3 H2D, 1,8% → 2,7%, onde os picos isolados de 4 e 16 KiB pesam) |

O modelo de 3 parâmetros continua útil como resumo (α e β legíveis por host). O modelo com α(c) é o que se usa para
prever. Ambos saem do pipeline (`modelo-coeficientes.csv` e `modelo-pedaco-comparacao.csv`).

## 4. O que ainda não está explicado: Poti2 e Tupi4

Nesses dois hosts sobra um resíduo em onda nos tamanhos grandes. Ele tem outra causa: na campanha 3, a vazão pinned
cai em 1 MiB e não passa de 18,7 GB/s em 256 MiB (F5). Na campanha de 28/10 e na replicação de 03/11, a curva era
monótona até cerca de 24 GB/s.

- **O que não mudou entre as campanhas**, pelo registro de cada job: driver, CUDA, kernel, nvcc e flags, enlace
  (Gen4 ×16, atual e máximo), estado de CPU e GPU registrado antes e depois (`diff_estado_jobs.py`: nenhum campo
  constante mudou, fora o `lsmod`, que a campanha de 28/10 não registrava).
- **O que mudou:** o código do benchmark (v3.2), mas o trecho cronometrado é idêntico.
- **Teste em andamento:** A/B das duas versões do benchmark no mesmo job (841310 Tupi4, 841311 Poti2). A decisão
  depende do resultado e está registrada antes:
  - **as duas versões medem cerca de 18,7 GB/s:** o nó mudou entre 03/11 e 22/11, fora do que o job registra (BIOS,
    firmware, configuração do slot). A campanha 3 mede o estado atual do nó e é válida para ele. O relatório mostra a
    diferença entre as campanhas como limitação de validade externa e pede a informação aos administradores.
  - **a versão antiga mede cerca de 24 GB/s e a nova 18,7:** o problema é do código. Corrigir e refazer Poti2 e Tupi4
    na campanha 3, com o mesmo plano e as mesmas sementes.

## 5. Como isso aparece na entrega

- Relatório, 5.5 (granularidade): o achado, os dois mecanismos e o modelo corrigido.
- Relatório, 5.7 (modelo): os testes T1 a T5 em duas frases e a tabela do modelo com α(c).
- Material complementar: G4, M1 a M6 e esta tabela de testes.
- Caderno 7b: o código de cada teste.
- Slides: "o modelo errava, e o diagnóstico mostrou por quê" é o exemplo de verificação pelas aulas 23 e 24.
