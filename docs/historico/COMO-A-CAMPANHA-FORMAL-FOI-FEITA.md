# Como a campanha formal da Etapa 3 foi feita

Reconstrução feita em 2026-11-11 a partir de três fontes: o snapshot congelado da campanha
(`~/cmp223-etapa3-runs/formal-20261028` no PCAD), os commits dos clones `cmp223-etapa3` e
`cmp223-etapa3-piloto`, e a transcrição da sessão de trabalho no Mac. Cada afirmação indica a fonte.
O que não foi reverificado está marcado como **não verificado**.

## 1. Resultado em números

- 11 hosts, 442 jobs, N = 30 repetições por condição, 160 condições por job.
- Medições: 442 × 160 × 30 = 2.121.600.
- Registro `registro-formal.jsonl`: 442 linhas, todas `COMPLETO`, nenhuma falha registrada.
- Arquivos: 442 de 442 com SHA-256 batendo com o registro (verificado nesta reconstrução). Tamanho total: 0,21 GB.
- Execução: primeiro job terminou em 2026-10-28 11:28 UTC; último em 2026-10-29 22:33 UTC.

## 2. Linha do tempo

Horários com -0300 são os dos commits; UTC aparece quando a fonte é o registro.

| Data | Evento | Fonte |
|---|---|---|
| 27/10 à noite | Confirmações: Cidia N=100 × J=10 (21h19); Lunaris N=30 × J=28 e teste de SIGTERM (21h56) | commits `985d793`, `51990d7` no clone piloto |
| 28/10 08h14 | Piloto P20 concluído: 11 hosts, 220 jobs, sem falhas | commit `2d32d6c` |
| 28/10 08h24 | **Pré-registro antes da coleta**: plano, liberação, J por host, estimandos, sementes 2910000+ | commit `3266ee8` |
| 28/10 11h24 UTC | Submissão dos 442 jobs (`submeter_piloto_v3.py`); primeiro ID de job 833776 | `submission.json` |
| 28/10 a 29/10 | Execução e arquivamento de cada job | `registro-formal.jsonl` |
| 28/10 16h14 em diante | Análises parciais (`analise-20261028T1614Z`, `T1722Z`, `20261029T0222Z`) | pasta `formal-20261028/` |
| 29/10 23h05 | Commit `7f99d80`: campanha concluída, 1750/1760 condições na meta pela média | clone piloto |
| 29/10 a 30/10 | Análise final, efeitos B×M×D×K em R, figuras e deck | `analise-final-20261030T0200Z`, job 834506 |

## 3. Versão do código

- Commit de pré-registro: `3266ee8` (2026-10-28 08:24:38 -0300), presente nos dois clones, branch `etapa3`.
- O `source.json` do snapshot e os `git_revision.txt` dos archives registram **`bb79474`**. Esse hash não existe em nenhum clone.
- Os 10 arquivos listados em `source.json` têm SHA-256 idêntico aos blobs de `3266ee8`: **10 de 10 batem**. A identidade do código está estabelecida pelo conteúdo, não pelo hash do commit.
- Hipótese para a diferença de hash: o commit tem o mesmo horário de autor (11h24 UTC) e a mesma mensagem, o que sugere um `amend` posterior ao snapshot. **Não verificado**: o reflog está vazio nos clones.
- Ao citar a campanha, usar `3266ee8` mais os hashes dos 10 arquivos. Não citar `bb79474` como commit existente.

Hashes dos 10 arquivos (de `source.json`):

- `benchmark/v3/gpu_transfer_benchmark.cu`: ecf6d467…
- `benchmark/v3/gpu_transfer_benchmark_hip.cpp`: 0464fad0…
- `scripts/executar_piloto_v3.py`, `submeter_piloto_v3.py`, `estado_piloto_v3.py`, `rastreio_piloto_v3.py`, `coletar_campanha.py`, `benchmark/v3/README.md`
- `workflow/campanha-formal-etapa3-20261028.json`: 28bcbf19…; `workflow/liberacao-campanha-formal-etapa3-20261028.json`: 34ee7f5e…

## 4. Cadeia de montagem

1. **Plano e liberação.** `workflow/campanha-formal-etapa3-20261028.json` (SHA-256 28bcbf19…) e `workflow/liberacao-campanha-formal-etapa3-20261028.json`. A liberação diz que o autor autorizou a fase formal em 28/10/2026. Decisão em `docs/DECISAO-CAMPANHA-FORMAL-ETAPA3.md`.
2. **Snapshot.** `preparar_snapshot_piloto_v3.py` copia os arquivos para `~/cmp223-etapa3-runs/formal-20261028` (`:46`), grava `source.json` (`:58`) e `CAMPANHA.json` (`:68`). O plano registrado em todos os 442 registros tem o mesmo SHA-256 do arquivo no snapshot.
3. **Submissão.** `submeter_piloto_v3.py` envia os jobs por host com `sbatch --parsable`. Cada job bem-sucedido submete o próximo do mesmo host (commit `1f64631`, "Encadeia o piloto P20"; o campo `origin` de `submission.json` registra "início ou retomada").
4. **Execução de cada job** (`executar_piloto_v3.py`):
   - compila com `nvcc` (CUDA) ou `hipcc` (HIP), com `-O3 -std=c++17`; usa `-ccbin /usr/bin/g++-11` quando o host tem esse compilador;
   - liga o processo a uma CPU da alocação e registra a afinidade;
   - roda `coletar_campanha.py` para coletar GPU, ambiente, `git_revision`, checksums e o CSV de medições;
   - o benchmark tem aquecimento de 5 execuções e 30 repetições das 160 condições (`warmup: 5` no plano);
   - empacota em `.tar.gz` com `.sha256` e acrescenta uma linha em `registro-formal.jsonl`.
