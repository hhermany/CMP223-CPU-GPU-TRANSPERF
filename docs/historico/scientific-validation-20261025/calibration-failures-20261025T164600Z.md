# Calibração v2 — fechamento operacional observado em 25/10/2026 às 16:46 UTC

Consulta somente leitura feita na sessão SSH autenticada já aberta, no repositório PCAD indicado em `calibration-state-20261025T164600Z.json`.

## Resultado da fila

- Coleta/análise Poti2, jobs 833023/833024: `COMPLETED`, códigos `0:0/0:0`; pacote auditado localmente, 4.800 linhas, N=30 e 160 condições.
- Controlador 833011: `TIMEOUT` após 24 h e 11 s em draco4. O stderr remoto foi arquivado em `calibration-resume-833011.err`; informa cancelamento pelo limite de tempo.
- Revisão de coorte 833015: `FAILED`, código `1:0`, após 1 min e 6 s. O stderr arquivado em `calibration-review-resumed-833015.err` termina em `AssertionError` na verificação de `revisar_coorte_em_guix.py`: o script exige que todos os registros do índice estejam `COMPLETE`, condição falsa enquanto Draco3 e Tupi4 permanecem pendentes. O stdout é vazio.
- Draco3 833051: `PENDING` por restrição de grupo na partição `draco`; `scontrol` identifica uid 2293 fora dos grupos autorizados. Análise 833052 permanece por dependência.
- Tupi4 833110: `PENDING (Resources)` na partição `tupi`; análise 833111 permanece por dependência.

Assim, nove dos onze pares planejados estão concluídos no primeiro bloco: 43.200 medições registradas. Os nove jobs têm J=1; as 30 repetições são intrajob. A coleta Poti2 pode ser apresentada como evidência exploratória separada, mas não fecha o índice completo nem estima variabilidade entre jobs. Nenhum job foi retomado ou reenviado nesta revisão; não há ETA confiável.

## Saídas registradas

`squeue -u hhermany -o '%i %j %T %M %l %R'` mostrou as dependências 833052 e 833111 pendentes e o fluxo Tupi4 pendente por recursos. `sacct -j 833023,833024,833011,833015,833051,833052,833110,833111 -X -o JobID,State,ExitCode,Start,End,Elapsed,NodeList` confirmou Poti2 concluído, timeout do controlador, falha da revisão e demais pendências. As consultas `scontrol show job 833051 -o` e `scontrol show job 833110 -o` confirmaram, respectivamente, a restrição de partição e a espera por recursos.

Os arquivos de stderr transferidos por SFTP foram preservados sem alteração. A fotografia estruturada e os IDs completos estão em `calibration-state-20261025T164600Z.json`. Não foram acrescentadas medições à base revisada de 20 jobs/89.600 linhas. A campanha formal continua não aprovada.
