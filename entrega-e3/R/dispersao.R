# Item 2 (Aula 20): toda medida de tendência central vem com uma medida de variabilidade.
# Para cada host × condição (jobs aprovados): média e IC95% (entre jobs), mediana, quartis, SIQR e COV.
#   - COV das medidas = desvio padrão / média de todas as repetições (variabilidade de uma cópia).
#   - COV entre jobs  = desvio padrão das médias de job / média (variabilidade de um job para outro).
#   - SIQR = (Q3 − Q1) / 2, a dispersão que acompanha a mediana (Aula 20).
# Quantis pelo tipo 7 do R (quantile padrão), o mesmo da aula.
# Uso: Rscript entrega-e3/R/dispersao.R <dir-verificacao> <hardware.csv> <dir-tabelas>
suppressMessages({library(readr); library(dplyr); library(tidyr)})
a <- commandArgs(trailingOnly = TRUE); ver <- a[1]; ordem_hw <- read_csv(a[2], show_col_types = FALSE)$host; tab <- a[3]
jobs <- read_csv(file.path(ver, "verificacao-jobs.csv"), show_col_types = FALSE) |> filter(!reprovado) |> select(host, indice)
am <- read_csv(file.path(ver, "verificacao-amostras.csv.gz"), show_col_types = FALSE) |>
  semi_join(jobs, by = c("host", "indice")) |> mutate(us = ms * 1000)
chave <- c("host", "memoria", "bytes", "direcao", "k")
bruto <- am |> group_by(across(all_of(chave))) |>
  summarise(n_medidas = n(), media_medidas = mean(us), dp_medidas = sd(us),
            q1 = unname(quantile(us, .25)), mediana = median(us), q3 = unname(quantile(us, .75)),
            p05 = unname(quantile(us, .05)), p95 = unname(quantile(us, .95)), .groups = "drop") |>
  mutate(siqr = (q3 - q1) / 2, cov_medidas = dp_medidas / media_medidas)
entre <- am |> group_by(across(all_of(c(chave, "indice")))) |> summarise(m = mean(us), .groups = "drop") |>
  group_by(across(all_of(chave))) |>
  summarise(J = n(), media = mean(m), dp_jobs = sd(m), semi_ic = qt(.975, J - 1) * dp_jobs / sqrt(J), .groups = "drop") |>
  mutate(cov_jobs = dp_jobs / media)
d <- entre |> left_join(bruto, by = chave) |> mutate(host = factor(host, levels = ordem_hw)) |>
  arrange(memoria, direcao, k, bytes, host)
write_csv(d, file.path(tab, "dispersao-host-condicao.csv"))

# Resumo por host (todas as 160 condições): faixa do COV das medidas e do COV entre jobs.
rh <- d |> group_by(host) |>
  summarise(cov_medidas_mediano = median(cov_medidas), cov_medidas_max = max(cov_medidas),
            cov_jobs_mediano = median(cov_jobs), cov_jobs_max = max(cov_jobs), .groups = "drop")
write_csv(rh, file.path(tab, "dispersao-por-host.csv"))

# Tabela do relatório: recorte central (pinned, CPU→GPU, 1 chamada), 1 KiB (µs) e 256 MiB (ms).
v <- function(x, dig) formatC(x, format = "f", digits = dig, decimal.mark = ",")
c1 <- d |> filter(memoria == "pinned", direcao == "H2D", k == 1, bytes == 1024)
c2 <- d |> filter(memoria == "pinned", direcao == "H2D", k == 1, bytes == 268435456) |>
  mutate(across(c(media, semi_ic, mediana, siqr), ~ .x / 1000))
lin <- c1 |> select(host, media, semi_ic, mediana, siqr, cov_medidas) |>
  inner_join(c2 |> select(host, media, semi_ic, mediana, siqr, cov_medidas), by = "host", suffix = c("_1k", "_256")) |>
  arrange(host)
tex <- sprintf("%s & %s $\\pm$ %s & %s & %s & %s & %s $\\pm$ %s & %s & %s & %s \\\\",
  lin$host, v(lin$media_1k, 2), v(lin$semi_ic_1k, 2), v(lin$mediana_1k, 2), v(lin$siqr_1k, 2), v(100 * lin$cov_medidas_1k, 1),
  v(lin$media_256, 2), v(lin$semi_ic_256, 3), v(lin$mediana_256, 2), v(lin$siqr_256, 3), v(100 * lin$cov_medidas_256, 1))
writeLines(c("% Gerado por entrega-e3/R/dispersao.R. Recorte central: pinned, CPU->GPU, 1 chamada; jobs aprovados.",
  "% Média ± semi-amplitude do IC95% (t, J-1 gl, entre médias de job); mediana e SIQR das medidas; COV das medidas.",
  "\\begin{tabular}{l rrrr rrrr}", "\\toprule",
  " & \\multicolumn{4}{c}{1 KiB ($\\mu$s)} & \\multicolumn{4}{c}{256 MiB (ms)} \\\\",
  "\\cmidrule(lr){2-5}\\cmidrule(lr){6-9}",
  "Host & Média $\\pm$ IC & Mediana & SIQR & COV (\\%) & Média $\\pm$ IC & Mediana & SIQR & COV (\\%) \\\\ \\midrule",
  tex, "\\bottomrule", "\\end{tabular}"), file.path(tab, "tabela-dispersao.tex"))
write_csv(lin, file.path(tab, "tabela-dispersao.csv"))
print(rh, n = 20); print(lin, width = 200)
