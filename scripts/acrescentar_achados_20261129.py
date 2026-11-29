# Acrescenta ao docs/ACHADOS-E3.md os achados A11 e A12 (registrados no Projeto em 26/11, faltavam no Git).
p = "docs/ACHADOS-E3.md"; s = open(p, encoding="utf8").read()
if "### A11" not in s:
    s += """
### A11 (26/11): auditoria do material complementar
O c1 tinha 205 números digitados e não passava pela auditoria; parte vinha da campanha de 28/10 e contradizia o corpo (tabelas de precisão, ficha, resposta e complementares, figura de alocação; tabela de resposta em razões). Corrigido: números da campanha final por macro (`numeros.R`), campanha de 28/10 e complementares recalculadas por diferença (`entrega-e3/R/complementares.R`), números de diagnóstico com fonte em `docs/regras/numeros-permitidos.csv`, auditoria cobrindo o c1, figura M7 da campanha final. Commits 15e6836 e bae44ff; build 841378.

### A12 (26/11): erro de processo, builds na campanha errada
Os builds 841348, 841350 e 841377 rodaram por engano a campanha de 28/10 (padrão antigo do `construir.sbatch`), e as saídas de dois deles foram commitadas como campanha 3. Corrigido com a campanha da entrega num lugar só (`entrega-e3/CAMPANHA-FINAL.txt`) e uma trava que para o build; build 841378 refeito na campanha 3. Commits 3ab4b17 e bae44ff.
"""
    open(p, "w", encoding="utf8").write(s)
print("ACHADOS_OK")
