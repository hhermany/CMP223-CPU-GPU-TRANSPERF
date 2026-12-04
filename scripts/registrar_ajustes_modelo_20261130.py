# Ajustes de coerência depois do modelo do experimento (30/11): conferência, proposta de corte e checklist.
p = "entrega-e3/CONFERENCIA-FINAL.md"; s = open(p, encoding="utf8").read()
s += """
## 8. O modelo do experimento (30/11, Aula 25)

- Pedido do professor na aula de 30/11: construir o modelo do experimento, explicá-lo e pô-lo na conclusão. Feito: `entrega-e3/R/modelo_final.R`, seção 5.7 "O modelo do experimento", resumo, Figura M9, M8 no complementar, caderno 7b, slide 5 e a frase do modelo no slide 8 (take away).
- Coerência: a seção 07 (rascunho de agente, a ser assumida pelo autor) passou a citar o modelo final no primeiro parágrafo e na recomendação de estimativa de custo; antes citava o modelo de três parâmetros.
- AIC: com o segundo regime de banda na comparação, a contagem das seis classes é feita contra os modelos mais simples, e o regime de banda é julgado à parte pela parcimônia (ganho de previsão desprezível). Corrigido em 30/11 depois de o build 842183 mostrar a contagem trocada.
- Revisão pedida ao Codex: `docs/PEDIDO-REVISAO-CODEX-MODELO-20261130.md`.
"""
open(p, "w", encoding="utf8").write(s)
p = "docs/historico/PROPOSTA-CORTE-15-PAGINAS.md"; s = open(p, encoding="utf8").read()
s += """
**Atualização (30/11):** com a seção do modelo do experimento (cobrada pelo professor), o relatório passou a 20 páginas. A seção 5.7 nova não deve ser cortada; o item 1 (tabela dos cinco testes dos resíduos) continua o primeiro candidato a ir para o complementar, porque a seção nova já resume o resultado. Corte necessário agora: cerca de 3 páginas.
"""
open(p, "w", encoding="utf8").write(s)
print("AJUSTES_OK")
