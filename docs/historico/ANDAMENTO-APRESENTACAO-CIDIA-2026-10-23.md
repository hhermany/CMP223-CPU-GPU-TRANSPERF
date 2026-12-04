# Andamento — 23/10/2026, consulta às 01:58 −03

## Apresentação

Versão inicial de 12 slides editáveis, com notas de fala e fontes, revisada visualmente. Artefato `artifact_rOmW3krwel6MCRq4vfSfk0geuA66FstH`. Código e registro em `presentation/etapa2/`. Valores dos gráficos H2D/D2H conferidos contra `etapa2-resultados/analise-entre-jobs-2026-10-17-v3/analysis/between-job-summary.csv`. A revisão e interpretação do autor ainda não foram realizadas.

## Cidia

Três coletas e três análises concluídas: 832813/832814, 832817/832818 e 832821/832822. Cada coleta contém 4.800 linhas, 160 condições, N=30. Terceiro arquivo recebido e validado: SHA256 `f57acd9e5031cc45b615df1e83f24a42c157da4291b1617eaf58b8c5062fa354`; 413 hashes internos conferidos.

Análise exploratória entre os três jobs em `etapa2-resultados/consolidacao-2026-10-23/cidia-entre-jobs/`, índice `cidia-campaign-index.csv`. Conferência independente em Python validou 480 médias por job/condição e 160 médias entre jobs, a partir das 14.400 observações brutas.

Para B=256 MiB e K=1, média entre jobs de ΣB/ΣT: H2D pageable 4,6533 e pinned 7,7171 GB/s; D2H pageable 4,5428 e pinned 8,3405 GB/s. São resultados descritivos deste nó e protocolo. Não interpretá-los como comparação causal entre arquiteturas ou aprovação do dimensionamento formal. Os intervalos condicionais de latência com J=3 continuam frágeis; no recorte pinned sua meia largura relativa foi aproximadamente 11,7% H2D e 10,8% D2H.

Resultados novos ainda separados do relatório e do pacote de preparação `20261023T044030Z`; integrar após revisão dos diagnósticos. Nenhum dado excluído.

## Fila observada

- 832823: coleta Saude em execução; 832824: análise aguardando dependência.
- 832811: controlador em execução em draco7, avançando a sequência cidia → saude → sirius.
- 832816: controlador hype5 aguardando dependência do controlador anterior.
- 832807 Beagle e 832809 Blaise: aguardando recursos; análises 832808/832810 aguardando dependência.

Não foi consultada uma nova previsão de início. O estado da fila pode mudar; verificar antes de afirmar disponibilidade. Nenhuma submissão duplicada nesta conferência.
