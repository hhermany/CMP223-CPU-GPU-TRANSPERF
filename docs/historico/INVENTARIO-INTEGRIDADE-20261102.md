# Inventário de integridade: onde está cada coisa (02/11/2026)

Regra do autor: nada pode existir só no PCAD, no Mac ou num caderno; tudo no Git, com integridade conferível. Este inventário lista cada local, o que contém e onde a cópia oficial está. Grau de confiança como em `docs/historico/CONFORMIDADE-AULAS-20261102.md`.

## 1. No Git (branch `etapa3`)

| Conteúdo | Caminho | Conferência |
|---|---|---|
| Dados brutos de todas as campanhas: pacote por job (`.tar.gz` + `.sha256`), registro, `CAMPANHA.json`, `source.json`, validações de backend, planos | `dados/campanhas/<campanha>/` (345 MB) | `python3 scripts/verificar_dados_git.py .` → `dados/VERIFICACAO.json`; em 02/11: 778 pacotes, todos com registro e SHA256 conferido [CERTEZA] |
| Testes de fumaça da validação cruzada (vistos antes do registro do plano) | `dados/campanhas/inspecao-xval-20261101/` | — |
| Logs do Slurm (`.out/.err`, correntes de submissão) | `reproducibility/evidence-archives/logs-slurm-todas-campanhas-20261102.*` | SHA256 + inventário por arquivo |
| Calibração do Codex de 27/10 (fora das análises) | `reproducibility/evidence-archives/codex-calibracao-v3-20261027.*` | SHA256 |
| Validações de backend e logs do diretório antigo do Codex | `reproducibility/evidence-archives/codex-preflight-validacoes-e-logs-20261027.*` | SHA256 |
| Receita do ambiente de análise (pack Guix 832008): canais (commit `230aa37…`), manifesto, caminho do pack, SHA256 do tarball, manifesto interno do perfil (R 4.5.2 e pacotes) | `reproducibility/guix-pack-832008/` | SHA256 do tarball registrado |
| Código, planos, análises, resultados, relatório, figuras, cadernos | demais diretórios | commits |
| Licenças e citação | `LICENSE` (MIT, código), `LICENSE-DADOS.md` (CC BY 4.0), `CITATION.cff`, `.zenodo.json` | — |

**Atualizar ao fim das campanhas em curso:** `bash scripts/sincronizar_dados_git.sh && python3 scripts/verificar_dados_git.py .`, reempacotar os logs do Slurm e commitar.

## 2. Fora do Git, e por quê

| Local | O que é | Situação |
|---|---|---|
| PCAD `cmp223-preflight-…/environments/guix-isolated-830422/analysis-runtime.tar.gz` (502 MB) | Tarball do pack Guix usado em todas as análises | Acima do limite de 100 MB por arquivo do GitHub; receita e SHA256 no Git; **vai para o Zenodo** (`scripts/preparar_zenodo.sbatch`) |
| PCAD `cmp223-entregas/` (1,1 GB) | Pacotes da Etapa 2 (30/10), inclusive versão superada de 0224Z | Derivados do Git (tag `etapa2-entrega-20261030`) e dos dados agora versionados; hashes em `manuscript/entrega-etapa2-20261030/`; acima de 100 MB por arquivo |
| PCAD `cmp223-etapa3-runs/`, `cmp223-etapa3-piloto-runs/` | Diretórios de execução das campanhas | Pacotes, registros e logs copiados para o Git; os diretórios `results/` são as mesmas informações descompactadas |
| PCAD `cmp223-preflight-819298/` (14 GB) | Área de trabalho antiga (Codex): ambientes Guix extraídos, campanhas v2 | Commit `a18f5d9` no GitHub (branch do Codex); o que estava sem versão e era evidência foi arquivado em 02/11; ambientes Guix são reconstruíveis pela receita |
| PCAD `cmp223-claude-entrega-20261026`, `cmp223-etapa3-piloto`, bundles `cmp223-*.bundle`, repositório `cmp223-codex-publicacao-20261026.git` | Clones e pacotes de transporte do Git | Todos os commits contidos no GitHub [CERTEZA: conferido em 02/11] |
| PCAD `cmp223-ensaio-parcial-20261102T0105Z` | Ensaio das análises com dados parciais | Descartável; sem valor de resultado |
| Mac `~/Downloads/CMP223 - Aulas/` | PDFs das aulas (material do professor) | Não versionados (direitos do autor das aulas); identidade pelos SHA256 abaixo |
| Mac `~/Downloads/CMP223-Etapa2-entrega/` | Cópias dos pacotes da Etapa 2 | Iguais às do PCAD (mesmos SHA256) |
| Mac `~/Documents/ChatGPT/CMP223/etapa2-revisada` | Clone do Codex | Limpo, commit `894a5c1`, contido no GitHub [CERTEZA] |

## 3. Fontes das aulas (SHA256, conferido no Mac em 02/11/2026)

