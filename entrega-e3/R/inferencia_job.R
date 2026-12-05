# Inferência com dependência dentro do job (achado R-022 da revisão de 04/12/2026).
#
# As linhas dos modelos são médias de job por condição: as 160 condições de um mesmo job dividem o estado do nó naquele
# horário, e os resíduos delas são correlacionados (no Sirius, r = 0,84 entre condições do mesmo job). Tratar essas
# linhas como independentes encolhe os erros-padrão. A unidade independente é o job (Aula 22: réplica = job), então:
#  - erros-padrão e IC dos coeficientes: estimador sanduíche robusto agrupado por job (CR1; Liang e Zeger, 1986;
#    Cameron e Miller, 2015), com t de G − 1 graus de liberdade (G = número de jobs);
#  - testes entre modelos aninhados: teste de Wald com a mesma matriz robusta, F com (q, G − 1) graus de liberdade;
#  - quantidades sem fórmula simples (frações da variação, mediana do erro): bootstrap que reamostra jobs inteiros
#    dentro de cada host, mantendo a dependência entre as condições do job.
# Sem pacotes além do R base, para rodar no pack Guix do projeto.

vcov_job <- function(m, job) {
  pao <- summary(m)$cov.unscaled                     # (X'WX)^-1 pela decomposição QR do próprio ajuste (estável)
  X <- model.matrix(m)[, colnames(pao), drop = FALSE]
  w <- weights(m); if (is.null(w)) w <- rep(1, nrow(X))
  e <- residuals(m)
  U <- rowsum(X * (w * e), job, reorder = FALSE)   # soma dos escores de cada job
  G <- nrow(U); n <- nrow(X); p <- ncol(X)
  (G / (G - 1)) * ((n - 1) / (n - p)) * pao %*% crossprod(U) %*% pao
}

ic_job <- function(m, job, nivel = 0.95) {
  b <- coef(m)[!is.na(coef(m))]; V <- vcov_job(m, job); G <- length(unique(job))
  se <- sqrt(diag(V)); q <- qt(1 - (1 - nivel) / 2, G - 1)
  data.frame(termo = names(b), est = unname(b), se = unname(se), inf = unname(b - q * se), sup = unname(b + q * se), G = G)
}

# Teste de Wald da restrição R·b = 0 (R com nomes de colunas iguais aos coeficientes)
wald_job <- function(m, job, R) {
  b <- coef(m)[!is.na(coef(m))]; V <- vcov_job(m, job); R <- R[, names(b), drop = FALSE]
  r <- R %*% b; M <- R %*% V %*% t(R); D <- 1 / sqrt(diag(M))   # escala as linhas: coeficientes em µs e em µs/byte
  W <- tryCatch(drop(t(D * r) %*% solve(D * t(D * M), D * r)), error = function(e) NA_real_)   # NA: poucos jobs para q restrições
  q <- nrow(R); G <- length(unique(job))
  Fst <- W / q
  c(F = Fst, gl_num = q, gl_den = G - 1, p = pf(Fst, q, G - 1, lower.tail = FALSE))
}

# Restrição "estes coeficientes valem zero" (modelo menor = modelo maior sem essas colunas)
restricao_zero <- function(m, nomes) {
  b <- names(coef(m))[!is.na(coef(m))]
  R <- matrix(0, length(nomes), length(b), dimnames = list(nomes, b)); R[cbind(nomes, nomes)] <- 1; R
}

# Restrição "estes pares de coeficientes são iguais" (lista de pares c(a, b))
restricao_iguais <- function(m, pares) {
  b <- names(coef(m))[!is.na(coef(m))]
  R <- matrix(0, length(pares), length(b), dimnames = list(NULL, b))
  for (i in seq_along(pares)) { R[i, pares[[i]][1]] <- 1; R[i, pares[[i]][2]] <- -1 }
  R
}

# Reamostra jobs inteiros, com reposição, dentro de cada host; devolve os dados com um identificador novo por cópia
reamostra_jobs <- function(d, por = "host") {
  jobs <- unique(d[, c(por, "indice")])
  sorteio <- do.call(rbind, lapply(split(jobs, jobs[[por]]), function(j) {
    s <- j[sample.int(nrow(j), nrow(j), replace = TRUE), , drop = FALSE]; s$copia <- seq_len(nrow(s)); s }))
  out <- merge(sorteio, d, by = c(por, "indice"))
  out$indice_original <- out$indice; out$indice <- out$copia; out$copia <- NULL
  out
}
