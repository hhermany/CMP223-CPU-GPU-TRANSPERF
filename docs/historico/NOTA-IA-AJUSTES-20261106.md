# Nota para a próxima IA: ajustes de 06/11/2026

Ler junto com `docs/historico/PASSAGEM-OUTRA-IA-20261104.md` (regras e mapa) e `docs/historico/NOTA-CONTINUACAO-IA-20261105.md` (histórico).
Estado: commit atual do branch `etapa3` no PCAD; reconstrução 835522 (commit `f5ad2f8`): 72 idênticos, 2 idênticos
exceto metadados, 0 diferentes, 0 não regenerados.

## O que mudou hoje, e por quê

| Mudança | Por quê | Onde |
|---|---|---|
| Resposta dos administradores do PCAD incorporada: Cidia com MaxReadReq 512 e MaxPayload 128 bytes (a GPU aceita 256) | pela regra registrada, o MaxReadReq não explica o limite (e o kernel, com o mesmo MaxReadReq, chega a 74% do enlace); a causa segue em aberto | `dados/diagnosticos/cidia-concorrencia-20261104/lspci-administradores-20261105/`, `diagnosticos/cidia-concorrencia-20261104/RESULTADO.md`, relatório, slide 6 |
| Saude de volta, com duas GPUs (os administradores retiraram a que falhou): cópia pela CPU (9,86 GB/s) e auditoria do enlace (76%) | completar os estudos que estavam pendentes; auditoria agora com os 11 hosts | `dados/diagnosticos/memcpy-host-20261102/`, `dados/diagnosticos/enlace-pcie-20261103/saude-835510/` |
| O teto min(β, m) da cópia pageable vale em 21 de 22 casos (exceção: Saude em D2H, 14% acima) | a frase anterior ("nunca passou") deixou de ser verdadeira com o Saude | relatório Seção 5, slide 7, README |
| Deck reorganizado na ordem do enunciado da Etapa 2 | crítica do autor: requisitos e a discussão das escolhas iniciais não estavam explícitos | `scripts/deck_etapa2_conteudo.py` |
| Novo slide 4: cada escolha da Etapa 1 como adequada, ajustada ou "não bastou", com evidência e ajuste | o enunciado pede validar os métodos discutindo as escolhas iniciais | slide 4 |
| Novo slide 9 (dificuldades e soluções, com o registro no Git) e slide 10 (cadeia de auditoria com exemplos) | requisito 3 e o requisito transversal de reprodutibilidade | slides 9 e 10; `docs/TRILHA-DE-AUDITORIA.md` |
| Situação e cronograma realistas: coleta concluída; análise **preliminar**, a rever com as aulas 20 a 26; Etapa 3 em 14 ou 16/12 | o deck dizia "Etapa 3 quase inteira", o que não condiz com as aulas que faltam | slide 1, README, `report-etapa2/` (resumo e "O que falta") |
| `docs/historico/ETAPA2-REQUISITOS.md` e `docs/TRILHA-DE-AUDITORIA.md` | mapa requisito → slide → Git, e conclusão → plano → dado → script → caderno | `docs/` |

## Termos do projeto (enunciado)

Etapa 1 · Proposta (entregue 10/09); Etapa 2 · Parcial (apresentação 09 ou 11/11; entrega no Moodle até 08/11);
Etapa 3 · Final com relatório (apresentação 14 ou 16/12; recuperação 23/12). Não chamar a análise atual de final.

## O que fazer a seguir (ligado às aulas que faltam)

| Aula (data) | Tema | O que rever no projeto |
|---|---|---|
| 20 (16/11) | Sumário de dados medidos | estimandos (média e mediana por job), CV e dispersão; caderno formal, seção de precisão |
| 21 (18/11) | Comparando alternativas com IC | comparações pareadas pinned × pageable e D2H × H2D; caderno de modelos, §2 e §4 |
| 22 (23/11) | Validação de distribuições e taxa de rejeição | normalidade das médias de job (QQ), bootstrap; caderno de modelos, §8 |
| 23 e 24 (25 e 30/11) | Regressão e modelos lineares | modelo t = c0 + α·K + B/β, pesos e resíduos; caderno de modelos, §1 e §5 |
| 25 e 26 (02 e 07/12) | Projetos com 2 e k fatores e replicação | alocação de variação do fatorial 10×2×2×4; caderno de modelos, §3 e §6 |
| 27 (09/12) | Simulação | fora do escopo (o trabalho é medição); mencionar só se o professor pedir |

Depois: relatório final (ACM), apresentação final (deck da Etapa 3: `scripts/montar_deck_etapa3.py`) e publicação dos
dados com DOI (só com instrução do autor).

## Como editar o deck

Editar `scripts/deck_etapa2_conteudo.py` no PCAD e rodar `python3 scripts/montar_deck_etapa2.py`; o .pptx é regenerado,
então edições feitas direto no PowerPoint se perdem. Conferir cada slide exportando as imagens no Keynote. Tempo total
atual: cerca de 9 min 40 s (campo `tempo` de cada slide).

## Pendências do autor

Declaração pessoal na seção de IA e reflexão do andamento (blocos azuis `\rascunho`); compilar os PDFs no Overleaf;
enviar a Etapa 2 ao Moodle até 08/11; decidir sobre o Zenodo.
