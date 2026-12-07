# Famílias alternativas ao modelo do experimento, no mesmo protocolo (06/12; achados R-032 e R-033 da revisão).
#
# Pergunta: o modelo escolhido (v4: 3 caminhos, α em 7 classes, banda em 3 trechos, 13 parâmetros por configuração)
# continua sendo o melhor candidato quando se testam formas que a família de 1.152 candidatos não cobre?
# Protocolo, idêntico ao da seleção (modelo_final.R):
#  - seleção só nos jobs ímpares da campanha final; os pares só no fim, para relatar o erro;
#  - validação cruzada em 5 dobras de jobs inteiros, sorteadas dentro do host (mesma semente: as mesmas dobras);
#  - peso = 1/variância entre jobs da célula, estimado só no treino de cada dobra;
#  - critério = (erro mediano NVIDIA + erro mediano AMD)/2; ao lado, o p90;
#  - admissível: toda banda marginal em (0, capacidade de referência do enlace] e todo custo por chamada ≥ 0;
#  - replicação: o mesmo cálculo, do zero, na campanha de 28/10;
#  - EP por bootstrap de jobs inteiros dentro do host, pareado (a mesma reamostragem para o v4 e para o protótipo).
# Regra (fixada antes de rodar): um protótipo substitui o v4 só se for admissível nas duas campanhas e, nas duas,
# ou errar menos que o v4 por mais de 1 EP do v4, ou ficar a até 1 EP dele com menos parâmetros.
#
# Cada protótipo é ajustado de dois jeitos: mínimos quadrados ponderados (as restrições físicas só como filtro de
# admissibilidade) e mínimos quadrados ponderados com as restrições impostas no ajuste (α ≥ 0, banda ≤ enlace;
# admissível por construção). As restrições viram limites simples numa reparametrização: banda por trechos com a
# inclinação de cada trecho = 1/enlace + u, u ≥ 0; α contínuo pelos valores nos nós, ≥ 0. Solução por mínimos
# quadrados não negativos (Lawson e Hanson, 1974) com as colunas livres projetadas fora; sem pacotes além do R base.
#
# Protótipos (nomes curtos nas tabelas):
#  P1  α contínuo e linear em log2(B/K) (2 parâmetros no lugar de 7 classes), caminhos e banda em 3 trechos do v4;
#  P1b α linear por partes em log2(B/K), nós em 16 B, 16 KiB, 1 MiB e 256 MiB (os limites dos caminhos);
#  P1m α linear, sem os caminhos (o mínimo com α contínuo);
#  P2  banda saturante contínua no lugar dos trechos: B/β∞ + λ(1 − e^(−B/B0)), λ ≥ 0, B0 escolhido no treino de cada
#      dobra numa grade de 256 KiB a 64 MiB (a banda marginal sobe de 1/(1/β∞ + λ/B0) até β∞). A forma
#      v(B) = β∞·B/(B + B0) dá t = (B + B0)/β∞ = B/β∞ + constante: é o modelo de 3 parâmetros, com B0 não identificado;
#  P2b P2 com α linear em log2(B/K); P2m saturante com α único (Hockney com aquecimento);
#  P3  primeira chamada diferente das seguintes, por classe de pedaço: t = Σ_s [B/K ∈ s]·(f_s + (K − 1)·n_s) + banda,
#      f_s ≥ 0 e n_s ≥ 0 (o custo da primeira chamada e o de cada chamada seguinte);
#  P3c o mesmo com f e n lineares em log2(B/K), mais os caminhos;
#  P3d v4 + δ·[K > 1] (um custo a mais quando há chamadas seguintes);
#  P4  v4 com α comum a pinned e pageable em cada host × direção (agrupamento parcial);
#  P4b v4 com α comum às quatro configurações do host;
#  P5  v4 + c_K·log2(K);
#  P6  v4 ajustado pela perda do critério: erro relativo absoluto (IRLS), para ver se a função de perda muda o erro.
# Ainda: os limites dos caminhos escolhidos separadamente para NVIDIA e AMD (15 pares cada); a robustez da seleção do
# v4 a outras sementes, a 10 dobras e ao critério pela média; o baseline de célula por média, mediana e média aparada.
# Uso: Rscript entrega-e3/R/modelo_alternativas.R <tabelas> <hardware-ordem.csv> <dados-campanha-28-10>

