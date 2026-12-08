# Funções comuns ao modelo do experimento (07/12): dados, blocos de colunas, ajuste com e sem as restrições físicas,
# validação cruzada por job, bootstrap pareado. Usado por modelo_v5.R e validacao_modelo.R, para que a seleção e os
# protótipos usem exatamente as mesmas dobras, os mesmos pesos e o mesmo ajuste.
# Espera, no ambiente de quem o chama: a = commandArgs(trailingOnly = TRUE) com <tabelas> <hardware-ordem.csv> <28/10>.
invisible(Sys.setlocale("LC_CTYPE", "C.UTF-8"))
suppressMessages({library(readr); library(dplyr); library(tidyr); library(purrr)})
a <- commandArgs(trailingOnly = TRUE)
if (!exists("tab", inherits = TRUE)) tab <- a[1]      # quem chama pode já ter definido (validacao_modelo.R tem outra ordem de argumentos)
if (!exists("dant", inherits = TRUE)) dant <- a[3]
enlace <- read_csv(a[2], show_col_types = FALSE) |> select(host, link_reference_GBps)
amd <- c("lunaris", "sirius")
virg <- function(x, d = 1) formatC(x, format = "f", digits = d, decimal.mark = ",", big.mark = ".")
pct <- function(x, d = 1) virg(100 * x, d)
nucleos <- max(1L, as.integer(Sys.getenv("SLURM_CPUS_PER_TASK", "1")))
pmap_l <- function(x, f) { r <- parallel::mclapply(x, f, mc.cores = nucleos, mc.preschedule = TRUE)
  erro <- vapply(r, inherits, logical(1), "try-error"); if (any(erro)) stop(r[[which(erro)[1]]]); r }
BSEL <- 400   # reamostragens do EP de seleção, como em modelo_final.R

lim <- read_csv(file.path(tab, "modelo-final-limites-escolhidos.csv"), show_col_types = FALSE)
LPE <- lim$lim_peq_bytes; LGE <- lim$lim_grande_bytes; K1 <- lim$lim_banda1_bytes; K2 <- lim$lim_banda2_bytes
LP <- 1024 * 4^(0:4); LG <- 2^20 * c(1 / 4, 1, 4); NOS <- c(n1 = 2^20, n4 = 4 * 2^20, n16 = 16 * 2^20, n64 = 64 * 2^20)
classes <- list(`6` = c("1 KiB", "4 KiB", "16 KiB", "64 KiB", "256 KiB", "1 MiB ou mais"),
                `7` = c("1 KiB", "4 KiB", "16 KiB", "64 KiB", "256 KiB", "1 MiB", "4 MiB ou mais"),
                `8` = c("1 KiB", "4 KiB", "16 KiB", "64 KiB", "256 KiB", "1 MiB", "4 MiB", "16 MiB ou mais"),
                `9` = c("1 KiB", "4 KiB", "16 KiB", "64 KiB", "256 KiB", "1 MiB", "4 MiB", "16 MiB", "64 MiB ou mais"))
XMIN <- 4; XMAX <- 28   # log2 do menor (16 B) e do maior (256 MiB) pedaço medido
B0S <- 2^20 * 2^(-2:6)  # grade de B0 da banda saturante: 256 KiB a 64 MiB

prep <- function(x) x |> mutate(ped = bytes / k, x2 = log2(ped), lc = round(log(ped / 1024, 4)),
  cls6 = pmin(pmax(lc, 0), 5) + 1, cls7 = pmin(pmax(lc, 0), 6) + 1, cls8 = pmin(pmax(lc, 0), 7) + 1, cls9 = pmin(pmax(lc, 0), 8) + 1)
fin_todos <- read_csv(file.path(tab, "medias-por-job.csv"), show_col_types = FALSE) |> filter(!reprovado) |>
  transmute(host, indice, memoria, direcao, bytes, k, us = media_job) |> prep()
