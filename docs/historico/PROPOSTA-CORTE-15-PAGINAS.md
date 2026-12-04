# Proposta de corte do relatório para 15 páginas (29/11/2026)

**Situação:** o relatório compilado do commit `92ea77d` tem 19 páginas; as referências começam na página 18, então o
texto ocupa cerca de 17 páginas. A meta (decisão do autor, 21/11) é no máximo 15 sem as referências. Faltam cortar
cerca de 2,3 páginas (uma página do acmsmall tem perto de 550 palavras).

**Princípio:** nada some. O que sai do corpo vai para o material complementar (`c1-complementar.tex`), com uma frase
no corpo apontando para lá. A decisão final é do autor.

| # | Trecho | Hoje | Proposta | Ganho estimado | Quem decide |
|---|---|---|---|---|---|
| 1 | 5.7, "Os resíduos acusam o experimento ou o modelo?" e a tabela | 286 palavras + tabela | duas frases no corpo (o experimento é válido; faltava o pedaço B/K); tabela e testes no complementar | 0,8 p | autor (eu faço o movimento) |
| 2 | 5.7, "Uso do modelo" e a tabela de predição | 153 palavras + tabela | uma frase no corpo; tabela no complementar | 0,5 p | autor (eu faço) |
| 3 | 5.5, "O custo de cada chamada depende do tamanho do pedaço" | 365 palavras | 150 palavras: o efeito, o teste registrado e o resultado; detalhes do P1/P2 no complementar | 0,4 p | autor (eu faço) |
| 4 | 07, "Para a administração do PCAD" | 166 palavras | vai inteiro para o complementar (é recomendação para os administradores, não para o leitor) | 0,3 p | **autor** (seção 07 é dele) |
| 5 | 5.1, "Uma configuração média não responde à pergunta" | 123 palavras | vai para o complementar; a figura F10 já mostra isso | 0,25 p | autor (eu faço) |
| **Total** | | | | **cerca de 2,3 p** | |

**Reserva, se ainda faltar:** encurtar a Introdução (470 palavras) para 350, mantendo as hipóteses (critério REV, peso
4, então com cuidado); e a seção 09 (584 palavras) para cerca de 450, mantendo os 6 itens.

**Não cortar:** a resposta à pergunta (5.1, Figura F10), os dois picos (pergunta direta do professor na E2), a seção
de dificuldades 6.1 (DIFF foi 0 na E2), a verificação 4.6 (BOAS) e a declaração de IA (exigida pelo enunciado).

Se o autor aprovar os itens 1, 2, 3 e 5, eu faço o movimento, rodo o build, compilo e confiro as páginas. O item 4 é
do autor.

**Atualização (30/11):** com a seção do modelo do experimento (cobrada pelo professor), o relatório passou a 20 páginas. A seção 5.7 nova não deve ser cortada; o item 1 (tabela dos cinco testes dos resíduos) continua o primeiro candidato a ir para o complementar, porque a seção nova já resume o resultado. Corte necessário agora: cerca de 3 páginas.
