# Escolha do modelo do experimento pelo protocolo v5 (docs/revisao/PROTOCOLO-V5-20261207.md, registrado no commit
# 0b3a215 antes de qualquer conta; achados R-035 e R-037 da revisão).
#
# - Estimador único: mínimos quadrados ponderados por configuração, peso 1/variância da célula estimada no treino, com
#   as restrições físicas impostas no ajuste (custos por chamada ≥ 0, banda de cada trecho ≤ enlace, λ ≥ 0).
# - Conjunto único de candidatos: família do v4 (1.152), família do P3 (48: primeira chamada e seguintes por classe,
#   com 6, 7 ou 8 classes e qualquer conjunto de nós da banda) e 11 protótipos de especificação fixa.
# - Critério: (erro mediano NVIDIA + erro mediano AMD)/2 em 5 dobras de jobs inteiros dentro do host (semente
#   20261205), nos ímpares da campanha final e, do zero, em todos os aprovados da campanha de 28/10.
# - Regra de 1 EP pareada: em cada campanha, m é equivalente ao melhor b se crit_m − crit_b ≤ EP pareado de (m − b)
#   (400 reamostragens de jobs dentro do host, semente 20261206, a mesma para todos); escolhe-se o de menos parâmetros
#   entre os equivalentes nas duas campanhas (empate: menor critério na final); se nenhum for equivalente nas duas, o
#   de menor max(Δ/EP pareado). Ao lado, sem decidir, a regra do v4 (1 EP do critério do melhor).
# Uso: Rscript entrega-e3/R/modelo_v5.R <tabelas> <hardware-ordem.csv> <dados-campanha-28-10> <figuras>

aqui <- dirname(sub("--file=", "", grep("--file=", commandArgs(FALSE), value = TRUE)))
source(file.path(aqui, "modelo_comum.R"))

# ---------------------------------------------------------------------------------------------------------------
# Candidatos
nos_sub <- unlist(lapply(0:4, function(m) combn(names(NOS), m, simplify = FALSE)), recursive = FALSE)
mib <- function(n) paste(NOS[n] / 2^20, collapse = "+")
tam <- function(b) ifelse(b >= 2^20, paste(b / 2^20, "MiB"), paste(b / 1024, "KiB"))
famA <- expand_grid(lp = c(0, LP), lg = c(0, LG), ncl = 6:8, nos = nos_sub)
candA <- lapply(seq_len(nrow(famA)), function(i) { r <- famA[i, ]; nos <- unname(NOS[r$nos[[1]]])
  list(familia = "v4", nome = paste0("v4: ", paste(c(if (r$lp > 0) paste("cópia pequena até", tam(r$lp)), if (r$lg > 0) paste("caminho grande desde", tam(r$lg)),
         paste("α em", r$ncl, "classes"), if (length(nos)) paste("nós em", mib(r$nos[[1]]), "MiB") else "banda única"), collapse = ", ")),
       par = 8 + (r$lp > 0) + (r$lg > 0) + (r$ncl - 6) + length(nos), lp = r$lp, lg = r$lg, ncl = r$ncl, nos = nos,
       md = list(X = function(g) X_v4(g, r$ncl, nos, r$lp, r$lg))) })
famB <- expand_grid(ncl = 6:8, nos = nos_sub)
candB <- lapply(seq_len(nrow(famB)), function(i) { r <- famB[i, ]; nos <- unname(NOS[r$nos[[1]]])
  list(familia = "P3", nome = paste0("P3: primeira chamada e seguintes em ", r$ncl, " classes, ", if (length(nos)) paste("nós em", mib(r$nos[[1]]), "MiB") else "banda única"),
       par = 2 * r$ncl + length(nos) + 1, lp = 0, lg = 0, ncl = r$ncl, nos = nos, md = list(X = function(g) X_p3(g, r$ncl, nos))) })
protos <- setdiff(names(modelos), c("v4", "P3", "P6"))
candC <- lapply(protos, function(p) list(familia = "protótipo", nome = modelos[[p]]$nome, par = n_par(modelos[[p]], fin), lp = NA, lg = NA,
                                         ncl = NA, nos = numeric(0), md = modelos[[p]]))
cand <- c(candA, candB, candC)
cat("V5_CANDIDATOS", length(candA), "+", length(candB), "+", length(candC), "=", length(cand), "\n")
stopifnot(length(cand) == 1211)
id_v4 <- which(map_lgl(candA, ~ .x$lp == LPE && .x$lg == LGE && .x$ncl == 7 && identical(.x$nos, c(K1, K2))))
id_p3 <- length(candA) + which(map_lgl(candB, ~ .x$ncl == 7 && identical(.x$nos, c(K1, K2))))
stopifnot(length(id_v4) == 1, length(id_p3) == 1)

# ---------------------------------------------------------------------------------------------------------------
# Avaliação com as restrições físicas, nas duas campanhas, e a regra
avalia_tudo <- function(dd, nd = 5) pmap_l(cand, function(c) avalia(c$md, dd, TRUE, nd))
regra <- function(por, resumo = "mediana") {
  # por: lista por campanha com err (lista de erros por candidato), W (pesos bootstrap), nv
  tab <- lapply(por, function(p) {
    cr <- map_dbl(p$R, ~ if (resumo == "mediana") crit(.x$err, p$nv) else (mean(.x$err[p$nv]) + mean(.x$err[!p$nv])) / 2)
    cbm <- do.call(rbind, pmap_l(p$R, function(r) if (resumo == "mediana") crit_boot(r$err, p$W, p$nv) else
      apply(p$W, 2, function(wj) (sum(wj[p$nv] * r$err[p$nv]) / sum(wj[p$nv]) + sum(wj[!p$nv] * r$err[!p$nv]) / sum(wj[!p$nv])) / 2)))
    b <- which.min(cr); epp <- apply(cbm, 1, function(x) sd(x - cbm[b, ]))
    list(cr = cr, b = b, dif = cr - cr[b], epp = epp, ep = apply(cbm, 1, sd), cbm = cbm) })
  eq <- tab[[1]]$dif <= tab[[1]]$epp & tab[[2]]$dif <= tab[[2]]$epp
  par <- map_dbl(cand, "par")
  esc <- if (any(eq)) which(eq)[order(par[eq], tab[[1]]$cr[eq])][1] else
    which.min(pmax(tab[[1]]$dif / pmax(tab[[1]]$epp, 1e-12), tab[[2]]$dif / pmax(tab[[2]]$epp, 1e-12)))
  # regra do v4 (1 EP do critério do melhor), só para comparação
  eq4 <- tab[[1]]$cr <= tab[[1]]$cr[tab[[1]]$b] + tab[[1]]$ep[tab[[1]]$b] & tab[[2]]$cr <= tab[[2]]$cr[tab[[2]]$b] + tab[[2]]$ep[tab[[2]]$b]
  esc4 <- which(eq4)[order(par[eq4], tab[[1]]$cr[eq4])][1]
  list(tab = tab, eq = eq, esc = esc, eq4 = eq4, esc4 = esc4) }
