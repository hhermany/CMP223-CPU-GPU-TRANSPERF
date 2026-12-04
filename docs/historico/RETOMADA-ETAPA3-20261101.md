# Retomada do CMP223 — Etapa 3 em andamento (01/11/2026, 22h BRT)

Documento para que outra IA, outro chat ou o próprio autor retome o trabalho sem depender de conversas anteriores. Lê-se de cima para baixo. Se algo aqui divergir do Git, vale o Git; se divergir do caderno datado (`docs/CADERNO-ETAPA3-PILOTO-P20.md`), vale o caderno.

## 00. Atualização de 03/11/2026, noite (vale sobre o resto)

- **Deck da Etapa 2 (10 slides, 10 minutos, denso por pedido do autor):** conteúdo em `scripts/deck_etapa2_conteudo.py`
  (tabelas, figuras e notas completas por slide), gerado por `scripts/montar_deck_etapa2.py` →
  `presentation/etapa2-final/CMP223-Etapa2-Apresentacao.pptx`. Rascunho da Etapa 3: `scripts/montar_deck_etapa3.py`.
- **Tag candidata:** `etapa2-candidata-20261103` (não é a entrega final; faltam os textos do autor em azul).
- **Zenodo:** pacote montado e validado em `~/cmp223-zenodo-etapa2-candidata-20261103/` (PCAD), sem publicar;
  publicação e DOI só com o autor.
- **Novos estudos:** auditoria do enlace PCIe (`diagnosticos/enlace-pcie-20261103/`; Grace2 e Hype5 na fila), cópia
  pela CPU (`diagnosticos/memcpy-host-20261102/`), modelo validado em dados novos, auditoria de saídas.
- **Acesso:** o SSH do PCAD já bloqueou duas vezes por excesso de conexões; usar uma única conexão reaproveitada
  (`ControlMaster`).

## 0. Atualização de 02/11/2026, tarde

- **Decisão do autor:** a entrega da Etapa 2 é o relatório da Etapa 3 em rascunho avançado, mais a seção de andamento
  (`report-etapa2/main.tex` usa as seções de `report/sections/` e acrescenta `sections/10-andamento.tex`).
  Texto pronto até quinta, 05/11; sexta, 06/11, revisão do autor e ensaio; Moodle até 08/11, 23h59, pelo autor.
- **Outra IA no Mac (slides etc.):** `docs/historico/PASSAGEM-OUTRA-IA-20261102.md`; figuras PNG em `report/figuras/png/`; roteiro em `presentation/etapa2-final/ROTEIRO.md`.
- **Ponto de entrada para escrever:** `docs/historico/AVALIACAO-ETAPA2-20261102.md` (resposta em 5 frases, testes, traces,
  erros, figuras, lições, perguntas em aberto).
- **Novo hoje:** `analysis/resposta_pergunta.py` (ficha, meia banda, fracionamento, direção); 5 figuras novas e 3 das
  complementares; diagnóstico do Cidia (`diagnosticos/cidia-banda-20261102/`); o NUMA explica a assimetria D2H
  paginável do Grace2.
- **Overleaf:** `python3 scripts/empacotar_overleaf.py` gera os 3 zips; o autor importa por Upload Project (o agente
  não tem acesso à conta).
- **Pendente:** Hype5 (complementares e IOMMU na fila), Poti2 (fora do ar), IOMMU de Blaise, Tupi4 e Grace2;
  slides, roteiro e pacote `.tgz` da Etapa 2.

## 1. Estado em uma frase

A Etapa 2 está pronta para entrega (tag `etapa2-entrega-20261030`, pacotes validados, envio ao Moodle pelo autor até 08/11/2026); a campanha formal da Etapa 3 está concluída e analisada (442 jobs, meta atingida em 1.750/1.760 combinações); três campanhas complementares estão rodando no PCAD desde 01/11 (replicação temporal, diagnóstico do Lunaris e validação cruzada); o relatório final no template ACM está redigido em `report/relatorio.tex`, com 5 marcadores `\acompletar{...}` que dependem dessas campanhas e da revisão do autor.

## 2. Onde está cada coisa