5. **Monitoramento.** `estado_piloto_v3.py` e um script que conta registros fora de `COMPLETO`.
6. **Análise.**
   - Python: `analysis/piloto_p20.py` e a variante de mediana por job, em jobs `sbatch` de CPU na partição `shared`, QoS `short`.
   - R: `efeitos_formal.R` e `figuras_etapa2_formal.R`, rodados no pack Guix 832008 via Slurm.
7. **Publicação dos resultados.** Cópias de `resumo.json`, `condicoes.csv` e `mediana-*` em `manuscript/etapa3-formal/` no clone piloto, com commits de 28/10 a 30/10.

## 5. Hosts e hardware

Fonte: primeiro archive de cada host (`gpu_identity.txt`, `nvcc_version.txt`, `hipcc_version.txt`) e primeiro registro de submissão (partição, QoS, tempo).

| Host | Jobs | GPU | Driver | Toolchain | Backend | Partição | Tempo limite | Mediana (s) |
|---|---|---|---|---|---|---|---|---|
| beagle | 19 | GTX 1080 Ti | 545.23.08 | CUDA 12.3 | cuda | beagle | 45 min | 1839 |
| blaise | 13 | Tesla P100 (SXM2) | 550.54.15 | CUDA 12.4 | cuda | blaise | 20 min | 738 |
| cidia | 41 | RTX 2080 Ti | 545.23.08 | CUDA 12.3 | cuda | cidia | 25 min | 915 |
| draco3 | 93 | Tesla K20m | 450.248.02 | CUDA 11.8 | cuda | **shared** | 35 min | 1357 |
| grace2 | 115 | L40S | 590.44.01 | CUDA 12.4 | cuda | grace | 15 min | 376 |
| hype5 | 23 | Tesla K80 | 450.248.02 | CUDA 11.8 | cuda | hype | 25 min | 871 |
| lunaris | 28 | RX 7900 XT (gfx1100) | amdgpu 6.16.13 | HIP 7.2.53211 | hip | lunaris | 10 min | 244 |
| poti2 | 25 | RTX 4070 | 590.44.01 | CUDA 12.4 | cuda | poti | 10 min | 322 |
| saude | 22 | GTX 1080 Ti | 550.54.15 | CUDA 12.4 | cuda | saude | 25 min | 854 |
| sirius | 12 | RX 7900 XT (gfx1100, card model 0x744c) | 6.3.6 (rocm-smi) | HIP 7.0.51831 | hip | sirius | 10 min | 236 |
| tupi4 | 51 | RTX 4090 | 590.44.01 | CUDA 13.1 | cuda | tupi | 10 min | 316 |

Obs.: nos hosts AMD, `nvidia-smi` não existe. O driver do Lunaris vem do `amd-smi` (amdgpu 6.16.13); o do Sirius, do `rocm-smi` (6.3.6). São stacks de software diferentes entre os dois hosts.

## 6. Lacunas e pontos a declarar

- **Hash do commit:** `bb79474` nos arquivos, `3266ee8` no git. Código identificado por hash de conteúdo (10/10).
- **Coautoria de IA:** o commit `3266ee8` tem o trailer `Co-Authored-By: Claude Opus 5.5`. Isso contraria a regra de commits do projeto (sem coautoria de IA). Não reescrevi o histórico; decidir com o autor se corrige.
- **Sirius:** a GPU está identificada: RX 7900 XT, gfx1100, card model 0x744c (`campaigns/*/gpu_identity_rocm.txt` do archive; `docs/historico/inventario-maquinas.md`, linha 60). O `amd-smi` do archive está indisponível, por isso o driver reportado é o do `rocm-smi`.
- **Binários:** os 442 binários têm SHA-256 distintos. Reprodutibilidade é garantida pelo código-fonte (hash igual), não pelo binário.
- **Versões:** o toolchain varia entre hosts (CUDA 11.8 a 13.1; HIP 7.0 e 7.2) e os drivers também. Comparações entre hosts misturam hardware e software.
- **Draco3:** os 93 jobs rodaram na partição `shared`, com outros usuários possíveis. **Não verificado** se houve interferência; declarar como condição de medição.
- **Rascunhos do Mac:** scripts e fluxogramas feitos no Mac (pasta de scratchpad) não estão no repositório. Só a transcrição da sessão os registra.
- **Transcrição:** a sessão de 27 a 30/10 está no Mac em `~/.claude/projects/-Users-hhermany-Documents-VS-Code/3226cc12-553c-4d5c-bd0b-d7e2859c5cbf.jsonl` (247 MB). É a fonte mais completa dos comandos. Não foi commitada, por conter conteúdo privado.