fin <- filter(fin_todos, indice %% 2 == 1); pares <- filter(fin_todos, indice %% 2 == 0)
fj_ant <- read_csv(file.path(dant, "verificacao-jobs.csv"), show_col_types = FALSE) |> select(host, indice, reprovado)
ant <- read_csv(file.path(dant, "verificacao-celulas.csv.gz"), show_col_types = FALSE) |>
  transmute(host, indice, memoria, direcao, bytes, k, us = 1000 * media) |>
  left_join(fj_ant, by = c("host", "indice")) |> filter(!reprovado) |> select(-reprovado) |> prep()
stopifnot(all(fin$indice %% 2 == 1), !any(paste(pares$host, pares$indice) %in% paste(fin$host, fin$indice)))

# ---------------------------------------------------------------------------------------------------------------
# Blocos de colunas. Convenção de nomes: "s<i>" inclinação do trecho i da banda; "lam" aquecimento; "a<j>" valor de α
# (classe ou nó); "f<j>"/"n<j>" primeira chamada/chamada seguinte; as demais são livres. Colunas com limite (≥ 0):
# s (só no ajuste com restrições, como u = inclinação − 1/enlace), lam, a, f, n.
trechos <- function(B, nos) { cortes <- c(0, nos, Inf)
  M <- sapply(seq_len(length(cortes) - 1), function(i) pmax(0, pmin(B, cortes[i + 1]) - cortes[i]))
  M <- matrix(M, nrow = length(B)); colnames(M) <- paste0("s", seq_len(ncol(M))); M }
alfa_cls <- function(g, n) { cl <- g[[paste0("cls", n)]]
  M <- sapply(seq_along(classes[[n]]), function(j) g$k * (cl == j)); M <- matrix(M, nrow = nrow(g)); colnames(M) <- paste0("a", seq_len(ncol(M))); M }
chapeu <- function(x, nos) sapply(seq_along(nos), function(i) {   # base linear por partes: 1 no nó i, 0 nos vizinhos
  e <- if (i > 1) nos[i - 1] else -Inf; d <- if (i < length(nos)) nos[i + 1] else Inf
  ifelse(x <= nos[i], if (is.finite(e)) pmax(0, (x - e) / (nos[i] - e)) else 1, if (is.finite(d)) pmax(0, (d - x) / (d - nos[i])) else 1) })
alfa_nos <- function(g, nos, pref = "a", mult = g$k) { M <- matrix(chapeu(pmin(pmax(g$x2, min(nos)), max(nos)), nos), nrow = nrow(g)) * mult
  colnames(M) <- paste0(pref, seq_along(nos)); M }
caminhos <- function(g, lp = LPE, lg = LGE) cbind(peq = if (lp > 0) as.numeric(g$ped <= lp), pg = if (lg > 0) as.numeric(g$ped >= lg))

# Um modelo = função que devolve, para os dados de uma unidade de ajuste, a matriz X (com nomes), e, opcional, a grade
# de B0. A unidade é a configuração (host × memória × direção) ou, nos agrupados, o host × direção ou o host: as
# colunas que não são compartilhadas são multiplicadas pelo indicador da configuração.
# Família P3: custo da primeira chamada (f_s) e de cada chamada seguinte (n_s) por classe de pedaço, mais a banda
X_p3 <- function(g, ncl = 7, nos = c(K1, K2)) { I <- alfa_cls(g, as.character(ncl)) / g$k; Fm <- I; colnames(Fm) <- sub("^a", "f", colnames(I))
  Nm <- I * (g$k - 1); colnames(Nm) <- sub("^a", "n", colnames(I)); cbind(Fm, Nm, trechos(g$bytes, nos)) }