por_campanha <- function(semente = 20261205, nd = 5) lapply(c(final = "final", `28/10` = "28/10"), function(cp) {
  base <- if (cp == "final") fin else ant
  dd <- dobras(base, semente, nd) |> arrange(host, memoria, direcao, indice, bytes, k) |> mutate(id = row_number())
  list(R = avalia_tudo(dd, nd), W = pesos_boot(dd, BSEL), nv = nv_de(dd), dd = dd) })

t0 <- Sys.time()
P0 <- por_campanha()
cat("V5_AVALIADOS", length(cand), "candidatos nas duas campanhas em", format(round(Sys.time() - t0)), "\n")

# ---------------------------------------------------------------------------------------------------------------
# R-041: registro e conferência do NNLS. Cada ajuste restrito já é verificado em ajusta() (convergência sem atingir
# maxit, coeficientes finitos, KKT do problema completo abaixo de TOL_KKT); qualquer falha para o build. Aqui: o resumo
# de todos os ajustes da seleção e uma conferência por outra implementação (L-BFGS-B de optim(), com limites) em
# 20 pares candidato × configuração sorteados, ajustados com todos os jobs aprovados.
nn <- do.call(rbind, lapply(P0, function(p) do.call(rbind, lapply(p$R, `[[`, "nnls"))))
nnls_res <- tibble(ajustes = sum(nn[, "ajustes"]), iteracoes_max = max(nn[, "iteracoes_max"]), kkt_max = max(nn[, "kkt_max"]),
                   tolerancia_kkt = TOL_KKT, atingiram_maxit = 0L, coeficientes_indefinidos = 0L)
set.seed(20261210)
cfg_l <- unidades(fin_todos, "config"); ids_c <- which(map_lgl(cand, function(c) is.null(c$md$nivel) && !isTRUE(c$md$sat) && is.null(c$md$perda)))
amostra <- tibble(i = sample(ids_c, 20, replace = TRUE), u = sample(names(cfg_l), 20, replace = TRUE))
indep <- bind_rows(pmap_l(seq_len(nrow(amostra)), function(r) {
  c <- cand[[amostra$i[r]]]; g <- cfg_l[[amostra$u[r]]]; X <- c$md$X(g); L0 <- L0_de(g); nm <- colnames(X)
  w <- 1 / ave(g$us, paste(g$bytes, g$k), FUN = sd)^2; b1 <- ajusta(X, g$us, w, TRUE, L0)
  yy <- g$us - L0 * rowSums(X[, e_s(nm), drop = FALSE]); sw <- sqrt(w); Xw <- X * sw; yw <- yy * sw
  sc <- sqrt(colSums(Xw^2)); sc[sc == 0] <- 1; Xs <- sweep(Xw, 2, sc, "/"); lb <- limitada(nm, TRUE)
  f <- function(t) sum((yw - Xs %*% t)^2); gr <- function(t) -2 * drop(crossprod(Xs, yw - Xs %*% t))
  o <- optim(rep(0, ncol(Xs)), f, gr,   # parte do zero, não da solução do NNLS
              method = "L-BFGS-B", lower = ifelse(lb, 0, -Inf),
             control = list(maxit = 20000, factr = 1, pgtol = 0))
  b2 <- o$par / sc; p1 <- prediz(X, b1, TRUE, L0); p2 <- prediz(X, b2, TRUE, L0)
  tibble(candidato = c$nome, configuracao = amostra$u[r], colunas = ncol(X), sq_nnls = sum((yw - Xw %*% b1)^2), sq_lbfgsb = o$value,
         dif_relativa_sq = (o$value - sum((yw - Xw %*% b1)^2)) / sum((yw - Xw %*% b1)^2), dif_max_previsao = max(abs(p2 / p1 - 1)),
         convergiu_lbfgsb = o$convergence == 0) }))
write_csv(bind_cols(nnls_res, tibble(conferencia_pares = nrow(indep), conferencia_dif_sq_min = min(indep$dif_relativa_sq),
                    conferencia_dif_previsao_max = max(indep$dif_max_previsao))), file.path(tab, "modelo-v5-nnls.csv"))
write_csv(indep, file.path(tab, "modelo-v5-nnls-conferencia.csv"))
# o NNLS nunca fica acima do L-BFGS-B (que parte de outro ponto e para pela própria tolerância) além do arredondamento
stopifnot(all(indep$dif_relativa_sq > -1e-8))
cat("V5_NNLS", nnls_res$ajustes, "ajustes restritos na seleção; todos convergiram (0 em maxit, 0 coeficientes indefinidos);",
    "iterações máx.", nnls_res$iteracoes_max, "; resíduo KKT máx.", signif(nnls_res$kkt_max, 3), "(tolerância", TOL_KKT, ")\n")
cat("V5_NNLS_INDEPENDENTE", nrow(indep), "pares candidato × configuração contra L-BFGS-B: diferença relativa da soma de quadrados de",
    signif(min(indep$dif_relativa_sq), 3), "a", signif(max(indep$dif_relativa_sq), 3), "; previsão difere no máximo",
    signif(max(indep$dif_max_previsao), 3), "\n")
# conferência: as mesmas dobras do v4 (o v4 com restrições é admissível e dá o mesmo critério da seleção v4)
sel4 <- read_csv(file.path(tab, "modelo-final-selecao.csv"), show_col_types = FALSE) |> filter(escolhido)
stopifnot(abs(crit(P0$final$R[[id_v4]]$err, P0$final$nv) - sel4$criterio[startsWith(sel4$campanha, "final")]) < 1e-9,
          abs(crit(P0$`28/10`$R[[id_v4]]$err, P0$`28/10`$nv) - sel4$criterio[startsWith(sel4$campanha, "28/10")]) < 1e-9)
cat("V5_CONFERE o v4 com restrições reproduz o critério da seleção v4 nas duas campanhas\n")
G0 <- regra(P0)
ESC <- G0$esc; cE <- cand[[ESC]]
cat("V5_ESCOLHIDO", cE$nome, "| parâmetros", cE$par, "| melhor final:", cand[[G0$tab$final$b]]$nome, "| melhor 28/10:", cand[[G0$tab$`28/10`$b]]$nome,
    "| pela regra do v4:", cand[[G0$esc4]]$nome, "\n")
tab_sel <- bind_rows(lapply(names(G0$tab), function(cp) { t <- G0$tab[[cp]]
  tibble(campanha = cp, familia = map_chr(cand, "familia"), modelo = map_chr(cand, "nome"), parametros = map_dbl(cand, "par"),
         criterio = t$cr, ep = t$ep, dif_melhor = t$dif, ep_pareado_melhor = t$epp, melhor = seq_along(cand) == t$b,
         dif_v4 = t$cr - t$cr[id_v4], ep_pareado_v4 = apply(t$cbm, 1, function(x) sd(x - t$cbm[id_v4, ])),
         erro_nvidia = map_dbl(P0[[cp]]$R, ~ median(.x$err[P0[[cp]]$nv])), erro_amd = map_dbl(P0[[cp]]$R, ~ median(.x$err[!P0[[cp]]$nv])),
         p90 = map_dbl(P0[[cp]]$R, ~ p90(.x$err))) })) |>
  mutate(equivalente_nas_duas = rep(G0$eq, 2), escolhido = rep(seq_along(cand) == ESC, 2),
         escolhido_regra_v4 = rep(seq_along(cand) == G0$esc4, 2), equivalente_regra_v4 = rep(G0$eq4, 2))
