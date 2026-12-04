# Ficha de cada host (feedback da E2: "caracterização de cada host"). Tudo de CPU→GPU (H2D), jobs aprovados.
#  - latência: tempo de 1 KiB, pinned, 1 chamada (média dos jobs, IC95%)
#  - vazão: 256 MiB / tempo, pinned, 1 chamada (GB/s)
#  - modelo linear de custo (Aula 23+): t = c0 + α·K + B/β, ajustado por mínimos quadrados ponderados
#    (peso 1/t², isto é, erro relativo) às médias de job de todas as 40 condições pinned/H2D de cada host;
#    reproduz α e β de manuscript/etapa3-formal/modelos/modelo-alfa-beta.csv (mesmo ajuste)
#  - pinned × pageable em 256 MiB por blocking (Aula 21): diferença dentro do mesmo job, IC95% t
# Uso: Rscript entrega-e3/R/ficha.R <dir-verificacao> <hardware.csv> <dir-tabelas> <dir-figuras>
suppressMessages({library(readr); library(dplyr); library(tidyr)})
a <- commandArgs(trailingOnly = TRUE); ver <- a[1]; ordem_hw <- read_csv(a[2], show_col_types = FALSE)$host; tab <- a[3]
ok <- read_csv(file.path(ver, "verificacao-jobs.csv"), show_col_types = FALSE) |> filter(!reprovado) |> select(host, indice)
pj <- read_csv(file.path(ver, "verificacao-amostras.csv.gz"), show_col_types = FALSE) |>
  semi_join(ok, by = c("host", "indice")) |> filter(direcao == "H2D") |>
  group_by(host, indice, memoria, bytes, k) |> summarise(us = mean(ms) * 1000, .groups = "drop")
ic <- function(x) { m <- mean(x); h <- qt(.975, length(x) - 1) * sd(x) / sqrt(length(x)); c(m, m - h, m + h) }
virg <- function(x, d = 1) format(round(x, d), nsmall = d, decimal.mark = ",", big.mark = ".")
ficha <- lapply(ordem_hw, function(h) {
  d <- pj |> filter(host == h)
  lat <- ic(d$us[d$memoria == "pinned" & d$bytes == 1024 & d$k == 1])
  t256 <- mean(d$us[d$memoria == "pinned" & d$bytes == 268435456 & d$k == 1])
  m <- d |> filter(memoria == "pinned") |> group_by(bytes, k) |> summarise(us = mean(us), .groups = "drop")
  fit <- lm(us ~ k + bytes, data = m, weights = 1 / us^2)
  cf <- coef(fit); er <- abs(fitted(fit) - m$us) / m$us
  bl <- d |> filter(bytes == 268435456, k == 1) |> select(indice, memoria, us) |>
    pivot_wider(names_from = memoria, values_from = us) |> mutate(dif = pageable - pinned)
  g <- ic(bl$dif / 1000)
  tibble(host = h, J = n_distinct(d$indice),
         lat_1KiB_us = lat[1], lat_ic_inf = lat[2], lat_ic_sup = lat[3],
         vazao_256MiB_GBs = 268435456 / t256 / 1000,
         c0_us = cf[["(Intercept)"]], alfa_us_por_chamada = cf[["k"]], beta_GBs = 1 / cf[["bytes"]] / 1000,
         erro_rel_mediano_modelo = median(er), erro_rel_max_modelo = max(er),
         pageable_menos_pinned_256MiB_ms = g[1], gp_ic_inf = g[2], gp_ic_sup = g[3])
}) |> bind_rows()
write_csv(ficha, file.path(tab, "ficha-hosts.csv"))
lin <- with(ficha, sprintf("%s & %s [%s; %s] & %s & %s & %s & %s & %s\\%% & %s\\%% & %s [%s; %s] \\\\",
  host, virg(lat_1KiB_us, 2), virg(lat_ic_inf, 2), virg(lat_ic_sup, 2), virg(vazao_256MiB_GBs, 2),
  virg(c0_us, 1), virg(alfa_us_por_chamada, 1), virg(beta_GBs, 2), virg(100 * erro_rel_mediano_modelo, 1), virg(100 * erro_rel_max_modelo, 1),
  virg(pageable_menos_pinned_256MiB_ms, 2), virg(gp_ic_inf, 2), virg(gp_ic_sup, 2)))
writeLines(c("% Gerado por entrega-e3/R/ficha.R. CPU→GPU; jobs aprovados; hosts do pior para o melhor enlace.",
  "\\begin{tabular}{@{}lrrrrrrrr@{}}", "\\toprule",
  "Host & 1 KiB ($\\mu$s, IC95\\%) & Vazão 256 MiB (GB/s) & $c_0$ ($\\mu$s) & $\\alpha$ ($\\mu$s/chamada) & $\\beta$ (GB/s) & Erro mediano & Erro máx. & Pageable$-$pinned 256 MiB (ms, IC95\\%) \\\\ \\midrule",
  lin, "\\bottomrule", "\\end{tabular}"), file.path(tab, "ficha-hosts.tex"))
print(as.data.frame(ficha |> mutate(across(where(is.numeric), ~ round(.x, 3)))))