```
ade07a51b6203ee108d20a46c8de9de028ccf1cd6dc084af1923630adf31c31b  2020_ERAD_RS_Controle.pdf
e1473f04f8fa4db9c2a0593fe25576cac0047c34e7cd30b71622c36e0db685ce  2020_ERAD_RS_Controle_slides.pdf
29ab133df06a3258d46c794e386c9eec4c1defa4522a2f19d698f7e943e84940  5_design_of_experiments.pdf
369a381c15a4ebf09b8823570514c5c076302f7bddeb523577a37bedf5cccb60  CMP223-Plano.pdf
0ecde2a1347514e60b8249b141bc6034b58a0759305c2307148ab72c30adaa2e  Check-list-good-graphics-tableau-en.pdf
41cc91375e10f70e63afe056d79dfa70c926861472715a136f4f6c4de2f6e209  aula01-apresentacao.pdf
d5fa1b96df8f5cdaa27a9f2c11617fbd9850c5fc9e84e886452e5674400b59b7  aula01-visao-geral.pdf
6b91fdf2186344c2470ab8288e4bc72b50432c7f75ee5ae5b60ffd25ca2ececa  aula02-erros-comuns.pdf
45bf456bd4bb57b04a6055462e6cf09b1682a78002c3575d643eb21758bdbb95  aula03-selecao.pdf
3859aed0571f6ef0558b9b762e55b7b9a755da4897d4144ef584a130bb5861b9  aula04-selecao-metricas.pdf
6fb85280032f418afe9fe2715b077ea679c8b1f272b72ae06adb80c55a930789  aula09-exp-design.pdf
04cc6f54390d3af729ce78e32da8727840b5f701a93599ab8e3a3a1865d841ec  aula10-workload-pt-br.pdf
617b2609be6801f43a2a81772921b9248226c393b4900a5edd1bf8d56ba0e230  aula11-medicao-pt-br.pdf
1a31405a2a8b376091a968715c2326629f6ee08f1a18b860054a0e03dd08508d  aula11-medicao.pdf
a9bccd963a88d9d3c6595ecad9ed0f7ee43f0dec76186ef9aec7921f381dc4ed  aula12-instrumenta.pdf
95d216f03e4beca7bcb4fbf927a959e99fae5f5ad26d4c1bab21bcf681c50680  aula19-viz.pdf
af7dbcb0ac1471870bf09b86b11d1672016b6b06d3899b35e73de31c45e2ddee  lecture_SMPE_overview.pdf
cdb192af1c8c0dcbc7322912a2ddc56556099283513249dcc3455afbfed7bb1e  lecture_epistemology.pdf
74e7fbdc08ad6fcb60ed46c3d82bcc5cf73e18965184360acda06769731bc576  lecture_literate_programming.pdf
ae3a929db4a4ca780ac96a2ac48ad7db52b4c9ddc8e47c929c26719488905a0e  lecture_reproducible_research.pdf
```

## 4. Pontas soltas (todas registradas, com responsável)

| # | Pendência | Responsável | Quando |
|---|---|---|---|
| 1 | **Repositório do GitHub é privado** [CERTEZA: API pública responde 404]; o relatório cita a URL, e o professor não consegue abrir | Autor: tornar público (licenças já existem) ou convidar o professor | antes da entrega |
| 2 | Publicar no Zenodo (DOI) | Agente prepara (`scripts/preparar_zenodo.sbatch <tag>`); autor envia e publica | depois que as campanhas terminarem |
| 3 | Depósito no ambiente da UFRGS indicado pelo professor | Autor confirma qual; agente prepara os arquivos | depois do Zenodo |
| 4 | Campanhas em curso: replicação, diagnóstico do Lunaris, validação cruzada, afinidade NUMA | Agente: ao fim, sincronizar dados, logs, verificação e caderno das complementares | ao terminar |
| 5 | Relatório: marcadores `\acompletar` (NUMA, Lunaris, replicação, validação cruzada, DOI, revisão final) | Agente preenche com os dados; autor revisa | ao terminar |
| 6 | Pacote da Etapa 2 de 30/10 não contém os ajustes de 01–02/11 nem os logs do Slurm | Agente refaz quando a Etapa 2 for fechada | antes de 08/11 |
| 7 | Compilar no Overleaf, conferir bibliografia e e-mail do relatório | Autor | antes da entrega final |
| 8 | Poti2 fora do ar desde 29/10 | Relatar campanhas complementares sem ele se não voltar | — |
| 11 | Proteção contra apagamento: regras do GitHub (impedir exclusão e *force push* das branches e tags de entrega), Zenodo (cópia imutável com DOI), Software Heritage (arquivo permanente de repositórios públicos), cópias completas no PCAD e no Mac | Autor configura as regras no GitHub; agente prepara o Zenodo | com a publicação |
| 9 | Branch `codex/etapa2-auditoria-2026-10-26` não mesclada | Decisão registrada: não mesclar; conteúdo útil já preservado | — |
