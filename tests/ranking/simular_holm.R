# Evidência do R-001: com 11 hosts IGUAIS, a regra de decisão de sumarios.R (Holm nos 55 pares, antes de selecionar
# pelo ranking) não pode declarar diferença em mais de 5% das condições. Compara com a regra antiga (Holm só nos 10
# pares escolhidos pelo ranking). Uso: Rscript tests/ranking/simular_holm.R [repeticoes] ; semente fixa.
set.seed(20261122); R <- as.integer(commandArgs(TRUE)[1]); if (is.na(R)) R <- 4000
J <- 10; H <- 11
um <- function() {
  x <- lapply(1:H, function(i) rnorm(J, 100, 5)); m <- sapply(x, mean); o <- order(m)
  pares <- t(combn(H, 2)); pv <- apply(pares, 1, function(p) t.test(x[[p[1]]], x[[p[2]]])$p.value)
  nova <- any(p.adjust(pv, "holm") < .05)                     # qualquer diferença declarada na condição
  pl <- sapply(o[-1], function(j) t.test(x[[j]], x[[o[1]]])$p.value)
  pn <- sapply(1:(H - 1), function(i) t.test(x[[o[i + 1]]], x[[o[i]]])$p.value)
  antiga <- any(p.adjust(pl, "holm") < .05) || any(p.adjust(pn, "holm") < .05)
  c(nova = nova, antiga = antiga)
}
r <- rowMeans(replicate(R, um()))
cat(sprintf("hosts iguais, %d condições simuladas: falso positivo Holm-55 = %.2f%%; regra antiga (Holm-10 selecionado) = %.2f%%\n",
            R, 100 * r["nova"], 100 * r["antiga"]))
cat(if (r["nova"] <= 0.05 + 2 * sqrt(.05 * .95 / R)) "SIMULACAO_HOLM_OK\n" else "SIMULACAO_HOLM_FALHOU\n")