invisible(Sys.setlocale("LC_CTYPE", "C.UTF-8"))
suppressMessages({library(readr); library(dplyr); library(tidyr); library(purrr)})
a <- commandArgs(trailingOnly = TRUE); tab <- a[1]; dant <- a[3]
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
                `8` = c("1 KiB", "4 KiB", "16 KiB", "64 KiB", "256 KiB", "1 MiB", "4 MiB", "16 MiB ou mais"))
XMIN <- 4; XMAX <- 28   # log2 do menor (16 B) e do maior (256 MiB) pedaço medido
B0S <- 2^20 * 2^(-2:6)  # grade de B0 da banda saturante: 256 KiB a 64 MiB

prep <- function(x) x |> mutate(ped = bytes / k, x2 = log2(ped), lc = round(log(ped / 1024, 4)),
  cls6 = pmin(pmax(lc, 0), 5) + 1, cls7 = pmin(pmax(lc, 0), 6) + 1, cls8 = pmin(pmax(lc, 0), 7) + 1)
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
  P3   = list(nome = "P3: primeira chamada e seguintes por classe (7 + 7), banda em 3 trechos",
              X = function(g) { I <- alfa_cls(g, "7") / g$k; Fm <- I; colnames(Fm) <- sub("^a", "f", colnames(I))
                Nm <- I * (g$k - 1); colnames(Nm) <- sub("^a", "n", colnames(I)); cbind(Fm, Nm, trechos(g$bytes, c(K1, K2))) }),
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
nnls <- function(A, b, tol = 1e-10, maxit = 30 * ncol(A)) {
  n <- ncol(A); sc <- sqrt(colSums(A^2)); sc[sc == 0] <- 1; A <- sweep(A, 2, sc, "/")
  x <- numeric(n); P <- logical(n); w <- drop(crossprod(A, b)); it <- 0
  while (any(!P & w > tol * max(1, abs(w))) && it < maxit) {
    it <- it + 1; j <- which(!P)[which.max(w[!P])]; P[j] <- TRUE
    repeat {
      z <- numeric(n); cz <- qr.coef(qr(A[, P, drop = FALSE]), b); cz[is.na(cz)] <- 0; z[P] <- cz
      if (all(z[P] > tol)) break
      Q <- P & z <= tol; al <- min(x[Q] / (x[Q] - z[Q])); x <- x + al * (z - x); P <- P & x > tol; x[!P] <- 0
      if (!any(P)) { z <- x; break } }
    x <- z; w <- drop(crossprod(A, b - A %*% x)) }
  x / sc }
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
    b[lb] <- nnls(Cp, drop(yp)); f <- qr.coef(qf, yw - C %*% b[lb]); f[is.na(f)] <- 0; b[!lb] <- f
  } else b[] <- nnls(Xw, yw)
  b }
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
  ajuste_b0 <- function(g, tr, w) {   # escolhe B0 no treino (menor soma de quadrados ponderada) quando a banda é saturante
    best <- NULL; for (B0 in b0s) { X <- X_unid(md, g, nivel, if (is.na(B0)) NULL else B0); L0 <- L0_de(g)
      b <- ajusta(X[tr, , drop = FALSE], g$us[tr], w, restrito, L0, perda)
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
       B0_mediano = if (isTRUE(md$sat)) median(map_dbl(r, "B0")) else NA_real_) }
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

