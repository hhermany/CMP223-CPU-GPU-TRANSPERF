# Conferência contra o enunciado (Projeto.pdf) antes da submissão — 05/12/2026

Base: commit `13d40ea`, build 843385 (campanha 3, jobs aprovados), pacote `CMP223-Etapa3-HenriqueHermany-20261205T1538Z-13d40ea` (job 843401). Legenda: ✔ conferido ·
👤 parte do Henrique, pendente.

| Item | Estado | Evidência |
|---|---|---|
| Relatório no template ACM Primary Article 2.14 (`acmsmall`) | ✔ | `report/relatorio.tex`; compila com 0 erro, 0 referência indefinida, 0 overfull |
| Corpo com no máximo 15 páginas, sem as referências | ✔ | `report/relatorio.pdf`: 16 páginas; as referências começam no topo da página 16 |
| Material complementar separado | ✔ | `report/material-complementar.pdf` (34 páginas), referências cruzadas com o corpo |
| Apresentação entre 6 e 8 slides | ✔ | `entrega-e3/slides/CMP223-E3-Apresentacao.pptx` e `.pdf`: 8 slides; `SLIDES_CONFERIDOS_OK` (título, pergunta, identidade da E2, ≥ 14 pt projetado) |
| Resposta explícita à pergunta de pesquisa | ✔ nos números, 👤 no texto | Slide 1: host mais rápido por memória, direção e faixa de tamanho, e onde a diferença não foi detectada; Tabela de líderes no relatório. A conclusão em texto (seção 7) é do autor |
| Declaração de uso de IA com os seis itens | ✔ estrutura, 👤 item 5 | Seção 9 tem os seis itens; o item 5 (verificação humana, em 1ª pessoa) é do autor; slide 8 resume os seis |
| Código e dados reproduzíveis | ✔ | `sbatch entrega-e3/construir.sbatch` (um comando); pacote extraído reexecuta o build com 65 tabelas idênticas; aquecimento refeito (`AQUECIMENTO_REPRODUZIDO_OK`) |
| Nenhum número digitado à mão | ✔ | `AUDITORIA_NUMEROS_OK` (`scripts/auditar_numeros_digitados.py . --estrito`) |
| Nenhum número de campanha errada | ✔ | todos os números do texto saem de `numeros.csv` do build da campanha 3; as campanhas de 28/10 e 21/11 só aparecem identificadas pela data (macros `nVerAnt*`, `nSemFormal*`); a re-revisão independente de `b38fd6c` achou os resultados numéricos consistentes |
| Dados com hash | ✔ | `verificar_dados_git.py`: todas as campanhas e os dois pilotos conferidos, nenhum problema |
| Mapa de figuras e eixos com hash | ✔ | `MAPA_HASHES_OK`; o pacote refaz o mapa e ele sai igual ao do commit |
| Sem texto azul de rascunho e sem `[REVISAR]` | 👤 | 5 blocos `\rascunho` no relatório e 20 `[REVISAR]` no caderno, mantidos de propósito como parte do autor; roteiro em `docs/revisao/ROTEIRO-AUTOR-R030.md` |
| Pacote final do commit final | ✔ para `13d40ea`, refazer depois da escrita | `CMP223-Etapa3-HenriqueHermany-20261205T1538Z-13d40ea` (job 843401): 7.043 arquivos, `PACOTE_OK`; gerado com `CMP223_ACEITA_MARCAS=1` só porque as marcas do autor ainda estão lá |
| Envio no Moodle | 👤 | depois da escrita: `sbatch scripts/empacotar_etapa3_final.sbatch` (sem a variável) e `sbatch scripts/empacotar_moodle.sbatch`; o autor envia até 13/12, 23:59 |
| Ensaio cronometrado e defesa | 👤 | `entrega-e3/COLA-APRESENTACAO.md` e `docs/revisao/DEFESA-ORAL-20261205.md` |