X_v4 <- function(g, ncl = 7, nos = c(K1, K2), lp = LPE, lg = LGE) cbind(`(Intercept)` = 1, caminhos(g, lp, lg), alfa_cls(g, as.character(ncl)), trechos(g$bytes, nos))
modelos <- list(
  v4   = list(nome = "v4: 3 caminhos, α em 7 classes, banda em 3 trechos", X = function(g) X_v4(g)),
  P1   = list(nome = "P1: α linear em log2(B/K), caminhos, banda em 3 trechos",
              X = function(g) cbind(`(Intercept)` = 1, caminhos(g), alfa_nos(g, c(XMIN, XMAX)), trechos(g$bytes, c(K1, K2)))),
  P1b  = list(nome = "P1b: α linear por partes (nós em 16 B, 16 KiB, 1 MiB, 256 MiB), caminhos, banda em 3 trechos",
              X = function(g) cbind(`(Intercept)` = 1, caminhos(g), alfa_nos(g, c(XMIN, 14, 20, XMAX)), trechos(g$bytes, c(K1, K2)))),
  P1m  = list(nome = "P1m: α linear em log2(B/K), banda em 3 trechos, sem caminhos",
              X = function(g) cbind(`(Intercept)` = 1, alfa_nos(g, c(XMIN, XMAX)), trechos(g$bytes, c(K1, K2)))),
  P2   = list(nome = "P2: caminhos, α em 7 classes, banda saturante (β∞, λ, B0)", sat = TRUE,
              X = function(g, B0) cbind(`(Intercept)` = 1, caminhos(g), alfa_cls(g, "7"), trechos(g$bytes, numeric(0)), lam = 1 - exp(-g$bytes / B0))),
  P2b  = list(nome = "P2b: caminhos, α linear em log2(B/K), banda saturante", sat = TRUE,
              X = function(g, B0) cbind(`(Intercept)` = 1, caminhos(g), alfa_nos(g, c(XMIN, XMAX)), trechos(g$bytes, numeric(0)), lam = 1 - exp(-g$bytes / B0))),
  P2m  = list(nome = "P2m: α único, banda saturante (3 parâmetros + aquecimento)", sat = TRUE,
              X = function(g, B0) cbind(`(Intercept)` = 1, a1 = g$k, trechos(g$bytes, numeric(0)), lam = 1 - exp(-g$bytes / B0))),
  P3   = list(nome = "P3: primeira chamada e seguintes por classe (7 + 7), banda em 3 trechos", X = function(g) X_p3(g)),
  P3c  = list(nome = "P3c: primeira chamada e seguintes lineares em log2(B/K), caminhos, banda em 3 trechos",
              X = function(g) cbind(alfa_nos(g, c(XMIN, XMAX), "f", 1), alfa_nos(g, c(XMIN, XMAX), "n", g$k - 1), caminhos(g), trechos(g$bytes, c(K1, K2)))),
  P3d  = list(nome = "P3d: v4 + δ·[K > 1]", X = function(g) cbind(X_v4(g), `K>1` = as.numeric(g$k > 1))),
  P4   = list(nome = "P4: v4 com α comum a pinned e pageable (host × direção)", nivel = "host_dir", X = function(g) X_v4(g)),
  P4b  = list(nome = "P4b: v4 com α comum às 4 configurações do host", nivel = "host", X = function(g) X_v4(g)),
  P5   = list(nome = "P5: v4 + c_K·log2(K)", X = function(g) cbind(X_v4(g), logK = log2(g$k))),
  P6   = list(nome = "P6: v4 ajustado pelo erro relativo absoluto (a perda do critério)", perda = "l1rel", X = function(g) X_v4(g))
)

# ---------------------------------------------------------------------------------------------------------------
# Ajuste. lm.wfit sem restrições; com restrições, NNLS com as colunas livres projetadas fora.
# NNLS de Lawson e Hanson. Devolve os coeficientes com os atributos "iteracoes" e "convergiu" (TRUE só quando o laço
# termina pela condição de otimalidade, não por maxit; R-041). A verificação KKT do problema completo fica em ajusta().
nnls <- function(A, b, tol = 1e-10, maxit = 30 * ncol(A)) {
  n <- ncol(A); sc <- sqrt(colSums(A^2)); sc[sc == 0] <- 1; A <- sweep(A, 2, sc, "/")
  x <- numeric(n); P <- logical(n); w <- drop(crossprod(A, b)); it <- 0; conv <- FALSE
  repeat {
    if (!any(!P & w > tol * max(1, abs(w)))) { conv <- TRUE; break }
    if (it >= maxit) break
    it <- it + 1; j <- which(!P)[which.max(w[!P])]; P[j] <- TRUE; inner <- 0
    repeat {
      inner <- inner + 1; if (inner > 3 * n) stop("NNLS_NAO_CONVERGIU: laço interno sem saída")
      z <- numeric(n); cz <- qr.coef(qr(A[, P, drop = FALSE]), b); cz[is.na(cz)] <- 0; z[P] <- cz
      if (all(z[P] > tol)) break
      Q <- P & z <= tol; al <- min(x[Q] / (x[Q] - z[Q])); x <- x + al * (z - x); P <- P & x > tol; x[!P] <- 0
      if (!any(P)) { z <- x; break } }
    x <- z; w <- drop(crossprod(A, b - A %*% x)) }
  structure(x / sc, iteracoes = it, convergiu = conv) }