write_csv(tab_sel, file.path(tab, "modelo-v5-selecao.csv"))
saveRDS(list(ESC = ESC, cE = cE[c("familia", "nome", "par", "lp", "lg", "ncl", "nos")], id_v4 = id_v4, id_p3 = id_p3, esc4 = G0$esc4),
        file.path(tab, "modelo-v5-escolhido.rds"))
print(tab_sel |> filter(campanha == "final") |> arrange(criterio) |> head(15) |>
  transmute(modelo = substr(modelo, 1, 80), parametros, crit = round(100 * criterio, 3), dif = round(100 * dif_melhor, 3), epp = round(100 * ep_pareado_melhor, 3),
            eq2 = equivalente_nas_duas), width = 200)
print(tab_sel |> filter(campanha == "28/10") |> arrange(criterio) |> head(15) |>
  transmute(modelo = substr(modelo, 1, 80), parametros, crit = round(100 * criterio, 3), dif = round(100 * dif_melhor, 3), epp = round(100 * ep_pareado_melhor, 3),
            eq2 = equivalente_nas_duas), width = 200)
cat("V5_EQUIVALENTES_NAS_DUAS", sum(G0$eq), ":", paste(map_chr(cand[G0$eq], "nome"), collapse = " | "), "\n")
cat("SELECAO_V5_OK\n")
# O texto descreve este resultado (pela regra registrada): P3 com 8 classes e banda em 5 trechos (nós em 1, 4, 16 e
# 64 MiB); pela regra do v4, no mesmo conjunto, o P3 com 7 classes e a mesma banda. Se mudar, o build para aqui.
stopifnot(cE$familia == "P3", cE$ncl == 8, identical(cE$nos, unname(NOS)), sum(G0$eq) == 1, G0$eq[ESC],   # "só o escolhido passou nas duas"
          G0$tab$final$b == ESC, G0$tab$`28/10`$b == ESC,                                                   # "e é o melhor nas duas"
          !G0$eq[id_v4], !G0$eq4[id_v4], G0$tab$final$cr[id_v4] > G0$tab$final$cr[ESC], G0$tab$`28/10`$cr[id_v4] > G0$tab$`28/10`$cr[ESC],
          cand[[G0$esc4]]$familia == "P3", cand[[G0$esc4]]$ncl == 7, identical(cand[[G0$esc4]]$nos, unname(NOS)))

library(ggplot2); source(file.path(aqui, "tema.R"))
NBOOT <- as.integer(Sys.getenv("CMP223_NBOOT", "4000"))
fig <- a[4]
hw <- read_csv(a[2], show_col_types = FALSE); ordem <- hw$host
virg <- function(x, d = 1) formatC(x, format = "f", digits = d, decimal.mark = ",", big.mark = ".")
fmtn <- function(x) formatC(x, format = "d", big.mark = ".", decimal.mark = ",")
nome_h <- function(h) paste0(toupper(substr(h, 1, 1)), substring(h, 2))
seta <- c(H2D = "CPU$\\rightarrow$GPU", D2H = "GPU$\\rightarrow$CPU")
mdE <- cE$md; cP7 <- cand[[G0$esc4]]

# ---------------------------------------------------------------------------------------------------------------
# Robustez (relatada): a regra com outras sementes de dobra, com 10 dobras e com o critério pela média; e a fronteira
# da família (o escolhido tem o máximo de classes e de nós): dois candidatos além dela, só como leitura
rob_lin <- function(G, rot) tibble(variante = rot, escolhido = cand[[G$esc]]$nome, parametros = cand[[G$esc]]$par, igual_ao_registrado = G$esc == ESC,
  melhor_final = cand[[G$tab[[1]]$b]]$nome, melhor_28_10 = cand[[G$tab[[2]]$b]]$nome, equivalentes_nas_duas = sum(G$eq),
  regra_v4 = cand[[G$esc4]]$nome)
rob <- bind_rows(rob_lin(G0, "registrada: dobras com semente 20261205, 5 dobras, mediana"), rob_lin(regra(P0, "média"), "critério pela média do erro"))
for (v in list(list(1, 5), list(2, 5), list(3, 5), list(20261205, 10))) {
  Pv <- por_campanha(v[[1]], v[[2]]); rob <- bind_rows(rob, rob_lin(regra(Pv), sprintf("dobras com semente %s, %d dobras", v[[1]], v[[2]]))); rm(Pv); invisible(gc()) }
write_csv(rob, file.path(tab, "modelo-v5-robustez.csv"))
cat("V5_ROBUSTEZ", sum(rob$igual_ao_registrado[-1]), "de", nrow(rob) - 1, "variantes (além da regra registrada, 1ª linha de modelo-v5-robustez.csv) escolhem o mesmo modelo\n")
ext_c <- list(list(nome = "P3 com 9 classes (16 MiB separado de 64 MiB ou mais), banda em 5 trechos", par = 2 * 9 + 5, md = list(X = function(g) X_p3(g, 9, unname(NOS)))),
              list(nome = "P3 com 8 classes, banda em 6 trechos (mais um nó em 256 KiB)", par = 2 * 8 + 6, md = list(X = function(g) X_p3(g, 8, c(2^18, unname(NOS))))))
fronteira <- bind_rows(lapply(names(P0), function(cp) { p <- P0[[cp]]; cbE <- G0$tab[[cp]]$cbm[ESC, ]
  bind_rows(lapply(ext_c, function(e) { r <- avalia(e$md, p$dd, TRUE); cb <- crit_boot(r$err, p$W, p$nv)
    tibble(campanha = cp, modelo = e$nome, parametros = e$par, criterio = crit(r$err, p$nv), dif_escolhido = crit(r$err, p$nv) - G0$tab[[cp]]$cr[ESC],
           ep_pareado = sd(cb - cbE)) })) }))
write_csv(fronteira, file.path(tab, "modelo-v5-fronteira.csv"))
# o texto diz: os dois vizinhos além da borda erram menos que o escolhido nas duas campanhas, por mais de 1 EP pareado,
# mas por menos de 0,1 ponto percentual (a grade registrada não é estendida depois de ver o resultado)
stopifnot(all(fronteira$dif_escolhido < 0), all(-fronteira$dif_escolhido > fronteira$ep_pareado), all(abs(fronteira$dif_escolhido) < 0.001))
print(fronteira)

