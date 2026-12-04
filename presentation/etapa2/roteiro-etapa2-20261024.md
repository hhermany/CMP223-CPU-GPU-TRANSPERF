> **Atualização de escopo de 26/10:** o pedido direto atual preserva as 11 plataformas prometidas, incluindo Draco e Sirius. A interpretação de escolher somente um host por modelo está superada. Ler `docs/historico/RETOMADA-VERIFICADA-2026-10-26.md` e `workflow/escopo-etapa2.json`; esses arquivos registram a nova auditoria, seus limites e a próxima ação.

# Roteiro da apresentação da Etapa 2

**Versão:** 9 slides, planejados para 12 minutos. A sequência prioriza a pergunta, o método, a evidência principal e os limites; não lê as tabelas em voz alta. Ajustar os tempos em ensaio sem remover ressalvas metodológicas.

| Slide | Tempo | Foco da fala |
|---:|---:|---|
| 1 | 0:30 | Situar objeto e escopo: transferência RAM–GPU observada pelo host. |
| 2 | 1:00 | Pergunta; H2D como foco e D2H como comparação complementar. |
| 3 | 2:00 | Fatores B/M/D/K, 160 condições, ordem/seed, warm-ups e definição da janela e métrica. |
| 4 | 1:30 | Ambiente e proveniência; explicar que reexecução analítica de uma campanha é parcial, não reprodução física nem do estudo inteiro. |
| 5 | 2:00 | Ler o gráfico por direção/memória na condição fixada; explicar peso igual por job e ausência de IC. |
| 6 | 1:30 | Ler o contraste por volume e direção: a razão H2D cruza 1 entre 64 e 256 KiB; D2H fica acima de 1. Explicar que são 40 contrastes de host por ponto (10 configurações × 4 K), com modelos repetidos — inclusive Lunaris/Sirius (RX 7900 XT) — e J=1. |
| 7 | 1:30 | Falha preservada e caso exploratório Poti2; a melhora preditiva não identifica causa nem generaliza. |
| 8 | 1:30 | Precisão não atingida; tarefas necessárias para a Etapa 3 antes de qualquer campanha formal. |
| 9 | 0:30 | Declarar assistência de IA e responsabilidade do grupo por compreender e defender método, dados e limites. |
| **Total** | **12:00** | |

## Transições importantes

- Do slide 3 ao 4: fatores e métrica descrevem o que foi observado; registros de execução dizem como auditar a origem.
- No slide 4: Aula 13 orienta duas fases, coleta automatizada/documentada e análise posterior reexecutável. Job 833139 reexecuta o relatório para uma campanha Tupi4; não refaz a medição da GPU nem todas as análises.
- Do slide 5 ao 6: o primeiro gráfico resume uma condição da base principal (J=3 em seis nós); o segundo mostra o padrão por volume/direção na calibração suplementar (J=1 por nó). Não tratar os dois recortes como a mesma amostra.
- No slide 7: a associação em Poti2 é pós-piloto e exploratória. Não atribuir a cache, frequência, NUMA ou outra causa sem dado que a identifique.
- No slide 8: o escopo mantém as onze configurações da Etapa 1, incluindo Draco e Sirius. São nove modelos; o PDF, o slide 4 da Etapa 1 e o inventário identificam Lunaris e Sirius como RX 7900 XT. O plano antigo de 110 jobs (10 blocos × 11 configurações) foi supersedido e não é requisito da proposta nem plano ativo.

## Preparação do grupo

Cada apresentador deve conseguir explicar o estimando de tempo/banda, a diferença N/J, o motivo de a calibração ficar fora da base e a diferença entre rastreabilidade, reexecução analítica e repetição física. Se uma pergunta não tiver evidência, declarar a lacuna e apontar a tarefa correspondente da Etapa 3.

## Atualização K20m — 26/10

No slide 8, informar que a coleta 833207 em Draco3/shared e a análise 833208 concluíram: 160 condições e 4.800 tempos N=30, após os aquecimentos. A cobertura técnica alcança as onze configurações/nove modelos no conjunto de 24–26/10. O gráfico do slide 6 descreve os dez hosts de 24–25/10; a nova K20m está no manuscrito, com data e bateria identificadas. A amostra formal ainda precisa ser dimensionada; todos os modelos prometidos continuam no escopo.
