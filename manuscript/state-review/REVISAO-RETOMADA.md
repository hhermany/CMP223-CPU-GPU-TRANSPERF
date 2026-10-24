# Retomada e revisão — 23/10/2026

Fila PCAD vazia na consulta desta retomada. Nove jobs anteriormente pendentes concluídos com ExitCode 0. Logs SecureCRT ativos.

## Tupi4

1.600 medidas, 160 condições, N=10/J=1, integridade e fórmula B/T aprovadas. Hashes externos dos dois pacotes e 407/415 hashes internos conferidos. Análise principal Guix PASS.

| Direção | Memória | K | ΣB/ΣT GB/s, B=256 MiB |
|---|---|---:|---:|
| H2D | pageable | 1 | 7.4718 |
| H2D | pageable | 64 | 6.9667 |
| H2D | pinned | 1 | 23.8466 |
| H2D | pinned | 64 | 23.2032 |
| D2H | pageable | 1 | 7.2751 |
| D2H | pageable | 64 | 6.8514 |
| D2H | pinned | 1 | 26.2859 |
| D2H | pinned | 64 | 25.5405 |

Cobertura técnica validada de nove famílias. Beagle e blaise ainda sem piloto validado neste conjunto. Não confundir N=10/J=1 com dimensionamento entre jobs.

## Diagnóstico de estado

24/24 baterias disponíveis, quatro braços CPU livre/fixa × observador desligado/ligado; 32 condições e 60 repetições por bateria. Três blocos por plataforma; terceiro lunaris em outra data. Afinidade à primeira CPU permitida não garante proximidade NUMA da GPU. Sensores sem ligação temporal exata às linhas não identificam causa térmica.

lunaris: afinidade sem observador, efeitos pontuais de -22.94% a 1.36% nas 32 condições. Intervalos individuais exploratórios, sem correção de multiplicidade; não interpretar ausência de significância como equivalência.

poti2: afinidade sem observador, efeitos pontuais de -0.63% a 1.48% nas 32 condições. Intervalos individuais exploratórios, sem correção de multiplicidade; não interpretar ausência de significância como equivalência.

Associação com tamanho predecessor é pós-piloto; alocação/aquecimento/validação intervêm entre condições. Não estabelecer causalidade de cache, alocador ou DVFS. Não excluir extremos. N/J formal permanece pendente.

## Reprodutibilidade

Pacote local034818Z passou seis tabelas entre jobs, quatro de sensibilidade e reconstrução dos oito ambientes então incluídos. Validação complementar no Guix ainda pendente. Esse pacote não contém o tupi; a próxima versão deve incorporá-lo.