# ---------------------------------------------------------------------------------------------------------------
# Só agora os jobs pares. Teste (ímpares → pares), divisão inversa, 5 dobras de todos os aprovados e a campanha de 28/10
# para o escolhido; para comparação, o v4 (sem restrições, como foi publicado) e o P3 de 7 classes (a regra do v4)
mdV4 <- list(X = function(g) X_v4(g))
e_te <- preve(mdE, TRUE, fin, pares); e_rev <- preve(mdE, TRUE, pares, fin)
d5 <- dobras(fin_todos, 20261205, 5); e_cinco <- bind_rows(lapply(1:5, function(f) preve(mdE, TRUE, filter(d5, dobra != f), filter(d5, dobra == f))))
e_ext <- preve(mdE, TRUE, fin_todos, ant)
e_v4 <- preve(mdV4, FALSE, fin, pares); e_v4ext <- preve(mdV4, FALSE, fin_todos, ant); e_p7 <- preve(cP7$md, TRUE, fin, pares)
stopifnot(nrow(e_te) == nrow(pares), nrow(e_v4) == nrow(pares), all(is.finite(e_te$err)), all(is.finite(e_ext$err)), all(!is.na(e_te$dentro)))
# conferência: o v4 sem restrições, previsto por preve(), reproduz o erro do v4 publicado (lm em modelo_final.R)
v4_pub <- read_csv(file.path(tab, "modelo-final-comparacao.csv"), show_col_types = FALSE) |> filter(grepl("^escolhido", modelo))
stopifnot(nrow(v4_pub) == 1, abs(median(e_v4$err) - v4_pub$erro_mediano) < 1e-9)
cat("V5_CONFERE_TESTE o v4 por preve() reproduz o erro nos pares de modelo_final.R:", round(100 * median(e_v4$err), 3), "%\n")
ic_te <- ic_mediana(e_te, NBOOT)
resumo <- function(e, rot) tibble(validacao = rot, linhas = nrow(e), erro_mediano = median(e$err), erro_p90 = p90(e$err),
  erro_mediano_nvidia = median(e$err[!e$host %in% amd]), erro_mediano_amd = median(e$err[e$host %in% amd]),
  cobertura_ip95 = if ("dentro" %in% names(e)) mean(e$dentro, na.rm = TRUE) else NA_real_)
val <- bind_rows(resumo(e_te, "escolhido: ímpares → pares (teste)"), resumo(e_rev, "escolhido: pares → ímpares"),
  resumo(e_cinco, "escolhido: 5 dobras de todos os jobs aprovados"), resumo(e_ext, "escolhido: campanha final → 28/10"),
  resumo(e_v4, "v4: ímpares → pares (teste)"), resumo(e_v4ext, "v4: campanha final → 28/10"), resumo(e_p7, "P3 de 7 classes: ímpares → pares (teste)")) |>
  mutate(ic95_inf = c(ic_te[1], rep(NA, 6)), ic95_sup = c(ic_te[2], rep(NA, 6)))
write_csv(val, file.path(tab, "modelo-v5-validacao.csv"))
por_grupo <- bind_rows(e_te |> mutate(campanha = "teste (pares)"), e_ext |> mutate(campanha = "28/10")) |>
  group_by(campanha, host, memoria, direcao) |> summarise(erro_mediano = median(err), p90 = p90(err), cobertura_ip95 = mean(dentro), linhas = n(), .groups = "drop")
write_csv(por_grupo, file.path(tab, "modelo-v5-por-configuracao.csv"))
print(val, width = 200)

# ---------------------------------------------------------------------------------------------------------------
# Inferência do escolhido, com todos os jobs aprovados da campanha final, por configuração:
#  - IC95% de cada coeficiente por bootstrap de jobs inteiros (NBOOT reamostragens, refeito com as restrições; pesos do
#    ajuste completo, para que uma célula com um só job sorteado não tenha variância zero);
#  - CR1 por job nos coeficientes que não estão no limite e Wald com G − 1 graus de liberdade: H1, primeira chamada =
#    chamadas seguintes em todas as classes (f_s = n_s); H2, banda sem mudança (as inclinações dos trechos iguais).
cfgs <- split(fin_todos, paste(fin_todos$host, fin_todos$memoria, fin_todos$direcao))
infer <- pmap_l(cfgs, function(g) {
  g <- arrange(g, indice, bytes, k); L0 <- L0_de(g); cel <- paste(g$bytes, g$k); w <- 1 / ave(g$us, cel, FUN = sd)^2
  X <- mdE$X(g); b <- ajusta(X, g$us, w, TRUE, L0); nm <- colnames(X)
  e <- g$us - prediz(X, b, TRUE, L0); job <- paste(g$host, g$indice)
  livre <- !(limitada(nm, TRUE) & abs(b) < 1e-12) & colSums(X^2) > 0
  Xl <- X[, livre, drop = FALSE]; pao <- chol2inv(qr.R(qr(Xl * sqrt(w)))); U <- rowsum(Xl * (w * e), job, reorder = FALSE)
  G <- nrow(U); n <- nrow(Xl); np <- ncol(Xl); V <- (G / (G - 1)) * ((n - 1) / (n - np)) * pao %*% crossprod(U) %*% pao
  dimnames(V) <- list(nm[livre], nm[livre])
  wald <- function(R) { R <- R[, nm[livre], drop = FALSE]; R <- R[rowSums(abs(R)) > 0, , drop = FALSE]; if (!nrow(R)) return(c(F = NA, q = 0, p = NA))
    r <- R %*% b[nm[livre]]; M <- R %*% V %*% t(R); W <- tryCatch(drop(t(r) %*% solve(M, r)), error = function(e) NA_real_)
    c(F = W / nrow(R), q = nrow(R), p = pf(W / nrow(R), nrow(R), G - 1, lower.tail = FALSE)) }
  fs <- grep("^f[0-9]+$", nm, value = TRUE); ns <- sub("^f", "n", fs); ok <- fs %in% nm[livre] & ns %in% nm[livre]
  R1 <- matrix(0, sum(ok), length(nm), dimnames = list(NULL, nm)); for (i in seq_len(sum(ok))) { R1[i, fs[ok][i]] <- 1; R1[i, ns[ok][i]] <- -1 }
  ss <- grep("^s[0-9]+$", nm, value = TRUE); ss <- ss[ss %in% nm[livre]]
  R2 <- matrix(0, max(length(ss) - 1, 0), length(nm), dimnames = list(NULL, nm)); for (i in seq_len(nrow(R2))) { R2[i, ss[i]] <- 1; R2[i, ss[i + 1]] <- -1 }
  h1 <- wald(R1); h2 <- wald(R2)
  # bootstrap de jobs, com as restrições em cada reajuste
  jobs <- unique(g$indice); linhas <- split(seq_len(nrow(g)), g$indice)
  set.seed(20261209)
  bb <- t(replicate(NBOOT, { s <- sample(jobs, length(jobs), TRUE); ii <- unlist(linhas[as.character(s)], use.names = FALSE)
    ajusta(X[ii, , drop = FALSE], g$us[ii], w[ii], TRUE, L0) }))
  # leituras físicas: custo de primeira chamada e de chamada seguinte (µs), banda de cada trecho (GB/s)
  est <- function(v) { out <- v; sidx <- grepl("^s[0-9]+$", names(v)); out[sidx] <- 1e-3 / (L0 + v[sidx]); out }
  E <- est(b); BB <- t(apply(bb, 1, est)); ci <- apply(BB, 2, quantile, c(.025, .975))
  list(coef = tibble(host = g$host[1], memoria = g$memoria[1], direcao = g$direcao[1], termo = nm,
                     tipo = case_when(grepl("^f", nm) ~ "primeira chamada (µs)", grepl("^n", nm) ~ "cada chamada seguinte (µs)", TRUE ~ "banda do trecho (GB/s)"),
                     classe = as.integer(sub("^[fns]", "", nm)), est = unname(E), inf = ci[1, ], sup = ci[2, ], no_limite = !livre,
                     enlace = 1e-3 / L0),
       teste = tibble(host = g$host[1], memoria = g$memoria[1], direcao = g$direcao[1], jobs = G,
                      F_primeira_igual_seguintes = h1[["F"]], q_h1 = h1[["q"]], p_primeira_igual_seguintes = h1[["p"]],
                      F_banda_constante = h2[["F"]], q_h2 = h2[["q"]], p_banda_constante = h2[["p"]], no_limite = sum(!livre))) })