grade <- expand_grid(modelo = names(modelos), restrito = c(FALSE, TRUE)) |> filter(!(modelo == "P6" & restrito))
res <- list(); boot <- list()
for (cp in names(campanhas)) { dd <- campanhas[[cp]]; nv <- nv_de(dd); W <- pesos_boot(dd, BSEL)
  R <- pmap_l(seq_len(nrow(grade)), function(i) avalia(modelos[[grade$modelo[i]]], dd, grade$restrito[i]))
  cb <- lapply(R, function(r) crit_boot(r$err, W, nv)); iv4 <- which(grade$modelo == "v4" & !grade$restrito)
  res[[cp]] <- grade |> mutate(campanha = cp, nome = map_chr(modelo, ~ modelos[[.x]]$nome),
    parametros = map_dbl(modelo, ~ n_par(modelos[[.x]], dd)), criterio = map_dbl(R, ~ crit(.x$err, nv)),
    ep = map_dbl(cb, sd), dif_v4 = criterio - criterio[iv4], ep_dif_v4 = map_dbl(cb, ~ sd(.x - cb[[iv4]])),
    ep_v4 = sd(cb[[iv4]]), p90 = map_dbl(R, ~ p90(.x$err)), erro_nvidia = map_dbl(R, ~ median(.x$err[nv])),
    erro_amd = map_dbl(R, ~ median(.x$err[!nv])), bandas_acima_do_enlace = map_int(R, "bandas_acima"),
    alfas_negativos = map_int(R, "alfas_negativos"), B0_mediano_mib = map_dbl(R, "B0_mediano") / 2^20)
  res[[paste0(cp, "_host")]] <- bind_rows(lapply(seq_along(R), function(i) tibble(modelo = grade$modelo[i], restrito = grade$restrito[i],
    campanha = cp, host = dd$host, err = R[[i]]$err))) |> group_by(modelo, restrito, campanha, host) |> summarise(erro_mediano = median(err), .groups = "drop")
  cat("ALTERNATIVAS", cp, "avaliadas:", nrow(grade), "\n") }
tab_cv <- bind_rows(res$final, res$`28/10`) |> mutate(admissivel = bandas_acima_do_enlace == 0 & alfas_negativos == 0)
# conferência: o v4 sem restrições reproduz o critério da seleção (mesmas dobras, mesmos pesos)
sel <- read_csv(file.path(tab, "modelo-final-selecao.csv"), show_col_types = FALSE) |> filter(escolhido)
v4cv <- tab_cv |> filter(modelo == "v4", !restrito)
stopifnot(isTRUE(all.equal(v4cv$criterio[v4cv$campanha == "final"], sel$criterio[startsWith(sel$campanha, "final")], tolerance = 1e-9)),
          isTRUE(all.equal(v4cv$criterio[v4cv$campanha == "28/10"], sel$criterio[startsWith(sel$campanha, "28/10")], tolerance = 1e-9)))
cat("ALTERNATIVAS_CONFERE o v4 reproduz o critério da seleção nas duas campanhas\n")

# Regra fixada: substitui o v4 se admissível nas duas e, nas duas, melhor por mais de 1 EP do v4, ou a até 1 EP com
# menos parâmetros
dec <- tab_cv |> select(modelo, restrito, campanha, criterio, ep_v4, dif_v4, parametros, admissivel) |>
  pivot_wider(names_from = campanha, values_from = c(criterio, ep_v4, dif_v4, admissivel)) |>
  mutate(adm_duas = admissivel_final & `admissivel_28/10`,
         melhor = dif_v4_final < -ep_v4_final & `dif_v4_28/10` < -`ep_v4_28/10`,
         equivalente_mais_simples = abs(dif_v4_final) <= ep_v4_final & abs(`dif_v4_28/10`) <= `ep_v4_28/10` &
           parametros < parametros[modelo == "v4" & !restrito],
         substitui = adm_duas & (melhor | equivalente_mais_simples) & !(modelo == "v4" & !restrito))
venc <- dec |> filter(substitui)
cat("ALTERNATIVAS_REGRA", if (nrow(venc)) paste("substituem o v4:", paste(venc$modelo, ifelse(venc$restrito, "(com restrições)", ""), collapse = ", ")) else "nenhum protótipo substitui o v4", "\n")

