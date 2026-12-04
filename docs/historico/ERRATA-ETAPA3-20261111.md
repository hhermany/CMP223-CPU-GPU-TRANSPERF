# Errata da Etapa 3 — 2026-11-11

Registro das correções feitas nos documentos de rastreio escritos em 2026-11-10 e 2026-11-11.
Cada item diz o que estava escrito, o que é verdadeiro e de onde vem a prova.

## E1 — GPU do Sirius

- **Estava escrito:** "GPU do Sirius não identificada" (`docs/historico/COMO-A-CAMPANHA-FORMAL-FOI-FEITA.md`, tabela de hosts e lacunas; commit `667ddb2`).
- **Correto:** Radeon RX 7900 XT, uma unidade, GFX `gfx1100`, card model `0x744c`.
- **Prova:** `archives/sirius/*.tar.gz` → `campaigns/*/gpu_identity_rocm.txt`; `docs/historico/inventario-maquinas.md`, linha 60, e a nota de correção de 26/10/2026.
- **Causa do erro:** li só `gpu_identity.txt` e o `amd-smi` (indisponível) e não li `gpu_identity_rocm.txt`. Não verifiquei o inventário antes de afirmar.

## E2 — Commit da cadeia de submissão

- **Estava escrito:** commit `2d32d6c` como o que implementou o encadeamento.
- **Correto:** `1f64631` ("Encadeia o piloto P20: cada job bem-sucedido submete o próximo do host"). `2d32d6c` é o resultado final do piloto P20.
- **Prova:** `git log --grep "Encadeia o piloto"` no clone `cmp223-etapa3-piloto`.

## E3 — Driver do Lunaris

- **Estava escrito:** "—".
- **Correto:** amdgpu 6.16.13, ROCm 7.2.3 (`amd-smi`).
- **Prova:** `archives/lunaris/*.tar.gz` → `campaigns/*/gpu_identity_amdsmi.txt`.

## E4 — Passo de snapshot

- **Estava escrito:** o conteúdo do snapshot aparecia como inferência a partir dos nomes dos arquivos.
- **Correto:** verificado. `scripts/preparar_snapshot_piloto_v3.py` copia os arquivos (linha 46), grava `source.json` (linha 58) e `CAMPANHA.json` (linha 68).

## Pontos que continuam em aberto

Os itens de histórico git (trailers de coautoria de IA e identidade de autor) não são erros de texto. Estão em `docs/historico/AUDITORIA-GIT-ETAPA3-20261111.md`, com as opções de correção.
