# Corrige a contagem do AIC (30/11): as seis classes contra os modelos mais simples; o segundo regime de banda à parte.
p = "entrega-e3/R/modelo_final.R"; s = open(p, encoding="utf8").read()
a = 'melhor_aic <- fis_conf |> group_by(host, memoria, direcao) |> slice_min(AIC, n = 1) |> ungroup() |> count(modelo, name = "vence_aic")'
assert s.count(a) == 1
s = s.replace(a, '''# Menor AIC entre os modelos sem o segundo regime de banda; o regime de banda é julgado à parte (parcimônia pelo erro de previsão)
melhor_aic <- fis_conf |> filter(!grepl("regimes de banda", modelo)) |> group_by(host, memoria, direcao) |> slice_min(AIC, n = 1) |> ungroup() |> count(modelo, name = "vence_aic")
banda_aic <- fis_conf |> filter(grepl("6 classes", modelo)) |> select(host, memoria, direcao, modelo, AIC) |>
  pivot_wider(names_from = modelo, values_from = AIC) |> with(sum(.data[["físico, pedaço em 6 classes e 2 regimes de banda"]] < .data[["físico, pedaço em 6 classes"]]))''')
a = '  "nMFConf", as.character(nrow(por_conf)),'
assert s.count(a) == 1
s = s.replace(a, a + '\n  "nMFBandaAIC", as.character(banda_aic),')
open(p, "w", encoding="utf8").write(s)
p = "report/sections/05-resultados.tex"; s = open(p, encoding="utf8").read()
a = "As seis classes têm o menor AIC em \\nMFVenceAIC{} das \\nMFConf{} configurações, e o teste F contra três classes rejeita a simplificação em \\nMFFseis{} delas. Um segundo regime de banda para cópias de 64~MiB ou mais, testado pelo mesmo critério, leva o erro só a \\nMFErroSeisBanda\\% e não entra (parcimônia)."
assert s.count(a) == 1
s = s.replace(a, "Entre esses modelos, as seis classes têm o menor AIC em \\nMFVenceAIC{} das \\nMFConf{} configurações, e o teste F contra três classes rejeita a simplificação em \\nMFFseis{} delas. Um segundo regime de banda para cópias de 64~MiB ou mais tem AIC ainda menor em \\nMFBandaAIC{} configurações, mas leva o erro de previsão só de \\nMFErroSeis\\% a \\nMFErroSeisBanda\\%: com tantas réplicas, o AIC aceita qualquer termo a mais, e o critério de parcimônia foi o ganho na previsão, que aqui é desprezível; o termo não entra.")
open(p, "w", encoding="utf8").write(s)
print("CORRECAO_AIC_OK")