# ---------------------------------------------------------------------------------------------------------------
# Só agora os jobs pares: cada modelo ajustado em todos os ímpares, previsão dos pares; cobertura do intervalo de
# predição de 95% de um job novo (mesma fórmula de validacao_modelo.R: CR1 por job nas colunas livres).
teste <- function(md, restrito) {
  nivel <- if (is.null(md$nivel)) "config" else md$nivel; perda <- if (is.null(md$perda)) "ls" else md$perda
  tudo <- bind_rows(fin |> mutate(papel = "ajuste"), pares |> mutate(papel = "teste")) |> arrange(host, memoria, direcao, indice, bytes, k)
  bind_rows(lapply(unidades(tudo, nivel), function(g) { L0 <- L0_de(g); tr <- g$papel == "ajuste"; te <- !tr
    cel <- paste(g$memoria, g$direcao, g$bytes, g$k); w <- 1 / ave(g$us[tr], cel[tr], FUN = sd)^2
    best <- NULL; for (B0 in (if (isTRUE(md$sat)) B0S else NA)) { X <- X_unid(md, g, nivel, if (is.na(B0)) NULL else B0)
      b <- ajusta(X[tr, , drop = FALSE], g$us[tr], w, restrito, L0, perda); sq <- sum(w * (g$us[tr] - prediz(X[tr, , drop = FALSE], b, restrito, L0))^2)
      if (is.null(best) || sq < best$sq) best <- list(sq = sq, b = b, X = X) }
    X <- best$X; b <- best$b; prev <- prediz(X, b, restrito, L0)
    livre <- !(limitada(colnames(X), restrito) & abs(b) < 1e-12) & colSums(X[tr, , drop = FALSE]^2) > 0
    Xl <- X[tr, livre, drop = FALSE]; e <- g$us[tr] - prev[tr]; job <- paste(g$host[tr], g$indice[tr])
    qx <- qr(Xl * sqrt(w)); keep <- qx$pivot[seq_len(qx$rank)]; Xl <- Xl[, keep, drop = FALSE]
    pao <- chol2inv(qr.R(qr(Xl * sqrt(w)))); U <- rowsum(Xl * (w * e), job, reorder = FALSE); G <- nrow(U); n <- nrow(Xl); p <- ncol(Xl)
    V <- (G / (G - 1)) * ((n - 1) / (n - p)) * pao %*% crossprod(U) %*% pao; s2 <- sum(w * e^2) / (n - p)
    Xt <- X[te, livre, drop = FALSE][, keep, drop = FALSE]; se <- sqrt(rowSums((Xt %*% V) * Xt))
    vc <- tapply(g$us[tr], cel[tr], var)[cel[te]]; q <- qt(.975, G - 1)
    tibble(host = g$host[te], err = abs(prev[te] / g$us[te] - 1), dentro = abs(g$us[te] - prev[te]) <= q * sqrt(se^2 + s2 * vc)) })) }
TT <- pmap_l(seq_len(nrow(grade)), function(i) teste(modelos[[grade$modelo[i]]], grade$restrito[i]))
tab_teste <- grade |> mutate(teste_total = map_dbl(TT, ~ median(.x$err)), teste_nvidia = map_dbl(TT, ~ median(.x$err[!.x$host %in% amd])),
  teste_amd = map_dbl(TT, ~ median(.x$err[.x$host %in% amd])), teste_p90 = map_dbl(TT, ~ p90(.x$err)), cobertura_ip95 = map_dbl(TT, ~ mean(.x$dentro)))
teste_host <- bind_rows(lapply(seq_along(TT), function(i) TT[[i]] |> group_by(host) |> summarise(erro_mediano = median(err), .groups = "drop") |>
  mutate(modelo = grade$modelo[i], restrito = grade$restrito[i], campanha = "teste (pares)")))
v4_teste_valid <- read_csv(file.path(tab, "modelo-validacao-valores.csv"), col_types = cols(.default = "c")) |> filter(macro == "nMVErroTeste") |>
  pull(valor) |> sub(pattern = ",", replacement = ".") |> as.numeric() / 100
stopifnot(abs(tab_teste$teste_total[tab_teste$modelo == "v4" & !tab_teste$restrito] - v4_teste_valid) <= 5.1e-5)   # o valor do texto tem 2 casas
cat("ALTERNATIVAS_TESTE os pares abertos só agora; o v4 reproduz o erro de teste da validação\n")
saida <- tab_cv |> select(-ep_v4) |> left_join(tab_teste, by = c("modelo", "restrito")) |>
  left_join(dec |> select(modelo, restrito, adm_duas, substitui), by = c("modelo", "restrito")) |>
  mutate(ajuste = ifelse(restrito, "com restrições físicas no ajuste", "mínimos quadrados ponderados"), sementes = "dobras 20261205; bootstrap 20261206",
         reamostragens = BSEL) |> select(-restrito) |> relocate(modelo, ajuste, campanha, nome)
write_csv(saida, file.path(tab, "modelo-alternativas.csv"))
write_csv(bind_rows(res$final_host, res$`28/10_host`, teste_host) |> mutate(ajuste = ifelse(restrito, "com restrições", "sem restrições")) |> select(-restrito),
          file.path(tab, "modelo-alternativas-por-host.csv"))