coefs <- bind_rows(map(infer, "coef")); testes <- bind_rows(map(infer, "teste"))
write_csv(coefs, file.path(tab, "modelo-v5-coeficientes.csv")); write_csv(testes, file.path(tab, "modelo-v5-testes-wald.csv"))
cat(sprintf("V5_INFERENCIA %d configurações, %d reamostragens de jobs; H1 rejeitada (p < 0,001) em %d, H2 em %d; %d coeficientes no limite\n",
            nrow(testes), NBOOT, sum(testes$p_primeira_igual_seguintes < .001, na.rm = TRUE), sum(testes$p_banda_constante < .001, na.rm = TRUE), sum(testes$no_limite)))

# ---------------------------------------------------------------------------------------------------------------
# Diagnóstico do escolhido (Aula 24), todos os jobs aprovados, nas 44 configurações: resíduo padronizado
# e·√w/(σ√(1 − h)) com as colunas livres, Q-Q, escala-locação, ordem do job e distância de Cook (leituras descritivas:
# as condições de um job são dependentes)
dg <- bind_rows(pmap_l(cfgs, function(g) { g <- arrange(g, indice, bytes, k); L0 <- L0_de(g); cel <- paste(g$bytes, g$k); w <- 1 / ave(g$us, cel, FUN = sd)^2
  X <- mdE$X(g); b <- ajusta(X, g$us, w, TRUE, L0); aj <- prediz(X, b, TRUE, L0); e <- g$us - aj
  livre <- !(limitada(colnames(X), TRUE) & abs(b) < 1e-12) & colSums(X^2) > 0; Xw <- X[, livre, drop = FALSE] * sqrt(w)
  qx <- qr(Xw); Q <- qr.Q(qx)[, seq_len(qx$rank), drop = FALSE]; h <- rowSums(Q^2); np <- qx$rank; s2 <- sum(w * e^2) / (nrow(g) - np)
  r <- e * sqrt(w) / sqrt(s2 * (1 - h))
  tibble(host = g$host, memoria = g$memoria, direcao = g$direcao, indice = g$indice, bytes = g$bytes, k = g$k, ajustado = aj, res = r,
         cook = r^2 * h / (np * (1 - h)), n = nrow(g)) }))
diag_tab <- dg |> group_by(host, memoria, direcao) |>
  summarise(n = first(n), jobs = n_distinct(indice), frac_res_acima_2 = mean(abs(res) > 2), frac_res_acima_3 = mean(abs(res) > 3),
            cor_qq = cor(sort(res), qnorm(ppoints(n()))), cor_absres_ajustado = cor(abs(res), ajustado, method = "spearman"),
            cor_res_ordem_job = cor(res, indice, method = "spearman"), cook_max = max(cook), frac_cook_acima_4n = mean(cook > 4 / n), .groups = "drop")
write_csv(diag_tab, file.path(tab, "modelo-v5-diagnostico.csv"))
tamanhos <- c("1 KiB", "4 KiB", "16 KiB", "64 KiB", "256 KiB", "1 MiB", "4 MiB", "16 MiB", "64 MiB", "256 MiB")
legd <- function(...) legenda(..., "Modelo escolhido (primeira chamada e chamadas seguintes por classe de pedaço, banda em 5 trechos; com as restrições físicas), ajuste ponderado (peso 1/variância da célula) com todos os jobs aprovados.")
pdat <- dg |> filter(memoria == "pinned", direcao == "H2D") |> mutate(host = factor(host, ordem), tam = factor(tamanhos[log(bytes / 1024, 4) + 1], tamanhos))
pd <- ggplot(pdat, aes(tam, res)) + geom_hline(yintercept = c(-2, 2), colour = "grey60", linetype = 2) + geom_hline(yintercept = 0, colour = COR_AZUL) +
  geom_jitter(width = .2, height = 0, size = .4, alpha = .3) + facet_todos_x(~host, ncol = 4, labeller = ROTULO_HOST) +
  labs(x = "tamanho da cópia B (categoria)", y = "resíduo padronizado",
       caption = legd("Pinned, da CPU para a GPU; os 4 valores de K juntos; tracejado em ±2. Linearidade: sem tendência com o tamanho.")) +
  tema_cmp223() + theme(axis.text.x = element_text(angle = 90, vjust = .5, hjust = 1))
pq <- ggplot(pdat, aes(sample = res)) + stat_qq(size = .4, alpha = .4) + stat_qq_line(colour = COR_AZUL) + facet_wrap(~host, ncol = 4) +
  labs(x = "quantil teórico da normal", y = "quantil do resíduo padronizado",
       caption = legd("Pinned, da CPU para a GPU. Normalidade: pontos sobre a reta; curva nas pontas = caudas pesadas.")) + tema_cmp223()
ps <- ggplot(pdat, aes(ajustado / 1000, sqrt(abs(res)))) + geom_point(size = .4, alpha = .3) + facet_wrap(~host, ncol = 4, scales = "free_x") +
  scale_x_continuous(limits = c(0, NA)) + scale_y_continuous(limits = c(0, NA)) +
  labs(x = "tempo ajustado (ms)", y = "√|resíduo padronizado|",
       caption = legd("Pinned, da CPU para a GPU. Escala-locação: faixa de altura constante = o peso acertou a variância de cada célula.")) + tema_cmp223()
rs <- diag_tab |> mutate(host = factor(host, rev(ordem)), conf = paste(memoria, ifelse(direcao == "H2D", "CPU→GPU", "GPU→CPU"))) |>
  select(host, conf, `resíduos com |r| > 2 (%)` = frac_res_acima_2, `pontos com Cook > 4/n (%)` = frac_cook_acima_4n) |>
  pivot_longer(-c(host, conf), names_to = "medida", values_to = "v")
pr <- ggplot(rs, aes(100 * v, host, shape = conf, colour = conf)) + geom_vline(xintercept = 5, colour = "grey60", linetype = 2) +
  geom_point(size = 2) + facet_wrap(~medida, ncol = 2) + scale_x_continuous(limits = c(0, NA)) +
  scale_shape_manual(values = c(16, 17, 15, 4)) + scale_colour_manual(values = c(COR_AZUL, COR_LARANJA, COR_AZUL_CLARO, COR_VERMELHAO)) +
  labs(x = "% das médias de job da configuração", y = NULL, shape = NULL, colour = NULL,
       caption = legd("As 44 configurações host × memória × direção. Tracejado em 5%: a fração de |r| > 2 esperada numa normal.")) +
  tema_cmp223() + theme(legend.position = "bottom")
