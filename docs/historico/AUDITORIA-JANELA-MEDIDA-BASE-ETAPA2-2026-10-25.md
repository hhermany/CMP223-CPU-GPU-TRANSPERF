# Auditoria da janela medida nos seis jobs de 11/10

## Pergunta

Os seis jobs de 11/10 podem permanecer na base principal de 20 jobs? A preocupação era que tivessem medido somente até o retorno da última chamada de cópia, enquanto o protocolo `completion-sync-v2` espera explicitamente a conclusão da GPU.

## Evidências conferidas

O catálogo de proveniência lista os seis RUNs e associa cada CSV ao arquivo de campanha validado como PASS, com 4.800 linhas, 160 condições e N=30. O `context-audit.json` registra o SHA-256 do fonte para cada RUN. Os três jobs de Poti2 apontam para a mesma fonte CUDA arquivada; os três de Lunaris apontam para a mesma fonte HIP:

| Nó | RUNs incluídos | SHA-256 do fonte | Fonte preservada |
|---|---|---|---|
| Poti2 | `20261011T051807Z-f17f727f`, `20261011T052139Z-3e5989b0`, `20261011T052512Z-a357c8d3` | `d831ae07d506847d729b2887c67b36cc9d2cf15a42e5c98d32eb3ab6cd1379ad` | `manuscript/evidence/inputs/0-pcad-poti2-job830181_20261011T051812Z/benchmark_source.cu` |
| Lunaris | `20261011T051807Z-04b0d982`, `20261011T052139Z-709b1c86`, `20261011T052512Z-6179b973` | `f22cb0b2cf25e6c4fc79af935baa522d7d185bf0fdbb495b65a714b7590c6a0c` | `manuscript/evidence/inputs/0-pcad-lunaris-job830183_20261011T051814Z/benchmark_source.cpp` |

Nos dois fontes, `measure_copy_chunked()` executa a pré-sincronização, inicia `steady_clock`, faz as K chamadas `cudaMemcpy`/`hipMemcpy`, espera pela sincronização final e só então para o relógio. O `stderr` preservado para os jobs de referência declara `timed_operation=K ...Memcpy plus final ...DeviceSynchronize; pre-sync excluded`, N=30, cinco warm-ups e seed 22321. Não há linhas `TRACE` nesses dois `stderr`.

Nos dois fontes, antes de cada condição, cada warm-up transfere o volume B inteiro em H2D e D2H; os aquecimentos ficam fora do CSV e são seguidos por sincronização. O mesmo padrão aparece nos fontes CUDA/HIP atuais. Portanto, não há evidência de diferença de workload ou fronteira de tempo entre os seis jobs de 11/10 e os 14 jobs mais recentes da base.

## Decisão e limite

Os seis jobs permanecem na **base principal preliminar** pelo protocolo e estimando de tempo observado. A proposta inicial descrevia uma fronteira de medição diferente, mas a fonte executada nesses seis já contém a sincronização final explícita. Essa conclusão não os torna idênticos aos jobs recentes: a auditoria documenta ausência de snapshots pré/pós e de metadados do binário para os seis. Assim, a janela do fonte está verificada, enquanto a identidade binária exata e o estado contínuo do sistema não estão demonstrados.

Este parecer não altera CSV, workload ou resultados. Também não transforma a base preliminar em campanha formal da Etapa 3. Antes dessa campanha, o protocolo, controles, N/J, cobertura e critérios de aceitação ainda precisam ser congelados e aprovados.

## Arquivos de referência

- `manuscript/scientific-review-20261024/dataset-provenance.json` — RUNs, hashes dos CSVs e validação das campanhas.
- `manuscript/scientific-review-20261024/context-audit/context-audit.json` — fontes, snapshots disponíveis e estado dos metadados nativos do binário.
- `manuscript/evidence/inputs/0-pcad-poti2-job830181_20261011T051812Z/benchmark.stderr` e `benchmark_source.cu`.
- `manuscript/evidence/inputs/0-pcad-lunaris-job830183_20261011T051814Z/benchmark.stderr` e `benchmark_source.cpp`.
- `benchmark/gpu_transfer_benchmark.cu` e `benchmark/gpu_transfer_benchmark_hip.cpp` — implementação atual para comparação do loop medido e aquecimento.