# Tolerância KKT (R-041), no problema ponderado completo min ||Xw b − yw||², com g = Xw'(yw − Xw b) e a escala
# normalizada g_j / (||Xw_j|| ||yw||) (o cosseno entre a coluna e o resíduo): |g| ≤ TOL_KKT nas colunas livres e nas
# limitadas com coeficiente > 0; g ≤ TOL_KKT nas limitadas em zero; coeficientes limitados ≥ 0; tudo finito.
TOL_KKT <- 1e-6
kkt <- function(Xw, yw, b, lb) {
  g <- drop(crossprod(Xw, yw - Xw %*% b)); den <- sqrt(colSums(Xw^2)) * sqrt(sum(yw^2)); den[den == 0] <- 1; g <- g / den
  ativo <- !lb | b > 0
  max(c(abs(g[ativo]), pmax(g[!ativo], 0), pmax(-b[lb], 0) / pmax(1, abs(b[lb])), 0)) }
# nomes com ou sem o prefixo "<memória> <direção>|" das colunas próprias de cada configuração nos agrupados
e_s <- function(nm) grepl("(^|\\|)s[0-9]+$", nm)
limitada <- function(nm, restrito) grepl("(^|\\|)(a|f|n)[0-9]+$|(^|\\|)lam$", nm) | (restrito & e_s(nm))
ajusta <- function(X, y, w, restrito, L0, perda = "ls") {
  nm <- colnames(X); off <- if (restrito) L0 * rowSums(X[, e_s(nm), drop = FALSE]) else 0
  yy <- y - off
  if (perda == "l1rel") {   # IRLS para min Σ |y − Xb| / y, partindo do ajuste de mínimos quadrados
    b <- ajusta(X, y, w, restrito, L0); for (i in 1:30) { r <- abs(yy - drop(X %*% b)); ww <- 1 / (y * pmax(r, 1e-6 * y))
      b <- ajusta(X, y, ww, restrito, L0) }; return(b) }
  if (!restrito) { b <- lm.wfit(X, yy, w)$coefficients; b[is.na(b)] <- 0; return(b) }
  sw <- sqrt(w); Xw <- X * sw; yw <- yy * sw; lb <- limitada(nm, TRUE); b <- setNames(numeric(ncol(X)), nm)
  if (any(!lb)) { qf <- qr(Xw[, !lb, drop = FALSE]); Q <- qr.Q(qf)[, seq_len(qf$rank), drop = FALSE]
    C <- Xw[, lb, drop = FALSE]; Cp <- C - Q %*% crossprod(Q, C); yp <- yw - Q %*% crossprod(Q, yw)
    r <- nnls(Cp, drop(yp)); b[lb] <- r; f <- qr.coef(qf, yw - C %*% b[lb]); f[is.na(f)] <- 0; b[!lb] <- f
  } else { r <- nnls(Xw, yw); b[] <- r }
  # verificação de cada ajuste restrito (R-041): o build para se o NNLS não convergiu ou se o KKT falhou
  k <- kkt(Xw, yw, b, lb)
  if (!isTRUE(attr(r, "convergiu"))) stop(sprintf("NNLS_NAO_CONVERGIU: maxit atingido (%d iterações, %d colunas)", attr(r, "iteracoes"), ncol(X)))
  if (any(!is.finite(b))) stop("NNLS_COEFICIENTE_INDEFINIDO")
  if (k > TOL_KKT) stop(sprintf("NNLS_KKT_FALHOU: resíduo KKT %.3g > %.0e (%d colunas)", k, TOL_KKT, ncol(X)))
  structure(b, iteracoes = attr(r, "iteracoes"), kkt = k) }
