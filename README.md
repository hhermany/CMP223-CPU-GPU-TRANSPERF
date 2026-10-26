# CMP223 — Transferências RAM–GPU no PCAD

Este repositório acompanha a proposta da Etapa 1 e os experimentos preliminares da Etapa 2. O estudo usa um microbenchmark CUDA/HIP para medir cópias entre a memória do host (RAM) e a memória da GPU.

**Continuidade assumida em 26/10/2026:** começar por [CONTINUAR-AQUI.md](CONTINUAR-AQUI.md). A [matriz da rubrica](docs/MATRIZ-REQUISITOS-ETAPA2.md) e `workflow/entrega-etapa2.json` orientam o fechamento da parcial. A branch consolidada `codex/etapa2-auditoria-2026-10-26` incorpora o histórico atual do GitHub e o ramo divergente do PCAD.

## Pergunta do estudo

Como o volume total transferido (B), o tipo de memória do host (M), a direção (D) e o número de chamadas (K) se associam ao tempo observado pelo host até a conclusão da cópia?

H2D é o foco principal; D2H é complementar. O benchmark não executa um kernel de aplicação. Os resultados descrevem o serviço de transferência medido e não isolam o desempenho do enlace PCIe nem de uma GPU específica.

## Estado da Etapa 2 — 26/10/2026

A base principal revisada tem 20 jobs e 89.600 medidas em oito nós físicos. Seis nós têm J=3 jobs com N=30 repetições por condição; Beagle e Blaise têm J=1/N=10 e não permitem estimar variação entre jobs. Nenhum dos seis nós replicados atinge a meta de semi-amplitude relativa de 5% em todas as 160 condições.

Os dez jobs de calibração de 24–25/10 somam 48.000 tempos. A K20m em Draco3 completou uma campanha suplementar N=30 em 26/10 (833207; 4.800 tempos). São onze configurações/nove modelos com cobertura técnica N=30 em datas identificadas, preservadas fora da base principal. Cada uma dessas campanhas tem um job; elas não dimensionam a amostra formal. A auditoria congelada, incluindo sete pilotos técnicos adicionais, cobre 38 campanhas/153.600 linhas. Metadados e classificação: `docs/retomada-20261026/`.

A campanha formal continua sem aprovação. O tamanho final da amostra e os controles precisam ser fechados antes da coleta da Etapa 3. Consulte [o guia para apresentar a Etapa 2](docs/GUIA-ETAPA2-PARA-APRESENTAR.md) para a distinção entre esses conjuntos e para uma explicação dos gráficos.

## Protocolo atual

O fatorial tem 160 condições: dez volumes de 1 KiB a 256 MiB; memória `pageable` ou `pinned`; direções H2D e D2H; e K=1, 4, 16 ou 64 chamadas. K divide o mesmo volume B, não multiplica os bytes transferidos.

No protocolo `completion-sync-v2`, o relógio monotônico do host cobre as K cópias e uma sincronização final da GPU. A sincronização anterior, alocação, inicialização, aquecimento e verificação de integridade ficam fora da janela. Os cinco warm-ups por condição transferem B inteiro em ambas as direções, mesmo quando a condição medida usa K chamadas; não há evidência atual de que isso invalide os dados, mas é uma escolha a congelar ou testar em piloto separado. O tempo é observado pelo host; a banda efetiva é B/T em GB/s decimais e deriva da mesma medida de tempo. Protocolos antigos, com outra fronteira de medição, devem permanecer separados.

As medições são submetidas pelo Slurm em alocações autorizadas. Não rode o benchmark no frontend do PCAD. O ambiente Guix de análise não fixa kernel, driver nem estado físico da GPU; snapshots de antes/depois não provam que clock, temperatura ou link permaneceram constantes durante a bateria.

## Reprodutibilidade

A coleta preserva plano, fonte efetivamente executada, diferenças do Git, identificação do nó e da GPU, comandos, retornos, logs, dados brutos e hashes. O job Slurm 833139 reexecutou a análise R/RMarkdown de uma campanha Tupi4. Isso mostra reexecução analítica parcial; não repetiu a coleta e não reconstruiu o estudo inteiro num só fluxo. A reprodução física independente e a reconstrução completa das saídas finais continuam pendentes.

Leia [o estado da reprodutibilidade](docs/REPRODUTIBILIDADE-ETAPA2.md) e [o cruzamento com as aulas de Lucas](docs/ADERENCIA-AULAS-LUCAS.md) antes de interpretar os resultados como finais.

## Arquivos principais

- [Índice de continuidade da Etapa 2](docs/INDICE-ETAPA2.md): estado, evidências e arquivos de trabalho.
- [Manuscrito parcial](manuscript/etapa2-parcial.md): promessas da Etapa 1, método, resultados e limites.
- [Caderno computacional](analysis/etapa2.Rmd): transforma uma campanha identificada e registra parâmetros, saídas e proveniência.
- [Apresentação](presentation/etapa2/CMP223-Etapa2-Parcial.pptx): nove slides ativos para cerca de 12 minutos.
- [Validação científica e plano da Etapa 3](docs/VALIDACAO-CIENTIFICA-ETAPA2-ETAPA3-2026-10-25.md).
- `manuscript/evidence/` e `docs/scientific-validation-20261025/`: recibos, auditorias e registros de execução.

O projeto não tem um PDF de relatório da Etapa 2. O `Projeto.pdf` exige o diretório de trabalho em `.tgz`, sem pedir um PDF separado para a entrega parcial. A atividade no Moodle ainda não foi submetida.
