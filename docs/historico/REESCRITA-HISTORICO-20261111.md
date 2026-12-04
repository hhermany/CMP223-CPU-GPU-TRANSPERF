# Reescrita do histórico — 2026-11-11

## O que mudou

Nas branches `etapa3` (clone `cmp223-etapa3`, 269 commits) e `etapa3-piloto` (clone `cmp223-etapa3-piloto`, 141 commits):

1. Removidas as linhas `Co-Authored-By:` das mensagens de commit (136 na `etapa3`; 31 na `etapa3-piloto`). Nenhum outro texto da mensagem foi alterado.
2. Autor `hhermany <32819628+hhermany@users.noreply.github.com>` (5 commits de 04/11, prefixo `report-etapa2:`) trocado para `Henrique Hermany <hhhermany@gmail.com>`, a identidade padrão do projeto.

Datas de autoria e de commit foram preservadas.

## O que não mudou

- **Árvores de arquivos:** em todos os commits, a árvore (`git rev-parse <commit>^{tree}`) é idêntica à anterior. Por isso os hashes de conteúdo citados nos documentos (por exemplo, os 10 arquivos do snapshot da campanha formal) continuam válidos.
- **Número e ordem dos commits.**
- **Committer GitHub** em 5 commits feitos pela interface web: não foi alterado. É a identidade da plataforma, não um trailer nem autor do projeto.

## Mapa de hashes

Cada hash antigo, o novo e a árvore estão em [mapa-reescrita-historico-20261111.csv](mapa-reescrita-historico-20261111.csv). Hashes citados em documentos anteriores (`3266ee8`, `1f64631`, `2164495`, `667ddb2`, `0894c08`, `1f33443`, e outros) devem ser traduzidos por esse mapa.

## Backup

- `~/cmp223-backups/pre-reescrita-etapa3-20261111.bundle` (no PCAD, fora do repositório), contendo `etapa3` e `etapa3-piloto` antes da reescrita. Verificado com `git bundle verify`.

## Verificação

- 269 de 269 árvores iguais na `etapa3`; 141 de 141 na `etapa3-piloto`.
- Trailers `Co-Authored-By` restantes nas duas branches: 0.
- Autores fora do padrão nas duas branches: 0.

## Proteção contra recorrência

- Hook `commit-msg` local nos dois clones (`.git/hooks/commit-msg`): recusa commit com `Co-Authored-By:`. Testado: o commit de teste foi recusado. Hooks não são versionados; em outro clone, reinstale.

## Fora do escopo desta reescrita

Ficaram intactas, e precisam de decisão separada:

- `origin/main` (11 commits com trailer), `origin/codex/etapa2-auditoria-2026-10-26` (12) e `origin/etapa2-entrega` (12). Reescrever `main` afeta a branch padrão e qualquer clone existente.
- Branches locais `backup-analise-44eeded` e `etapa2-quatro-analises-r`, que não são publicadas.