for (x in list(list(pd, "M8-modelo-final-residuos", 6.5), list(pq, "M10-modelo-final-qq", 6.5), list(ps, "M11-modelo-final-escala-locacao", 6.5),
               list(pr, "M12-modelo-final-diagnostico-44", 6))) {
  ggsave(file.path(fig, paste0(x[[2]], ".pdf")), x[[1]], width = 10, height = x[[3]])
  ggsave(file.path(fig, paste0(x[[2]], ".png")), x[[1]], width = 10, height = x[[3]], dpi = 150) }
# Figura do slide 5: custo da primeira chamada e de cada chamada seguinte por classe de pedaço, Poti2 (NVIDIA) e
# Lunaris (AMD), pinned, CPU→GPU, com IC95% por bootstrap de jobs, no tamanho do slide
rot8 <- c("≤1", "4", "16", "64", "256", "1024", "4096", "≥16384")
ax <- coefs |> filter(host %in% c("poti2", "lunaris"), memoria == "pinned", direcao == "H2D", tipo != "banda do trecho (GB/s)") |>
  mutate(classe = factor(rot8[classe], rot8), host = factor(host, c("poti2", "lunaris"), c("Poti2", "Lunaris")),
         chamada = factor(ifelse(grepl("^primeira", tipo), "1ª chamada", "seguintes"), c("1ª chamada", "seguintes")),
         serie = interaction(host, chamada, sep = ", "))
pa5 <- ggplot(ax, aes(classe, est, group = serie, colour = host, linetype = chamada, shape = host)) + geom_line(linewidth = .8) +
  geom_errorbar(aes(ymin = inf, ymax = sup), width = .25, linetype = 1, colour = "grey30") + geom_point(size = 2.2) +
  scale_colour_manual(values = c("#C60000", "#1E1E1E"), name = NULL) + scale_shape_manual(values = c(16, 17), name = NULL) +
  scale_linetype_manual(values = c(2, 1), name = NULL) + scale_y_continuous(limits = c(0, NA), expand = expansion(mult = c(0, .08))) +
  labs(x = "tamanho do pedaço B/K (KiB)", y = "custo por chamada (µs)", caption = "pinned, CPU→GPU; IC95%") + tema_slide() +
  guides(colour = guide_legend(nrow = 2), shape = guide_legend(nrow = 2), linetype = guide_legend(nrow = 2)) +
  theme(legend.position = "top", legend.margin = margin(0, 0, 0, 0), legend.box.margin = margin(0, 0, -6, 0))
salva_slide(pa5 + theme(axis.text.x = element_text(angle = 45, hjust = 1)), file.path(fig, "M13s-alfa-por-pedaco-slide.png"), 3.75, 3.7)

# ---------------------------------------------------------------------------------------------------------------
# Figura M9 (R-024): os modelos de modelo_final.R mais o escolhido, na mesma população (todas as médias de job pares)
comp <- read_csv(file.path(tab, "modelo-final-comparacao.csv"), show_col_types = FALSE)
stopifnot(all(comp$linhas == nrow(e_te)))
NOME_ESC <- "escolhido: 1ª chamada e seguintes, banda em 5 trechos"
comp <- comp |> mutate(modelo = ifelse(grepl("^escolhido", modelo), "v4: 3 caminhos, banda em 3 trechos", modelo)) |>
  bind_rows(tibble(modelo = NOME_ESC, parametros = cE$par * length(cfgs), erro_mediano = median(e_te$err), erro_p90 = p90(e_te$err), linhas = nrow(e_te),
                   erro_mediano_das_configuracoes = median((e_te |> group_by(host, memoria, direcao) |> summarise(m = median(err), .groups = "drop"))$m),
                   erro_inf = ic_te[1], erro_sup = ic_te[2], familia = "físico (WLS, peso 1/variância da célula)")) |> arrange(parametros)
conf_med <- bind_rows(read_csv(file.path(tab, "modelo-final-comparacao-configuracoes.csv"), show_col_types = FALSE) |>
                        mutate(modelo = ifelse(grepl("^escolhido", modelo), "v4: 3 caminhos, banda em 3 trechos", modelo)),
                      e_te |> group_by(host, memoria, direcao) |> summarise(med = median(err), .groups = "drop") |> mutate(modelo = NOME_ESC))
write_csv(comp, file.path(tab, "modelo-v5-comparacao.csv"))
ord_m <- comp$modelo; pts <- conf_med |> mutate(modelo = factor(modelo, rev(ord_m))); cmp <- comp |> mutate(modelo = factor(modelo, rev(ord_m)))
x_max_m9 <- 1.04 * max(100 * pts$med, 100 * cmp$erro_sup, na.rm = TRUE); x_rot_m9 <- 1.03 * x_max_m9
pe <- ggplot(pts, aes(100 * med, modelo)) + geom_jitter(height = .15, width = 0, size = 1, alpha = .5, colour = "grey40") +
  geom_errorbarh(data = cmp, aes(y = modelo, xmin = 100 * erro_inf, xmax = 100 * erro_sup), height = .3, colour = COR_AZUL, inherit.aes = FALSE) +
  geom_point(data = cmp, aes(100 * erro_mediano), size = 3, colour = COR_AZUL) +
  # Rótulos numa coluna à direita do painel (auditoria 10/12): acima dos pontos eles se sobrepunham e o primeiro era cortado.
  geom_text(data = cmp, aes(x = x_rot_m9, y = modelo, label = paste0(virg(100 * erro_mediano), "% · ", fmtn(parametros), " parâmetros")),
            hjust = 0, size = 2.5, inherit.aes = FALSE) +
  scale_x_continuous(expand = expansion(mult = c(0, 0))) + coord_cartesian(xlim = c(0, x_max_m9), clip = "off") +
  labs(x = "erro de previsão nos jobs fora do ajuste (%)", y = NULL, caption = NULL) +
  tema_cmp223(8.5) + theme(axis.text = element_text(size = 7.5), axis.title = element_text(size = 8), plot.margin = margin(5, 92, 5, 5))
ggsave(file.path(fig, "M9-escolha-do-modelo.pdf"), pe, width = 5.4, height = 2.9)
ggsave(file.path(fig, "M9-escolha-do-modelo.png"), pe, width = 5.4, height = 2.9, dpi = 200)

# ---------------------------------------------------------------------------------------------------------------
# Tabela do material complementar: o escolhido, o da regra do v4, o melhor da família do v4, o v4, o P3 original e os
# protótipos; critério nas duas campanhas, diferença para o escolhido (EP pareado) e, só como avaliação final, o erro
# nos pares (para estes, calculado agora)
linhas_t <- unique(c(ESC, G0$esc4, which(map_chr(cand, "familia") == "v4")[which.min(G0$tab$final$cr[map_chr(cand, "familia") == "v4"])], id_v4, id_p3,
                     which(map_chr(cand, "familia") == "protótipo")))
rot_t <- function(i) { c <- cand[[i]]; base <- if (i == ESC) "escolhido: " else if (i == G0$esc4) "regra do v4: " else if (i == id_v4) "v4 (o anterior): " else if (i == id_p3) "P3 original: " else ""
  txt <- if (nzchar(base)) sub("^(v4|P3): ", "", c$nome) else sub("^v4: ", "família v4: ", c$nome); paste0(base, txt) }