| O quê | Onde |
|---|---|
| Repositório | `https://github.com/hhermany/CMP223-CPU-GPU-TRANSPERF` |
| **Branch vigente** | **`etapa3`** (contém Etapa 2, piloto, formal e Etapa 3) |
| Entrega da Etapa 2 | tag `etapa2-entrega-20261030` (commit `6ae371e`); branch `etapa2-entrega` é histórica |
| Piloto P20 (código) | branch `etapa3-piloto` (já contida em `etapa3`) |
| Branch do Codex | `codex/etapa2-auditoria-2026-10-26` em `a18f5d9`: **8 commits de 26–27/10 feitos por outra sessão, não mesclados em `etapa3`** (ver seção 9) |
| Clone de trabalho no PCAD | `~/cmp223-etapa3` (branch `etapa3`) |
| Execuções no PCAD | `~/cmp223-etapa3-runs/` (formal, replicação, diagnóstico, validação cruzada, inspeção) e `~/cmp223-etapa3-piloto-runs/` (piloto, confirmações, testes) |
| Pacotes da Etapa 2 | PCAD `~/cmp223-entregas/` e, no Mac do autor, `~/Downloads/CMP223-Etapa2-entrega/` (pacote principal, pacote de dados, PPTX, PDF, recibos) |
| Relatório final | `report/relatorio.tex`, `report/referencias.bib`, `report/tabelas/`, `report/figuras/` |
| Caderno de decisões | `docs/CADERNO-ETAPA3-PILOTO-P20.md` (todas as decisões e resultados datados, com erratas) |

## 3. Como acessar

- **PCAD:** `ssh pcad` (alias em `~/.ssh/config` do Mac; host `gppd-hpc.inf.ufrgs.br`, usuário `hhermany`, chave `~/id_ed25519_pcad`, que tem senha). Para uso não interativo, o autor carrega a chave uma vez: `ssh-add --apple-use-keychain ~/id_ed25519_pcad`. A conexão compartilhada do SSH às vezes trava; use `ssh -o ControlMaster=no -o ControlPath=none pcad ...`.
- **GitHub:** push **só a partir do PCAD**, com a chave dedicada: `GIT_SSH_COMMAND="ssh -i ~/.ssh/id_ed25519_cmp223_github -o IdentitiesOnly=yes" git push`. O Mac não publica no GitHub; **não contornar** (não levar arquivos do Mac para o PCAD para publicá-los). Copiar do PCAD para o Mac é permitido.
- **Ferramentas no PCAD:** o frontend não pode receber instalações. Python 3.11 só com biblioteca padrão; R/ggplot2/RMarkdown/pandoc no pack Guix já validado (`~/cmp223-preflight-819298/repo/CMP223-CPU-GPU-TRANSPERF/environments/guix-pack-extracted-832008`), usado via Slurm com `unshare` + bind de `/gnu/store` (ver `workflow/*.sbatch`; o nó `bali2` não serve para isso). Não há LaTeX no PCAD nem no Mac: o relatório é compilado no Overleaf. O Mac tem Keynote (usado para renderizar slides para revisão).
- **Slurm:** conta `gppd`, QoS `short` (até 2 h por job, 10 rodando, 25 na fila por usuário). Nunca rodar benchmark no frontend.

## 4. Pergunta, meta e decisões fixadas

Pergunta: como volume B (1 KiB–256 MiB), memória do host M (pageable/pinned), direção D (H2D/D2H) e número de chamadas K (1/4/16/64, dividindo o mesmo B) se associam ao tempo até a conclusão da cópia, observado pelo host, em 11 configurações do PCAD. Meta da Etapa 1 (Jain cap. 13): IC95% com semi-amplitude relativa ≤ 5% por condição, com a média de cada job como unidade amostral.

Decisões do autor (registradas em `docs/DECISAO-CAMPANHA-FORMAL-ETAPA3.md` e no caderno): reaproveitar os 15 jobs v3 de 26/10 no piloto; N = 30 repetições por job (o custo de cada repetição é de 7 a 60 s, então mais repetições não barateiam a meta; a recomendação de N = 100 foi retirada por errata); J conservador por host (limite superior 95% do desvio, o maior entre os dois estimandos); média como estimando principal e média das medianas por job como secundário; campanhas complementares de 01/11.

## 5. Campanhas

