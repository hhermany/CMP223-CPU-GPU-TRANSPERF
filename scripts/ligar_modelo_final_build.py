# Liga entrega-e3/R/modelo_final.R ao build (depois de modelo.R) e copia M8/M9 para o relatório (30/11).
p = "entrega-e3/construir.sbatch"; s = open(p, encoding="utf8").read()
if "modelo_final.R" not in s:
    a = 'R "$E/R/modelo.R" "$DADOS" "$HW" "$TAB" "$FIG"'
    i = s.index(a); j = s.index("\n", i) + 1
    s = s[:j] + 'R "$E/R/modelo_final.R" "$TAB" "$HW" "$FIG"            # o modelo do experimento: estatístico × físico, parcimônia, validação (Aula 25, 30/11)\n' + s[j:]
    b = "$FIG/M7-alocacao-variacao.pdf"
    assert s.count(b) == 1
    s = s.replace(b, b + " $FIG/M8-modelo-final-residuos.pdf $FIG/M9-escolha-do-modelo.pdf")
    open(p, "w", encoding="utf8").write(s)
print("BUILD_LIGADO")