tex_esc <- function(x) { for (p in list(c("α", "$\\alpha$"), c("β∞", "$\\beta_\\infty$"), c("δ", "$\\delta$"), c("λ", "$\\lambda$"),
  c("≤", "$\\le$"), c("c_K", "$c_K$"), c("·", "$\\cdot$"), c(">", "$>$"), c("×", "$\\times$"), c("log2", "$\\log_2$"), c("B0", "$B_0$"))) x <- gsub(p[1], p[2], x, fixed = TRUE); x }
pares_t <- map_dbl(linhas_t, function(i) median(preve(cand[[i]]$md, TRUE, fin, pares)$err))
tt <- tibble(i = linhas_t, modelo = map_chr(linhas_t, rot_t), parametros = map_dbl(cand[linhas_t], "par"),
  fin = G0$tab$final$cr[linhas_t], ant = G0$tab$`28/10`$cr[linhas_t],
  dfin = G0$tab$final$cr[linhas_t] - G0$tab$final$cr[ESC], dant = G0$tab$`28/10`$cr[linhas_t] - G0$tab$`28/10`$cr[ESC],
  efin = apply(G0$tab$final$cbm[linhas_t, , drop = FALSE], 1, function(x) sd(x - G0$tab$final$cbm[ESC, ])),
  eant = apply(G0$tab$`28/10`$cbm[linhas_t, , drop = FALSE], 1, function(x) sd(x - G0$tab$`28/10`$cbm[ESC, ])), pares = pares_t)
write_csv(tt |> select(-i), file.path(tab, "modelo-v5-alternativas.csv"))
num2 <- function(x) ifelse(x %% 1 == 0, virg(x, 0), virg(x, 2))
sinal <- function(x, d = 2) paste0(ifelse(x >= 0, "+", "$-$"), virg(abs(100 * x), d))
lin <- with(tt, sprintf("%s & %s & %s & %s & %s & %s & %s \\\\", tex_esc(modelo), num2(parametros), virg(100 * fin, 2), virg(100 * ant, 2),
  ifelse(i == ESC, "---", paste0(sinal(dfin), " (", virg(100 * efin, 2), ")")), ifelse(i == ESC, "---", paste0(sinal(dant), " (", virg(100 * eant, 2), ")")),
  virg(100 * pares, 2)))
writeLines(c("% Gerado por entrega-e3/R/modelo_v5.R a partir de modelo-v5-selecao.csv. Não editar à mão.",
  "\\begin{tabular}{p{6.6cm}rrrrrr}", "\\toprule",
  "Modelo & Parâm. & \\multicolumn{2}{c}{Validação cruzada (\\%)} & \\multicolumn{2}{c}{Diferença para o escolhido (EP pareado)} & Pares (\\%) \\\\",
  " & & final & 28/10 & final & 28/10 & \\\\", "\\midrule", lin, "\\bottomrule", "\\end{tabular}"), file.path(tab, "modelo-v5-alternativas.tex"))

# ---------------------------------------------------------------------------------------------------------------
# Valores citados no texto (prefixo nVC)
pct <- function(x, d = 1) virg(100 * x, d)
cient <- function(x) { if (x == 0) return("0"); e <- floor(log10(abs(x))); paste0("$", sub("\\.", "{,}", sprintf("%.1f", x / 10^e)), " \\times 10^{", e, "}$") }
v5 <- function(rot) val[val$validacao == rot, ]
co <- coefs; bnd <- co |> filter(tipo == "banda do trecho (GB/s)") |> mutate(frac = est / enlace)
fn <- co |> filter(tipo != "banda do trecho (GB/s)") |> mutate(fab = ifelse(host %in% amd, "amd", "nvidia"))
fnw <- fn |> select(host, memoria, direcao, classe, tipo, est, fab) |> pivot_wider(names_from = tipo, values_from = est) |>
  rename(f = `primeira chamada (µs)`, n = `cada chamada seguinte (µs)`)