# ---------------------------------------------------------------------------------------------------------------
# Limites dos caminhos separados por fabricante: o v4 com cada par (lp, lg); como o critério soma as medianas NVIDIA e
# AMD, escolher um par para cada fabricante é escolher o melhor de cada mediana. Ganha se repetir nas duas campanhas.
pares_lim <- expand_grid(lp = LP, lg = LG)
fab <- bind_rows(lapply(names(campanhas), function(cp) { dd <- campanhas[[cp]]; nv <- nv_de(dd)
  R <- pmap_l(seq_len(nrow(pares_lim)), function(i) avalia(list(X = function(g) X_v4(g, lp = pares_lim$lp[i], lg = pares_lim$lg[i])), dd, FALSE))
  pares_lim |> mutate(campanha = cp, nvidia = map_dbl(R, ~ median(.x$err[nv])), amd = map_dbl(R, ~ median(.x$err[!nv]))) }))
fab_esc <- fab |> pivot_longer(c(nvidia, amd), names_to = "fabricante", values_to = "erro") |> group_by(campanha, fabricante) |>
  slice_min(erro, n = 1, with_ties = FALSE) |> ungroup()
write_csv(fab, file.path(tab, "modelo-alternativas-limites-fabricante.csv"))

# ---------------------------------------------------------------------------------------------------------------
# Robustez da seleção do v4: a família de 1.152 candidatos refeita com outras sementes de dobra, com 10 dobras e com o
# critério pela média em vez da mediana; mesma regra (admissível nas duas, 1 EP com replicação, o mais simples).
fam <- expand_grid(lp = c(0, LP), lg = c(0, LG), ncl = 6:8, nos = unlist(lapply(0:4, function(m) combn(names(NOS), m, simplify = FALSE)), recursive = FALSE))
fam_md <- lapply(seq_len(nrow(fam)), function(i) list(X = function(g) X_v4(g, fam$ncl[i], unname(NOS[fam$nos[[i]]]), fam$lp[i], fam$lg[i])))
fam_par <- 8L + (fam$lp > 0) + (fam$lg > 0) + (fam$ncl - 6L) + lengths(fam$nos)
fam_nome <- paste0(ifelse(fam$lp > 0, paste0("p", fam$lp / 1024, "K "), ""), ifelse(fam$lg > 0, paste0("g", fam$lg / 2^20, "M "), ""),
                   fam$ncl, "cl nós ", map_chr(fam$nos, ~ paste(NOS[.x] / 2^20, collapse = "+")))
esc_v4 <- which(fam$lp == LPE & fam$lg == LGE & fam$ncl == 7 & map_lgl(fam$nos, ~ identical(.x, c("n16", "n64"))))
cache_fam <- list()
roda_sel <- function(semente, nd, resumo) {
  por <- lapply(names(campanhas), function(cp) { base <- if (cp == "final") fin else ant
    dd <- dobras(base, semente, nd) |> arrange(host, memoria, direcao, indice, bytes, k) |> mutate(id = row_number()); nv <- nv_de(dd)
    ch <- paste(cp, semente, nd)   # guarda só a divisão corrente (a variante pela média reutiliza a da linha anterior)
    if (is.null(cache_fam[[ch]])) { if (cp == "final") cache_fam <<- list(); cache_fam[[ch]] <<- pmap_l(fam_md, function(md) avalia(md, dd, FALSE, nd)) }
    R <- cache_fam[[ch]]
    cr <- map_dbl(R, ~ if (resumo == "mediana") crit(.x$err, nv) else (mean(.x$err[nv]) + mean(.x$err[!nv])) / 2)
    adm <- map_lgl(R, ~ .x$bandas_acima == 0 && .x$alfas_negativos == 0)
    list(cr = cr, adm = adm, R = R, dd = dd, nv = nv) })
  adm2 <- por[[1]]$adm & por[[2]]$adm
  dentro <- lapply(por, function(p) { b <- which.min(ifelse(adm2, p$cr, Inf)); W <- pesos_boot(p$dd, BSEL)
    e <- p$R[[b]]$err; cb <- if (resumo == "mediana") crit_boot(e, W, p$nv) else
      apply(W, 2, function(wj) (sum(wj[p$nv] * e[p$nv]) / sum(wj[p$nv]) + sum(wj[!p$nv] * e[!p$nv]) / sum(wj[!p$nv])) / 2)
    list(b = b, d = adm2 & p$cr <= p$cr[b] + sd(cb)) })
  c2 <- dentro[[1]]$d & dentro[[2]]$d; e <- which(c2)[order(fam_par[c2], por[[1]]$cr[c2])][1]
  tibble(semente_dobras = semente, dobras = nd, resumo_do_erro = resumo, escolhido = fam_nome[e], parametros = fam_par[e],
         escolhido_txt = paste0("$\\alpha$ em ", fam$ncl[e], " classes, ", fam_par[e], " parâmetros"),
         igual_ao_v4 = e == esc_v4, melhor_final = fam_nome[dentro[[1]]$b], melhor_28_10 = fam_nome[dentro[[2]]$b],
         admissiveis_nas_duas = sum(adm2)) }
