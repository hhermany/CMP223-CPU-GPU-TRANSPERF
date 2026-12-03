# Resolução e sobrecarga do relógio do benchmark em cada host (Aula 11: monitor tem resolução e sobrecarga).
# Lê os registros de workflow/relogio-host.sbatch (um .txt por host, 3 rodadas de 200.000 pares vazios de leituras de
# std::chrono::steady_clock) e compara o custo de um par vazio com o menor tempo medido na campanha final.
# Saídas: relogio-hosts.csv (uma linha por host e rodada) e relogio-valores.csv (macros nRelogio*).
# Uso: Rscript entrega-e3/R/relogio.R <dir-relogio> <ranking-host-condicao.csv> <dir-tabelas>
suppressPackageStartupMessages({library(dplyr); library(readr); library(tidyr)})
a <- commandArgs(trailingOnly = TRUE); dr <- a[1]; rk <- read_csv(a[2], show_col_types = FALSE); tab <- a[3]
campo <- function(l, k) sub(paste0(".*\\b", k, "=([^ ]+).*"), "\\1", l)
ler <- function(f) {
  l <- readLines(f); cab <- l[grepl("^host=", l)][1]; r <- l[grepl("^rodada=", l)]
  tibble(host = campo(cab, "host"), clocksource = campo(cab, "clocksource"), rodada = as.integer(campo(r, "rodada")),
         res_ns = as.numeric(campo(r, "declared_resolution_ns")), par_min_ns = as.numeric(campo(r, "empty_pair_min_positive_ns")),
         par_med_ns = as.numeric(campo(r, "empty_pair_median_ns")), par_p99_ns = as.numeric(campo(r, "empty_pair_p99_ns")),
         negativos = as.integer(campo(r, "negative")))
}
arq <- Sys.glob(file.path(dr, "*.txt"))
d <- bind_rows(lapply(arq, function(f) ler(f) |> mutate(sonda_campanha = grepl("sonda-campanha", basename(f)))))
# Sonda das campanhas de outubro (scripts/relogio_importar_sondas.py) só vale para host sem medida de 02/12.
d <- d |> group_by(host) |> filter(!sonda_campanha | all(sonda_campanha)) |> ungroup()
stopifnot(nrow(d) > 0, all(d$negativos == 0))
write_csv(d, file.path(tab, "relogio-hosts.csv"))
h <- d |> group_by(host) |> summarise(par_med_ns = median(par_med_ns), par_p99_ns = max(par_p99_ns), res_ns = max(res_ns), .groups = "drop")
menor_us <- min(rk$media)   # menor tempo médio medido (µs) entre todas as células da campanha final
virg <- function(x, d = 0) format(round(x, d), nsmall = d, decimal.mark = ",", big.mark = ".")
o <- "relogio-*.csv (entrega-e3/R/relogio.R)"
val <- tibble(macro = c("nRelogioHosts", "nRelogioResMax", "nRelogioParMin", "nRelogioParMax", "nRelogioParPnoventaNoveMax",
                        "nRelogioFonte", "nRelogioMenorTempo", "nRelogioFracMax", "nRelogioHostsCampanha"),
              valor = c(virg(n_distinct(h$host)), virg(max(h$res_ns)), virg(min(h$par_med_ns)), virg(max(h$par_med_ns)),
                        virg(max(h$par_p99_ns)), paste(setdiff(sort(unique(d$clocksource)), "nao_registrado"), collapse = ", "), virg(menor_us, 1),
                        virg(100 * max(h$par_med_ns) / (menor_us * 1000), 1), virg(n_distinct(d$host[d$sonda_campanha]))),
              origem = o)
write_csv(val, file.path(tab, "relogio-valores.csv"))
cat("RELOGIO_OK hosts", n_distinct(h$host), "par mediano", min(h$par_med_ns), "a", max(h$par_med_ns), "ns\n")
