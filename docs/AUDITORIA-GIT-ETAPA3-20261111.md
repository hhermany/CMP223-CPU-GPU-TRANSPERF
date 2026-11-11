# Auditoria do git — branch etapa3 — 2026-11-11

Estado auditado: HEAD local da branch `etapa3` no clone `~/cmp223-etapa3`.

## 1. Números

- Commits na branch: 267.
- Commits com `Co-Authored-By`: 136. Desses, 125 citam `Claude Opus 5.5` e 11 citam `Claude Sonnet 5`.
- Commits com `Generated with`: 0.
- Autor `Henrique Hermany <hhhermany@gmail.com>`: 262 commits.
- Autor `hhermany <32819628+hhermany@users.noreply.github.com>`: 5 commits, todos de 2026-11-04, prefixo `report-etapa2:`.
- `origin/etapa3` tem 136 trailers. Ou seja, o trailer já está no histórico publicado.
- Local está à frente de `origin/etapa3` só nos commits novos desta reconstrução (`2164495`, `667ddb2`, `0894c08` e os desta auditoria). Nenhum deles foi enviado.

## 2. Conflito com a regra do projeto

A regra do projeto (memória de trabalho, `git-sem-coautoria-ia`) é: commits CMP223 só com `Henrique Hermany`, sem trailer `Co-Authored-By`. Os 136 trailers contradizem essa regra. Os 5 commits com identidade de GitHub diferente também contradizem a identidade padrão.

Os commits com trailer são anteriores a esta reconstrução, feitos durante o trabalho assistido. A auditoria não os reescreve.

## 3. Opções

| Opção | O que faz | Custo | Precisa de confirmação? |
|---|---|---|---|
| A | Manter o histórico e registrar a situação aqui | Nenhum; o trailer continua visível | Não |
| B | Corrigir só os commits locais não publicados, se algum tiver trailer | Baixo; só reescreve o que não saiu da máquina | Sim, antes de reescrever |
| C | Reescrever a branch inteira: remover trailers e padronizar autor (136 + 5 commits) | Muda todos os hashes desde o primeiro commit com trailer; exige force-push no `origin/etapa3`; quem já clonou precisa refazer | Sim, explicitamente |

## 4. Recomendação

- Agora: opção A para o histórico publicado, e garantir que os commits locais novos não tenham trailer (é o caso dos commits desta sessão).
- Decidir com o autor entre B e C. C só vale a pena se o repositório ainda não tiver sido usado por outras pessoas ou pela outra IA.
- Para evitar a recorrência: um hook `commit-msg` local que recusa trailer `Co-Authored-By` em `etapa3`. Não instalado; depende de autorização.

## 5. Verificações feitas nesta auditoria

- Conferência dos hashes de arquivo do snapshot com `3266ee8` (10 de 10).
- Conferência dos 442 archives por SHA-256 (442 de 442).
- Identificação do Sirius confirmada em archive e inventário (ver errata E1).