rob <- bind_rows(roda_sel(20261205, 5, "mediana"), roda_sel(20261205, 5, "média"), roda_sel(1, 5, "mediana"), roda_sel(2, 5, "mediana"),
                 roda_sel(3, 5, "mediana"), roda_sel(20261205, 10, "mediana"))
stopifnot(rob$igual_ao_v4[1])   # a primeira linha refaz a seleção registrada e tem de dar o v4
write_csv(rob, file.path(tab, "modelo-alternativas-robustez.csv"))
cat("ALTERNATIVAS_ROBUSTEZ", sum(rob$igual_ao_v4), "de", nrow(rob), "variantes escolhem o v4\n")

# ---------------------------------------------------------------------------------------------------------------
# Baseline de célula (R-033): prever o job par pela média, pela mediana ou pela média aparada (10% de cada lado) da
# mesma célula nos jobs ímpares. Mede a previsibilidade entre jobs; não é um limite matemático (a mediana erra menos
# que a média, e outro estimador pode errar menos que os dois).
base <- bind_rows(lapply(split(bind_rows(fin |> mutate(papel = "a"), pares |> mutate(papel = "t")), ~ host + memoria + direcao, drop = TRUE), function(g) {
  cel <- paste(g$bytes, g$k); tr <- g$papel == "a"
  est <- list(media = tapply(g$us[tr], cel[tr], mean), mediana = tapply(g$us[tr], cel[tr], median),
              aparada = tapply(g$us[tr], cel[tr], mean, trim = 0.1))
  te <- !tr; bind_rows(lapply(names(est), function(n) tibble(host = g$host[te], memoria = g$memoria[te], direcao = g$direcao[te],
    estimador = n, err = abs(est[[n]][cel[te]] / g$us[te] - 1)))) }))
base_res <- base |> group_by(estimador) |> summarise(erro_mediano = median(err), nvidia = median(err[!host %in% amd]), amd = median(err[host %in% amd]),
  p90 = p90(err), .groups = "drop")
write_csv(base_res, file.path(tab, "modelo-baseline-celula.csv"))
write_csv(base |> group_by(host, memoria, direcao, estimador) |> summarise(erro_mediano = median(err), .groups = "drop"),
          file.path(tab, "modelo-baseline-celula-por-configuracao.csv"))

