# Resultados da primeira revisão pós-aulas

Revisão intermediária de 21/11/2026. Dados preservados: 442 jobs, 2.121.600 observações, 1.760 condições. Os números abaixo vêm dos CSVs em `manuscript/etapa3-revisao-20261121/`. A conclusão é condicional ao modelo entre jobs; revisão de dependência, estabilidade e distribuições continua necessária. A seleção de exemplos é exploratória após observar os dados.

## O que já sustenta uma conclusão concreta

| Recorte H2D / pinned / K=1 | Menor média observada | Próximo host | Diferença e IC95% individual | Leitura prática |
|---|---|---|---|---|
| B=1 KiB | Poti2: 3,558 us, J=25 | Tupi4: 3,691 us, J=51 | Tupi4−Poti2: 0,133 us [0,085; 0,181]; p-Holm=2,14e−6 | Poti2 tem menor média nesse recorte; vantagem absoluta pequena |
| B=256 MiB | Sirius: 9,572 ms, J=12 | Lunaris: 9,655 ms, J=28 | Lunaris−Sirius: 0,0824 ms [0,0794; 0,0854]; p-Holm=2,49e−30 | Sirius tem menor média nesse recorte; vantagem de cerca de 0,85% sobre Lunaris |

Holm considera os 55 pares de hosts dentro de cada condição, não os 8.800 contrastes conjuntamente. Os intervalos acima são individuais, sem cobertura simultânea. Não apresentar p pequeno como relevância prática grande. São comparações entre sistemas completos; a causa não pode ser atribuída isoladamente ao fabricante, PCIe, GPU ou CPU.

## Memória: recomendação depende do regime

No Poti2/H2D/K=1, Diff=pageable−pinned:

- B=1 KiB: −0,136 us, IC95% [−0,217; −0,055], p-Holm=0,0237. Pageable é ligeiramente mais rápido nessa janela de medição; isso não inclui a alocação de memória fora da janela e não determina o custo total da aplicação.
- B=256 MiB: +6,744 ms, IC95% [6,731; 6,757]. Pinned reduz o tempo medido nesse recorte.
- No Lunaris/1 KiB, IC da diferença [−0,718; +0,101] us inclui zero e p-Holm=0,933: diferença não detectada; equivalência não demonstrada.

As diferenças usam condições do mesmo job. Holm é global para a família de 880 contrastes de memória; ICs continuam individuais. Evitar “pinned sempre melhora”.

## Fracionamento: distinguir volume total e tamanho por chamada

No Poti2/H2D/pinned, Diff=tempo K64−tempo K1:

- B total=1 KiB: +207,393 us, IC95% [206,120; 208,666].
- B total=256 MiB: +0,2587 ms, IC95% [0,2566; 0,2607]. Cada chamada transfere 4 MiB quando K=64.

Mesmo total B, 64 chamadas em vez de uma: custo adicional medido. Não generalizar para uma aplicação que sobreponha trabalho/transferências, pois a janela do experimento é outra. Não chamar B de tamanho “por pedaço”.

## Onde a revisão tem prioridade

10/1.760 condições não atingem semilargura relativa do IC t95% de 5%; sete são Lunaris/pageable/D2H. As outras são Beagle/1 KiB/pageable/H2D/K1, Hype5/16 KiB/pinned/D2H/K1 e Saude/4 KiB/pageable/D2H/K1. Esses pontos permanecem nos dados.

Há 191 flags descritivos de |lag1|>0,3 e 16 de mudança entre metades superior a 5%. São triagem exploratória em muitas condições, não 191 testes de dependência rejeitados. Não concluir que todos os ICs estão validados; verificar sequência, contexto e eventual revisão do modelo nos contrastes centrais antes de congelar a defesa.

O caso Lunaris/256 KiB/pageable/D2H/K1 tem IC [0,03021; 0,03790] ms em torno de 0,03405 ms. O companion destaca esse caso histórico além do maior COV de cada host. As vistas completas preservam caudas; zooms explicitam janela e quantidade fora dela. Não excluir o job 833832 só para estreitar IC, nem atribuir sua causa sem evidência instrumental.

A inspeção visual dos 12 casos dirigidos confirmou caudas extremas e desvios importantes da reta normal nas médias de job em vários deles. Isso impede tratar o IC t como certificado automaticamente por este lote; não é razão para eliminar extremos. O exemplo Sirius/64 KiB/pinned/H2D também pede leitura entre execuções, não apenas um histograma agregado. As figuras foram conferidas quanto a eixos, legendas e preservação de dados; isso é diferente de aprovar o modelo inferencial.

## Próxima decisão científica

Selecionar os recortes centrais do roteiro de sete slides e revisar suas sequências/QQ/distribuições, inclusive os hosts concorrentes. Usar magnitude e incerteza para formular recomendação por regime; levar a investigação de anomalias ao companion. Depois alinhar o texto ACM e os slides a essas afirmações. Este documento não substitui a revisão do atlas completo nem registra aprovação humana.
