# Desvio do plano do diagnóstico do Lunaris (CMP223-E3-LUNDIAG) — 02/11/2026 01h UTC

**Plano afetado:** `workflow/diagnostico-lunaris-20261101.json` (registrado antes da coleta, commit `3be9bc7`). O plano não foi editado; este documento acrescenta uma regra e explica por quê.

**O que foi encontrado.** Num ensaio dos scripts de análise com os dados parciais (job 834841, saída fora do repositório), a regra principal do plano deu r_j = 1,26 ao job formal 833832, abaixo do limite de 1,5. O plano supunha r_j ≈ 2 para esse job (campo `reference`). A suposição estava errada: a lentidão do 833832 aparece só em 7 das 16 condições do recorte (pageable D2H, B de 256 KiB a 16 MiB, todos os K), e a mediana sobre as 16 a dilui. Ou seja, a regra registrada não detectaria o próprio caso que motivou o diagnóstico.

**Padrão do 833832 por tamanho de cada cópia (B/K)**, razão entre a mediana do job e a mediana dos 28 jobs formais:

| Cópia B/K | Razões |
|---|---|
| 256 KiB | 2,65; 2,66; 2,34; 2,19 |
| 64 KiB | 1,94; 1,91; 1,86 |
| 16 KiB | 1,25; 1,27 |
| ≥ 1 MiB | 0,86 a 1,00 (seis condições) |

Nos outros 27 jobs formais, nenhuma das 432 razões passa de 1,16.

**Regra secundária, acrescentada agora.** n_j = número de condições do recorte com razão > 1,5; job anômalo se n_j ≥ 2 (exigir duas condições evita marcar um pico isolado). Calibrada só nos dados formais: marca o 833832 (n_j = 7) e nenhum outro.

**Estado da coleta no momento da decisão.** 5 de 40 jobs do diagnóstico coletados; pelas duas regras, nenhum anômalo (r_j máximo 1,02; maior razão em uma condição 1,13). A regra não foi escolhida para produzir ou evitar um resultado já visto.

**Como relatar.** As duas regras são relatadas lado a lado. A principal, como registrada; a secundária, identificada como desvio, com esta data e esta justificativa. O script (`analysis/diagnostico_lunaris.py`) passa a gravar também `diagnostico-por-tamanho-copia.csv`, com a razão mediana por B/K de cada job do diagnóstico e da formal, para verificar se outro job lento repete o padrão.