prediz <- function(X, b, restrito, L0) drop(X %*% b) + if (restrito) L0 * rowSums(X[, e_s(colnames(X)), drop = FALSE]) else 0
# Inclinações (µs/byte) que a banda tem de respeitar e α que têm de ser ≥ 0, por configuração da unidade
checa <- function(b, nm_cfg, restrito, L0, B0 = NA) {
  s <- b[grepl("^s[0-9]+$", names(b))]; if (restrito) s <- L0 + s
  lam <- if ("lam" %in% names(b)) b[["lam"]] else 0
  incl <- c(s, if (lam != 0) s[1] + lam / B0)
  al <- b[grepl("^(a|f|n)[0-9]+$", names(b))]
  c(banda = length(s) > 0 && all(incl > 0 & incl >= L0 * (1 - 1e-9)), alfa = all(al >= -1e-9)) }

# ---------------------------------------------------------------------------------------------------------------
# Unidades de ajuste e dobras. As dobras usam o mesmo sorteio de modelo_final.R (semente 20261205, dentro do host).
dobras <- function(dd, semente = 20261205, nd = 5) { set.seed(semente)
  dd |> left_join(dd |> distinct(host, indice) |> group_by(host) |> mutate(dobra = sample(rep(1:nd, length.out = n()))) |> ungroup(),
                  by = c("host", "indice")) }
unidades <- function(dd, nivel) { chave <- switch(nivel, config = paste(dd$host, dd$memoria, dd$direcao), host_dir = paste(dd$host, dd$direcao), host = dd$host)
  split(dd, chave) }
# X de uma unidade: colunas próprias de cada configuração, menos as de α, que ficam comuns nos agrupados
X_unid <- function(md, g, nivel, B0 = NULL) {
  xb <- function(h) if (isTRUE(md$sat)) md$X(h, B0) else md$X(h)
  if (nivel == "config") return(xb(g))
  cfg <- paste(g$memoria, g$direcao); X <- xb(g); nm <- colnames(X); com <- grepl("^a[0-9]+$", nm)
  prop <- do.call(cbind, lapply(sort(unique(cfg)), function(cc) { M <- X[, !com, drop = FALSE] * (cfg == cc); colnames(M) <- paste0(cc, "|", nm[!com]); M }))
  cbind(prop, X[, com, drop = FALSE]) }
L0_de <- function(g) 1e-3 / enlace$link_reference_GBps[enlace$host == g$host[1]]
# Erro de validação cruzada (por linha, na ordem de "id") e admissibilidade (ajuste com todos os jobs do conjunto)
avalia <- function(md, dd, restrito, nd = 5) {
  nivel <- if (is.null(md$nivel)) "config" else md$nivel; perda <- if (is.null(md$perda)) "ls" else md$perda
  b0s <- if (isTRUE(md$sat)) B0S else NA
  us <- unidades(dd, nivel)
  nn <- c(ajustes = 0, iteracoes_max = 0, kkt_max = 0)   # registro dos ajustes restritos (R-041)
  reg <- function(b) if (restrito) nn <<- c(ajustes = nn[["ajustes"]] + 1, iteracoes_max = max(nn[["iteracoes_max"]], attr(b, "iteracoes")),
                                             kkt_max = max(nn[["kkt_max"]], attr(b, "kkt")))
  ajuste_b0 <- function(g, tr, w) {   # escolhe B0 no treino (menor soma de quadrados ponderada) quando a banda é saturante
    best <- NULL; for (B0 in b0s) { X <- X_unid(md, g, nivel, if (is.na(B0)) NULL else B0); L0 <- L0_de(g)
      b <- ajusta(X[tr, , drop = FALSE], g$us[tr], w, restrito, L0, perda); if (perda == "ls") reg(b)
      sq <- sum(w * (g$us[tr] - prediz(X[tr, , drop = FALSE], b, restrito, L0))^2)
      if (is.null(best) || sq < best$sq) best <- list(sq = sq, b = b, X = X, B0 = B0) }
    best }
  r <- lapply(us, function(g) {
    L0 <- L0_de(g); cel <- paste(g$memoria, g$direcao, g$bytes, g$k)
    pw <- function(sel) 1 / ave(g$us[sel], cel[sel], FUN = sd)^2
    cv <- bind_rows(lapply(seq_len(nd), function(f) { tr <- g$dobra != f; te <- !tr; fit <- ajuste_b0(g, tr, pw(tr))
      tibble(id = g$id[te], err = abs(prediz(fit$X[te, , drop = FALSE], fit$b, restrito, L0) / g$us[te] - 1)) }))
    tudo <- ajuste_b0(g, rep(TRUE, nrow(g)), pw(rep(TRUE, nrow(g))))
    ck <- vapply(split(seq_len(nrow(g)), paste(g$memoria, g$direcao)), function(ii) {
      bb <- tudo$b; nm <- names(bb); cc <- paste(g$memoria[ii[1]], g$direcao[ii[1]])
      if (nivel != "config") { own <- startsWith(nm, paste0(cc, "|")); bb <- c(setNames(bb[own], sub("^.*\\|", "", nm[own])), bb[!grepl("\\|", nm)]) }
      checa(bb, cc, restrito, L0, tudo$B0) }, c(banda = TRUE, alfa = TRUE))
    list(cv = cv, banda = sum(!ck["banda", ]), alfa = sum(!ck["alfa", ]), B0 = tudo$B0) })
  cv <- bind_rows(lapply(r, `[[`, "cv")) |> arrange(id)
  list(err = cv$err, bandas_acima = sum(map_int(r, "banda")), alfas_negativos = sum(map_int(r, "alfa")),
       B0_mediano = if (isTRUE(md$sat)) median(map_dbl(r, "B0")) else NA_real_, nnls = nn) }