# ---------------------------------------------------------------------------------------------------------------
# Macros para o texto (prefixo nMA)
g1 <- function(m, r, cp, col) { x <- saida[saida$modelo == m & saida$ajuste == ifelse(r, "com restrições físicas no ajuste", "mínimos quadrados ponderados") & saida$campanha == cp, ]; x[[col]][1] }
melhor_alt <- saida |> filter(campanha == "final", modelo != "v4" | ajuste != "mínimos quadrados ponderados", adm_duas) |> slice_min(criterio, n = 1, with_ties = FALSE)
melhor_alt_ant <- saida |> filter(campanha == "28/10", modelo == melhor_alt$modelo, ajuste == melhor_alt$ajuste)
br <- setNames(base_res$erro_mediano, base_res$estimador)
tam_tex <- function(b) ifelse(b >= 2^20, paste0(b / 2^20, "~MiB"), paste0(b / 1024, "~KiB"))
fab_txt <- function(cp, fb) { x <- fab_esc[fab_esc$campanha == cp & fab_esc$fabricante == fb, ]; paste(tam_tex(x$lp), "e", tam_tex(x$lg)) }
mac <- tribble(~macro, ~valor,
  "nMAProtos", as.character(n_distinct(grade$modelo) - 1), "nMAVariantes", as.character(nrow(grade) - 1),
  "nMASubstituem", as.character(nrow(venc)),
  "nMAPUmFin", pct(g1("P1", FALSE, "final", "criterio"), 2), "nMAPUmAnt", pct(g1("P1", FALSE, "28/10", "criterio"), 2),
  "nMAPUmPar", virg(g1("P1", FALSE, "final", "parametros"), 0),
  "nMAPUmRFin", pct(g1("P1", TRUE, "final", "criterio"), 2), "nMAPUmRAnt", pct(g1("P1", TRUE, "28/10", "criterio"), 2),
  "nMAPDoisFin", pct(g1("P2", TRUE, "final", "criterio"), 2), "nMAPDoisAnt", pct(g1("P2", TRUE, "28/10", "criterio"), 2),
  "nMAPTresFin", pct(g1("P3", TRUE, "final", "criterio"), 2), "nMAPTresAnt", pct(g1("P3", TRUE, "28/10", "criterio"), 2),
  "nMAPTresPar", virg(g1("P3", TRUE, "final", "parametros"), 0),
  "nMAVQuatroFin", pct(g1("v4", FALSE, "final", "criterio"), 2), "nMAVQuatroAnt", pct(g1("v4", FALSE, "28/10", "criterio"), 2),
  "nMAVQuatroEpFin", pct(g1("v4", FALSE, "final", "ep"), 2), "nMAVQuatroEpAnt", pct(g1("v4", FALSE, "28/10", "ep"), 2),
  "nMAPSeisFin", pct(g1("P6", FALSE, "final", "criterio"), 2), "nMAPSeisAnt", pct(g1("P6", FALSE, "28/10", "criterio"), 2),
  "nMAVQuatroRFin", pct(g1("v4", TRUE, "final", "criterio"), 2), "nMAVQuatroRAnt", pct(g1("v4", TRUE, "28/10", "criterio"), 2),
  "nMAMelhorAltFin", pct(melhor_alt$criterio, 2), "nMAMelhorAltAnt", pct(melhor_alt_ant$criterio, 2),
  "nMARobustezIgual", as.character(sum(rob$igual_ao_v4)), "nMARobustezN", as.character(nrow(rob)),
  "nMABaseMedia", pct(br[["media"]], 2), "nMABaseMediana", pct(br[["mediana"]], 2), "nMABaseAparada", pct(br[["aparada"]], 2),
  "nMAFabNvFin", fab_txt("final", "nvidia"), "nMAFabNvAnt", fab_txt("28/10", "nvidia"),
  "nMAFabAmdFin", fab_txt("final", "amd"), "nMAFabAmdAnt", fab_txt("28/10", "amd"),
  "nMARobMediaEsc", rob$escolhido_txt[rob$resumo_do_erro == "média"],
  "nMAFabIgual", if (n_distinct(fab_esc$lp[fab_esc$fabricante == "amd"]) == 1 && n_distinct(fab_esc$lg[fab_esc$fabricante == "amd"]) == 1 &&
                       n_distinct(fab_esc$lp[fab_esc$fabricante == "nvidia"]) == 1 && n_distinct(fab_esc$lg[fab_esc$fabricante == "nvidia"]) == 1) "sim" else "não")
# O texto (material complementar, seção da validação do modelo) descreve este resultado; se mudar, o build para aqui
dd2 <- function(m, r, cp) g1(m, r, cp, "dif_v4"); ev <- function(cp) g1("v4", FALSE, cp, "ep")
stopifnot(nrow(venc) == 0,
  dd2("P1", TRUE, "final") > ev("final"), dd2("P1", TRUE, "28/10") > ev("28/10"),          # α contínuo: pior por mais de 1 EP
  dd2("P2", TRUE, "final") > ev("final"), dd2("P2", TRUE, "28/10") > ev("28/10"),          # saturante: pior por mais de 1 EP
  dd2("P3", TRUE, "final") < 0, dd2("P3", TRUE, "28/10") < 0, -dd2("P3", TRUE, "final") <= ev("final"),   # 1ª chamada: melhor, < 1 EP
  dd2("P6", FALSE, "final") < 0, dd2("P6", FALSE, "28/10") < 0, -dd2("P6", FALSE, "final") <= ev("final"), # perda do critério
  all(rob$igual_ao_v4[rob$resumo_do_erro == "mediana"]), !rob$igual_ao_v4[rob$resumo_do_erro == "média"],
  mac$valor[mac$macro == "nMAFabIgual"] == "não", br[["mediana"]] < br[["media"]])