po <- co |> filter(host == "poti2", memoria == "pinned", direcao == "H2D")
pg <- function(tp, cl, col = "est") po[[col]][po$tipo == tp & po$classe == cl]
dgt <- diag_tab; fr0 <- fronteira
mac <- tribble(~macro, ~valor,
  "nVCCand", fmtn(length(cand)), "nVCCandVQuatro", fmtn(length(candA)), "nVCCandPTres", fmtn(length(candB)), "nVCCandProt", fmtn(length(candC)),
  "nVCPar", as.character(cE$par), "nVCClasses", as.character(cE$ncl), "nVCClasseUlt", sub(" ", "~", sub(" ou mais", "", tail(classes[[as.character(cE$ncl)]], 1))),
  "nVCNos", paste0(paste(cE$nos[-length(cE$nos)] / 2^20, collapse = ", "), " e ", tail(cE$nos, 1) / 2^20, "~MiB"), "nVCTrechos", as.character(length(cE$nos) + 1),
  "nVCClassesRegraVQuatro", as.character(cP7$ncl), "nVCClassesGrade", paste(paste(head(sort(unique(famB$ncl)), -1), collapse = ", "), "ou", max(famB$ncl)),
  "nVCClassesFronteira", as.character(cE$ncl + 1), "nVCPLim", "0{,}001", "nVCParTotal", fmtn(cE$par * length(cfgs)), "nVCParRegraVQuatro", as.character(cP7$par),
  "nVCCritFin", pct(G0$tab$final$cr[ESC], 2), "nVCCritAnt", pct(G0$tab$`28/10`$cr[ESC], 2),
  "nVCEpFin", pct(G0$tab$final$ep[ESC], 2), "nVCEpAnt", pct(G0$tab$`28/10`$ep[ESC], 2),
  "nVCVQuatroFin", pct(G0$tab$final$cr[id_v4], 2), "nVCVQuatroAnt", pct(G0$tab$`28/10`$cr[id_v4], 2),
  "nVCDifVQuatroFin", pct(G0$tab$final$cr[id_v4] - G0$tab$final$cr[ESC], 2), "nVCDifVQuatroAnt", pct(G0$tab$`28/10`$cr[id_v4] - G0$tab$`28/10`$cr[ESC], 2),
  "nVCEpParVQuatroFin", pct(sd(G0$tab$final$cbm[id_v4, ] - G0$tab$final$cbm[ESC, ]), 2), "nVCEpParVQuatroAnt", pct(sd(G0$tab$`28/10`$cbm[id_v4, ] - G0$tab$`28/10`$cbm[ESC, ]), 2),
  "nVCRegraVQuatroFin", pct(G0$tab$final$cr[G0$esc4], 2), "nVCRegraVQuatroAnt", pct(G0$tab$`28/10`$cr[G0$esc4], 2),
  "nVCPTresFin", pct(G0$tab$final$cr[id_p3], 2), "nVCPTresAnt", pct(G0$tab$`28/10`$cr[id_p3], 2),
  "nVCNnlsAjustes", fmtn(as.integer(nnls_res$ajustes)), "nVCNnlsItMax", as.character(nnls_res$iteracoes_max), "nVCKktMax", cient(nnls_res$kkt_max),
  "nVCKktTol", cient(TOL_KKT), "nVCLbfgsN", as.character(nrow(indep)), "nVCLbfgsDif", cient(max(abs(indep$dif_relativa_sq))),
  "nVCPTresTeste", pct(tt$pares[tt$i == id_p3], 2), "nVCPTresClasses", as.character(cand[[id_p3]]$ncl),
  "nVCEquivalentes", as.character(sum(G0$eq)), "nVCEquivalentesVQuatro", as.character(sum(G0$eq4)),
  "nVCRobIgual", as.character(sum(rob$igual_ao_registrado[-1])), "nVCRobN", as.character(nrow(rob) - 1),   # sem a linha da própria regra registrada
  "nVCRobMedia", if (rob$igual_ao_registrado[rob$variante == "critério pela média do erro"]) "o mesmo" else tex_esc(rob$escolhido[rob$variante == "critério pela média do erro"]),
  "nVCFronteiraNoveFin", sinal(fr0$dif_escolhido[fr0$campanha == "final" & grepl("9 classes", fr0$modelo)], 3),
  "nVCFronteiraNoveAnt", sinal(fr0$dif_escolhido[fr0$campanha == "28/10" & grepl("9 classes", fr0$modelo)], 3),
  "nVCFronteiraNoveEpFin", pct(fr0$ep_pareado[fr0$campanha == "final" & grepl("9 classes", fr0$modelo)], 3),
  "nVCFronteiraNoveEpAnt", pct(fr0$ep_pareado[fr0$campanha == "28/10" & grepl("9 classes", fr0$modelo)], 3),
  "nVCFronteiraNoFin", sinal(fr0$dif_escolhido[fr0$campanha == "final" & grepl("256 KiB", fr0$modelo)], 3),
  "nVCFronteiraNoAnt", sinal(fr0$dif_escolhido[fr0$campanha == "28/10" & grepl("256 KiB", fr0$modelo)], 3),
  "nVCFronteiraNoEpFin", pct(fr0$ep_pareado[fr0$campanha == "final" & grepl("256 KiB", fr0$modelo)], 3),
  "nVCFronteiraNoEpAnt", pct(fr0$ep_pareado[fr0$campanha == "28/10" & grepl("256 KiB", fr0$modelo)], 3),
  "nVCTeste", pct(v5("escolhido: ímpares → pares (teste)")$erro_mediano, 2), "nVCTesteInf", pct(ic_te[1], 2), "nVCTesteSup", pct(ic_te[2], 2),
  "nVCTesteNvidia", pct(v5("escolhido: ímpares → pares (teste)")$erro_mediano_nvidia), "nVCTesteAmd", pct(v5("escolhido: ímpares → pares (teste)")$erro_mediano_amd),
  "nVCTestePNoventa", pct(v5("escolhido: ímpares → pares (teste)")$erro_p90), "nVCCobertura", pct(v5("escolhido: ímpares → pares (teste)")$cobertura_ip95),
  "nVCCoberturaMin", pct(min(por_grupo$cobertura_ip95[por_grupo$campanha == "teste (pares)"])), "nVCCoberturaMax", pct(max(por_grupo$cobertura_ip95[por_grupo$campanha == "teste (pares)"])),
  "nVCReverso", pct(v5("escolhido: pares → ímpares")$erro_mediano), "nVCCinco", pct(v5("escolhido: 5 dobras de todos os jobs aprovados")$erro_mediano),
  "nVCExterno", pct(v5("escolhido: campanha final → 28/10")$erro_mediano), "nVCExternoNvidia", pct(v5("escolhido: campanha final → 28/10")$erro_mediano_nvidia),
  "nVCExternoAmd", pct(v5("escolhido: campanha final → 28/10")$erro_mediano_amd),
  "nVCTesteVQuatro", pct(v5("v4: ímpares → pares (teste)")$erro_mediano, 2), "nVCExternoVQuatro", pct(v5("v4: campanha final → 28/10")$erro_mediano),
  "nVCTesteRegraVQuatro", pct(v5("P3 de 7 classes: ímpares → pares (teste)")$erro_mediano, 2),
  "nVCPiorConf", { w <- por_grupo |> filter(campanha == "teste (pares)") |> slice_max(erro_mediano, n = 1); paste(nome_h(w$host), w$memoria, seta[w$direcao]) },
  "nVCPiorErro", pct(max(por_grupo$erro_mediano[por_grupo$campanha == "teste (pares)"])),
  "nVCHUm", as.character(sum(testes$p_primeira_igual_seguintes < .001, na.rm = TRUE)), "nVCHDois", as.character(sum(testes$p_banda_constante < .001, na.rm = TRUE)),
  "nVCConf", as.character(nrow(testes)), "nVCNoLimite", as.character(sum(testes$no_limite)), "nVCCoefs", fmtn(nrow(co)),
  "nVCBandaMin", pct(min(bnd$frac), 0), "nVCBandaMax", pct(max(bnd$frac), 0), "nVCBandaNoEnlace", as.character(sum(bnd$no_limite)),
  "nVCSegAmdMin", virg(min(fnw$n[fnw$fab == "amd" & fnw$classe == 1])), "nVCSegAmdMax", virg(max(fnw$n[fnw$fab == "amd" & fnw$classe == 1])),
  "nVCSegNvMin", virg(min(fnw$n[fnw$fab == "nvidia" & fnw$classe == 1])), "nVCSegNvMax", virg(max(fnw$n[fnw$fab == "nvidia" & fnw$classe == 1])),
  "nVCPrimMaiorSeg", as.character(sum(fnw$f > fnw$n)), "nVCPrimSegN", as.character(nrow(fnw)),
  "nVCPotiPrimUm", virg(pg("primeira chamada (µs)", 1)), "nVCPotiSegUm", virg(pg("cada chamada seguinte (µs)", 1)),
  "nVCPotiSegUmInf", virg(pg("cada chamada seguinte (µs)", 1, "inf")), "nVCPotiSegUmSup", virg(pg("cada chamada seguinte (µs)", 1, "sup")),
  "nVCPotiPrimOito", virg(pg("primeira chamada (µs)", 8)), "nVCPotiSegOito", virg(pg("cada chamada seguinte (µs)", 8)),
  "nVCPotiBandaUm", virg(pg("banda do trecho (GB/s)", 1)), "nVCPotiBandaCinco", virg(pg("banda do trecho (GB/s)", 5)),
  "nVCPotiBandaCincoInf", virg(pg("banda do trecho (GB/s)", 5, "inf")), "nVCPotiBandaCincoSup", virg(pg("banda do trecho (GB/s)", 5, "sup")),
  "nVCDiagRes", pct(median(dgt$frac_res_acima_2)), "nVCDiagResMax", pct(max(dgt$frac_res_acima_2)), "nVCDiagQQMin", virg(min(dgt$cor_qq), 2),
  "nVCDiagCookMax", pct(max(dgt$frac_cook_acima_4n)), "nVCBoot", fmtn(NBOOT))
write_csv(mac |> mutate(origem = "modelo-v5-*.csv (entrega-e3/R/modelo_v5.R)"), file.path(tab, "modelo-v5-valores.csv"))
print(mac, n = 120, width = 200)
cat("MODELO_V5_OK\n")