n_par <- function(md, dd) {   # parâmetros por configuração (nos agrupados, os comuns divididos entre as configurações)
  g <- dd[dd$host == dd$host[1], ]; nivel <- if (is.null(md$nivel)) "config" else md$nivel; u <- unidades(g, nivel)
  X <- X_unid(md, u[[1]], nivel, if (isTRUE(md$sat)) B0S[1] else NULL); ncfg <- n_distinct(paste(g$memoria, g$direcao))
  (ncol(X) * length(u)) / ncfg + isTRUE(md$sat) }

# ---------------------------------------------------------------------------------------------------------------
crit <- function(err, nv) (median(err[nv]) + median(err[!nv])) / 2
p90 <- function(err) unname(quantile(err, .9))
campanhas <- list(final = dobras(fin) |> arrange(host, memoria, direcao, indice, bytes, k) |> mutate(id = row_number()),
                  `28/10` = dobras(ant) |> arrange(host, memoria, direcao, indice, bytes, k) |> mutate(id = row_number()))
nv_de <- function(dd) !dd$host %in% amd
# bootstrap pareado de jobs dentro do host: a mesma reamostragem para todos os modelos de uma campanha
pesos_boot <- function(dd, B, semente = 20261206) { set.seed(semente)
  jobs <- distinct(dd, host, indice) |> mutate(j = row_number()); ix <- left_join(select(dd, host, indice), jobs, by = c("host", "indice"))$j
  cnt <- replicate(B, tabulate(unlist(lapply(split(jobs$j, jobs$host), function(v) v[sample.int(length(v), length(v), TRUE)])), nrow(jobs)))
  cnt[ix, , drop = FALSE] }
crit_boot <- function(err, W, nv) { wm <- function(sel) { o <- which(sel)[order(err[sel])]; cw <- apply(W[o, , drop = FALSE], 2, cumsum)
    apply(cw, 2, function(z) err[o][which(z >= z[length(z)] / 2)[1]]) }
  (wm(nv) + wm(!nv)) / 2 }