write_csv(mac |> mutate(origem = "modelo-alternativas*.csv (entrega-e3/R/modelo_alternativas.R)"), file.path(tab, "modelo-alternativas-valores.csv"))
# Tabela do material complementar: cada protótipo com as restrições físicas no ajuste (admissível por construção),
# menos o P6, que muda a perda; critério de validação cruzada nas duas campanhas, diferença para o v4 (EP pareado) e,
# só como avaliação final, o erro nos jobs pares
rot <- c(v4 = "v4 (escolhido): 3 caminhos, $\\alpha$ em 7 classes, banda em 3 trechos",
  P1 = "P1: $\\alpha$ linear em $\\log_2(B/K)$", P1b = "P1b: $\\alpha$ linear por partes (4 nós)", P1m = "P1m: $\\alpha$ linear, sem caminhos",
  P2 = "P2: banda saturante, $\\alpha$ em 7 classes", P2b = "P2b: banda saturante, $\\alpha$ linear", P2m = "P2m: banda saturante, $\\alpha$ único",
  P3 = "P3: 1ª chamada e seguintes por classe", P3c = "P3c: 1ª chamada e seguintes lineares", P3d = "P3d: v4 + $\\delta\\,[K>1]$",
  P4 = "P4: $\\alpha$ comum a pinned e pageable", P4b = "P4b: $\\alpha$ comum no host", P5 = "P5: v4 + $c_K \\log_2 K$",
  P6 = "P6: v4 ajustado pelo erro relativo absoluto")
sinal <- function(x) paste0(ifelse(x >= 0, "+", "$-$"), virg(abs(100 * x), 2))
tt <- saida |> filter(ajuste == ifelse(modelo == "P6", "mínimos quadrados ponderados", "com restrições físicas no ajuste")) |>
  select(modelo, campanha, parametros, criterio, dif_v4, ep_dif_v4, teste_total) |>
  pivot_wider(names_from = campanha, values_from = c(criterio, dif_v4, ep_dif_v4)) |> mutate(o = match(modelo, names(rot))) |> arrange(o)
lin <- with(tt, sprintf("%s & %s & %s & %s & %s (%s) & %s (%s) & %s \\\\", rot[modelo], ifelse(parametros %% 1 == 0, virg(parametros, 0), virg(parametros, 2)),
  virg(100 * criterio_final, 2), virg(100 * `criterio_28/10`, 2), ifelse(modelo == "v4", "---", sinal(dif_v4_final)), ifelse(modelo == "v4", "", virg(100 * ep_dif_v4_final, 2)),
  ifelse(modelo == "v4", "---", sinal(`dif_v4_28/10`)), ifelse(modelo == "v4", "", virg(100 * `ep_dif_v4_28/10`, 2)), virg(100 * teste_total, 2)))
lin <- gsub(" \\(\\)", "", lin)
writeLines(c("% Gerado por entrega-e3/R/modelo_alternativas.R a partir de modelo-alternativas.csv. Não editar à mão.",
  "\\begin{tabular}{lrrrrrr}", "\\toprule",
  "Modelo & Parâm. & \\multicolumn{2}{c}{Validação cruzada (\\%)} & \\multicolumn{2}{c}{Diferença para o v4 (EP)} & Pares (\\%) \\\\",
  " & & final & 28/10 & final & 28/10 & \\\\", "\\midrule", lin, "\\bottomrule", "\\end{tabular}"), file.path(tab, "modelo-alternativas.tex"))
print(saida |> filter(campanha == "final") |> transmute(modelo, ajuste = substr(ajuste, 1, 3), par = round(parametros, 1),
  crit = round(100 * criterio, 2), dif = round(100 * dif_v4, 2), ep_dif = round(100 * ep_dif_v4, 2), adm_duas, teste = round(100 * teste_total, 2),
  cob = round(100 * cobertura_ip95, 1)), n = 40)
print(saida |> filter(campanha == "28/10") |> transmute(modelo, ajuste = substr(ajuste, 1, 3), crit = round(100 * criterio, 2), dif = round(100 * dif_v4, 2),
  ep_dif = round(100 * ep_dif_v4, 2), adm = admissivel), n = 40)
print(fab_esc); print(rob, width = 200); print(base_res)
cat("MODELO_ALTERNATIVAS_OK\n")