| Campanha | Plano (registrado antes) | Snapshot no PCAD | Jobs | Estado em 01/11 22h | Resultado |
|---|---|---|---:|---|---|
| Piloto P20 | `workflow/piloto-v3-p20-20261027.json` | `~/cmp223-etapa3-piloto-runs/p20-20261027` | 220 | concluído | `manuscript/etapa3-piloto-p20/analise-final-20261028/` |
| Confirmação Cidia N=100 | `workflow/confirmacao-cidia-n100-j10-20261027.json` | `.../conf-cidia-n100-20261027` | 1 | encerrada (tempo esgotado; errata) | caderno |
| Testes de SIGTERM | `workflow/teste-sigterm-lunaris-20261028.json` | `.../teste-sigterm-lunaris-20261028` e `...b` | 2 | concluído | `manuscript/etapa3-confirmacao/teste-sigterm-lunaris-20261028/` |
| Confirmação Lunaris | `workflow/confirmacao-lunaris-n30-j28-20261028.json` | `.../conf-lunaris-n30-j28-20261028` | 28 | concluída: 159/160 | `manuscript/etapa3-confirmacao/conf-lunaris-n30-j28-20261028/` |
| **Formal** | `workflow/campanha-formal-etapa3-20261028.json` | `~/cmp223-etapa3-runs/formal-20261028` | 442 | concluída, sem falhas | `manuscript/etapa3-formal/` |
| Replicação temporal | `workflow/replicacao-temporal-20261101.json` | `~/cmp223-etapa3-runs/repl-20261101` | 55 | **rodando** (5/55) | — |
| Diagnóstico Lunaris | `workflow/diagnostico-lunaris-20261101.json` | `~/cmp223-etapa3-runs/lundiag-20261101` | 40 | **rodando** (3/40) | — |
| Afinidade NUMA | `workflow/numa-afinidade-20261102.json` (projeto gerado por `scripts/gerar_projeto_numa.py`) | `~/cmp223-etapa3-runs/numa-20261102` | 40 | submetida em 02/11 | — (análise: `analysis/numa_afinidade.py --numa <snapshot> --plan workflow/numa-afinidade-20261102.json --out manuscript/etapa3-formal/numa`) |
| Validação cruzada | `workflow/validacao-cruzada-20261101.json` | `~/cmp223-etapa3-runs/xval-20261101` | 33 | **rodando** (18/33: 6 hosts completos) | parcial: concordância de 0,1–0,7% em ≥ 4 MiB pinned nas NVIDIA |

Em 01/11 22h: `poti2` estava fora do ar ("Node unexpectedly rebooted"), então seus jobs de replicação e validação cruzada ficam na fila até o nó voltar; tupi4, grace2, blaise e hype5 estavam ocupados por outros usuários (liberação prevista em 7 h, 8 h, 18 h e 21 h).

### Como acompanhar (no PCAD)

```bash
R=~/cmp223-etapa3-runs
for c in repl-20261101 lundiag-20261101 xval-20261101; do python3 $R/$c/scripts/estado_piloto_v3.py --root $R/$c; done
squeue -u hhermany
```

Situações: COMPLETO, CORRENTE (rodando com sucessor na fila), ÚLTIMO, AGUARDANDO NÓ, FALHA (precisa revisão) e PARADO (incompleto sem job na fila). **Para retomar um host PARADO** (por exemplo, se uma submissão encadeada esbarrou no limite de 25 na fila): `python3 $R/<campanha>/scripts/submeter_piloto_v3.py --root $R/<campanha>` (idempotente; nunca duplica). Cada job identifica-se, empacota-se (`archives/<host>/*.tar.gz` + `.sha256`) e registra-se em `registro-*.jsonl`, inclusive em falha ou tempo esgotado. As correntes do Slurm terminam sozinhas no J planejado; não há processo externo a encerrar.

## 6. Como analisar quando as campanhas terminarem

Na raiz de `~/cmp223-etapa3`, preferencialmente em job de CPU (`sbatch --partition=shared --qos=short --wrap "..."`):

```bash
R=~/cmp223-etapa3-runs; F=manuscript/etapa3-formal
python3 analysis/replicacao_temporal.py --repl $R/repl-20261101 --formal $F/medias-por-job/medias-por-job-formal.csv --out $F/replicacao
python3 analysis/validacao_cruzada.py --xval $R/xval-20261101 --formal $F/analise-final-20261030T0200Z/condicoes.csv --out $F/validacao-cruzada
python3 analysis/diagnostico_lunaris.py --diag $R/lundiag-20261101 --formal $F/medias-por-job/medias-por-job-formal.csv --out $F/diagnostico-lunaris
sbatch workflow/figuras-relatorio.sbatch     # regera as figuras do relatório, incluindo replicação e validação cruzada
```