# Ajuste em um conjunto (treino) e previsão de outro (teste), por unidade, com a cobertura do intervalo de predição de
# 95% de um job novo (erro-padrão robusto agrupado por job, CR1, nas colunas que não estão no limite, mais a variância
# entre jobs da célula no treino; a mesma fórmula de validacao_modelo.R). Pesos só do treino.
preve <- function(md, restrito, treino, teste) {
  nivel <- if (is.null(md$nivel)) "config" else md$nivel; perda <- if (is.null(md$perda)) "ls" else md$perda
  tudo <- bind_rows(treino |> mutate(papel = "ajuste"), teste |> mutate(papel = "teste")) |> arrange(host, memoria, direcao, indice, bytes, k)
  bind_rows(pmap_l(unidades(tudo, nivel), function(g) { L0 <- L0_de(g); tr <- g$papel == "ajuste"; te <- !tr
    if (!any(te) || !any(tr)) return(NULL)
    cel <- paste(g$memoria, g$direcao, g$bytes, g$k); w <- 1 / ave(g$us[tr], cel[tr], FUN = sd)^2
    best <- NULL; for (B0 in (if (isTRUE(md$sat)) B0S else NA)) { X <- X_unid(md, g, nivel, if (is.na(B0)) NULL else B0)
      b <- ajusta(X[tr, , drop = FALSE], g$us[tr], w, restrito, L0, perda); sq <- sum(w * (g$us[tr] - prediz(X[tr, , drop = FALSE], b, restrito, L0))^2)
      if (is.null(best) || sq < best$sq) best <- list(sq = sq, b = b, X = X) }
    X <- best$X; b <- best$b; prev <- prediz(X, b, restrito, L0)
    livre <- !(limitada(colnames(X), restrito) & abs(b) < 1e-12) & colSums(X[tr, , drop = FALSE]^2) > 0
    Xl <- X[tr, livre, drop = FALSE]; e <- g$us[tr] - prev[tr]; job <- paste(g$host[tr], g$indice[tr])
    qx <- qr(Xl * sqrt(w)); keep <- qx$pivot[seq_len(qx$rank)]; Xl <- Xl[, keep, drop = FALSE]
    pao <- chol2inv(qr.R(qr(Xl * sqrt(w)))); U <- rowsum(Xl * (w * e), job, reorder = FALSE); G <- nrow(U); n <- nrow(Xl); np <- ncol(Xl)
    V <- (G / (G - 1)) * ((n - 1) / (n - np)) * pao %*% crossprod(U) %*% pao; s2 <- sum(w * e^2) / (n - np)
    Xt <- X[te, livre, drop = FALSE][, keep, drop = FALSE]; se <- sqrt(rowSums((Xt %*% V) * Xt))
    vc <- tapply(g$us[tr], cel[tr], var)[cel[te]]; q <- qt(.975, G - 1)
    # (os vetores são calculados antes: dentro de tibble(), "prev" e "us" já seriam as colunas recém-criadas)
    pt <- prev[te]; ut <- g$us[te]; dentro <- unname(abs(ut - pt) <= q * sqrt(se^2 + s2 * as.vector(vc)))
    tibble(host = g$host[te], memoria = g$memoria[te], direcao = g$direcao[te], indice = g$indice[te], bytes = g$bytes[te], k = g$k[te],
           us = ut, prev = pt, err = abs(pt / ut - 1), dentro = dentro) })) }
# IC95% da mediana do erro por bootstrap de jobs inteiros dentro do host (mediana ponderada pelas contagens)
ic_mediana <- function(e, B, semente = 20261208) { set.seed(semente)
  jobs <- distinct(e, host, indice) |> mutate(j = row_number()); ix <- left_join(select(e, host, indice), jobs, by = c("host", "indice"))$j
  o <- order(e$err); v <- e$err[o]; jo <- ix[o]
  bt <- replicate(B, { cnt <- tabulate(unlist(lapply(split(jobs$j, jobs$host), function(x) x[sample.int(length(x), length(x), TRUE)])), nrow(jobs))
    cs <- cumsum(cnt[jo]); v[which(cs >= cs[length(cs)] / 2)[1]] })
  unname(quantile(bt, c(.025, .975))) }
# Modelo a partir da especificação salva por modelo_v5.R (família, classes, nós, limites)
md_de <- function(sp) if (sp$familia == "P3") list(X = function(g) X_p3(g, sp$ncl, sp$nos)) else
  if (sp$familia == "v4") list(X = function(g) X_v4(g, sp$ncl, sp$nos, sp$lp, sp$lg)) else stop("família sem especificação: ", sp$familia)