Depois: reempacotar os logs do Slurm de todas as campanhas (como em `reproducibility/evidence-archives/logs-slurm-todas-campanhas-20261102.*`, que não estavam no pacote de dados da Etapa 2), copiar os registros (`registro-*.jsonl`) de cada snapshot para a pasta de resultado correspondente, gerar `SHA256SUMS`, registrar no caderno (pergunta, evidência, interpretação permitida, limites, decisão) e preencher o relatório. Os scripts de análise foram escritos e commitados **antes** dos resultados, com as regras dos planos.

## 7. Análises já feitas (dados formais)

- Precisão: `manuscript/etapa3-formal/analise-final-20261030T0200Z/` (média e mediana por job).
- Efeitos: `manuscript/etapa3-formal/efeitos-20261030/` e caderno `manuscript/etapa3-formal/caderno/caderno-etapa3-formal.html`.
- Modelos, comparações pareadas e alocação de variação: `manuscript/etapa3-formal/modelos/` e `caderno-etapa3-modelos.html` (fonte `analysis/caderno-etapa3-modelos.Rmd`). Principais números: modelo t = c₀ + α·K + B/β com erro mediano de 2–5% nos jobs retidos nos hosts NVIDIA (pinned), 11–21% nas AMD (ajuste ruim; o β do Lunaris D2H passa do físico); dois regimes reduzem o erro do pageable de ~10% para 3,5%; nas NVIDIA pageable é mais rápido em H2D até 16 KiB, nas AMD pinned nunca é mais lento; ANOVA: B ~82%, K ~11%, B × K ~6%, job ≤ 0,006%.
- Tabela de médias por job: `manuscript/etapa3-formal/medias-por-job/medias-por-job-formal.csv` (70.720 linhas, de `analysis/tabela_jobs.py`).
- Ambiente: `manuscript/etapa3-formal/ambiente/ambiente-hosts.csv` e `report/tabelas/ambiente.tex` (de `analysis/tabela_ambiente.py`).
- Reprodução da formal a partir dos brutos: `scripts/reproduzir_formal_de_brutos.py` (diferença relativa máxima 4 × 10⁻¹⁶).

## 8. Relatório final

`report/relatorio.tex` (classe `acmart`, `acmsmall`, português), `report/referencias.bib`, tabelas geradas por `analysis/tabelas_relatorio.py` e `analysis/tabela_ambiente.py`, figuras por `analysis/figuras_relatorio.R` (`workflow/figuras-relatorio.sbatch`). Para compilar: subir a pasta `report/` inteira no Overleaf (a classe `acmart` já existe lá). Critérios da Etapa 3 e pesos: `manuscript/references/Projeto-requisitos.pdf`, seção 4.1 (RESUL 6, RELAT 6, OPIN 10, demais 2–4).

Marcadores `\acompletar{...}` restantes (procurar por `acompletar` no `.tex`):
1. Seção Variabilidade: resultado do diagnóstico de 40 jobs no Lunaris.
2. Seção Replicação temporal: cobertura do intervalo de predição por configuração.
3. Seção Validação cruzada: configurações restantes (tupi4, grace2, hype5, blaise; poti2 se voltar).
4. Discussão, validade externa: datas da replicação.
5. Uso de IA, verificação: revisão final do autor.

Pendências do autor no relatório: conferir os dados bibliográficos de `referencias.bib`; confirmar o e-mail (está o do Git, `hhhermany@gmail.com`); revisão de todo o texto.

## 7a. Identificadores de commits antigos

Em 02/11/2026 o histórico foi revisado (autor padronizado como Henrique Hermany <hhhermany@gmail.com>; nenhum dado, código ou data alterado). Identificadores de commit citados em documentos e dados anteriores a essa data são os antigos: use `reproducibility/historico-git/mapa-commits-20261102.csv` para achar o correspondente atual. Todo commit deve usar **apenas** `hhhermany@gmail.com`.

## 7b. Integridade e pontas soltas

**`docs/historico/INVENTARIO-INTEGRIDADE-20261102.md`**: onde está cada coisa (Git, PCAD, Mac), por que algo fica fora do Git, SHA256 das aulas e a lista de pontas soltas com responsável. Dados brutos de todas as campanhas em `dados/campanhas/` (verificar: `python3 scripts/verificar_dados_git.py .`; atualizar: `bash scripts/sincronizar_dados_git.sh`). Zenodo: `sbatch scripts/preparar_zenodo.sbatch <tag>` depois das campanhas.

## 8a. Conformidade com as aulas e guia de clareza

**`docs/historico/CONFORMIDADE-AULAS-20261102.md`**: cada aula do Prof. Lucas → como o projeto atende → ajustes → o que falta e de quem; inclui as regras de clareza e um roteiro de 10 slides para a Etapa 2. Ler antes de escrever relatório ou apresentação.

## 8b. Controle experimental

Fatores, fatores fixados e parâmetros do ambiente (com o que é e o que não é controlável sem root, e onde cada um está registrado): **`docs/CONTROLE-EXPERIMENTAL.md`** e `workflow/variaveis-experimentais.json`. Projeto experimental gerado por código: `workflow/projeto-experimental-formal-*.csv` (`analysis/projeto_experimental.R`). Caderno único das campanhas complementares: `analysis/caderno-etapa3-complementares.Rmd` (`sbatch workflow/caderno-etapa3-complementares.sbatch`, executa as análises Python e grava em `manuscript/etapa3-formal/`).

## 9. Pendências e riscos

- **Branch do Codex com trabalho paralelo não mesclado** (`a18f5d9`, 26/10 22:58 a 27/10 06:53; 7 commits, 881 arquivos, quase todos `workflow/state-*.json` do coordenador antigo). A calibração foi de fato submetida: 10 jobs completos de 27/10, já preservados em `reproducibility/evidence-archives/codex-calibracao-v3-20261027.tar.gz` e fora das análises (caderno, entrada de 01/11 22h). A deck de entrega que ela mescla já está na `etapa3`. Recomendação: não mesclar; no máximo aproveitar a correção de `verificar_estado_projeto.py` (`17e0312`) se esse script voltar a ser usado. Decisão do autor.
- **Afinidade NUMA (02/11):** em cidia, hype5, draco3 e grace2 a GPU está no nó NUMA 1 e a campanha formal mediu com a CPU 0 (nó 0). Experimento CMP223-E3-NUMA em curso; o relatório precisa de um parágrafo em Ambiente/Limitações com o resultado, qualquer que seja.
- Etapa 2: envio ao Moodle até 08/11/2026 pelo autor; ensaio com `docs/historico/GUIA-DEFESA-ETAPA2.md`.
- Causa da alocação anômala do Lunaris (job 833832) ainda não identificada; o diagnóstico em curso estima a frequência e registra o estado de memória. A regra do plano não detecta o 833832; relatar as duas regras (principal e secundária, `docs/historico/DESVIO-DIAGNOSTICO-LUNARIS-20261102.md`) e a tabela por tamanho de cópia.
- Ensaio das três análises com dados parciais feito em 02/11 01h UTC (job 834841): rodam sem erro. Na validação cruzada, o Sirius (AMD) diverge também nos volumes grandes; o texto do relatório, que fala das NVIDIA, precisa de uma frase sobre as AMD quando a campanha terminar.
- poti2 fora do ar em 01/11; se não voltar, relatar a replicação e a validação cruzada sem ele.

## 10. Regras que continuam valendo

Registrar plano e previsão em commit antes de qualquer coleta; não remover jobs nem observações; não rodar benchmark no frontend; jobs só via Slurm, nó exclusivo; preservar falhas e tempo esgotado; escrever erratas em vez de apagar texto; envio ao Moodle e comunicação externa só com pedido explícito do autor; não regenerar chaves.

## 11. Erros já cometidos e corrigidos (para não repetir)

Ver as erratas no caderno: custo por repetição estimado só pela janela cronometrada (N = 100 retirado); worker que não registrava tempo esgotado (corrigido com `exec` + `--signal=B:TERM@60` e testado); `$(dirname $0)` em script Slurm aponta para o spool (usar caminho absoluto); commit não publicado antes de clonar outra branch; verificação de falhas no Mac usando `bc`, ausente no PCAD; `echo` do zsh interpretando escapes em JSON (usar `printf '%s'`).
