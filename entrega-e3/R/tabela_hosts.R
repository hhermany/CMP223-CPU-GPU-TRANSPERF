# Tabela dos 11 hosts do PCAD, do pior para o melhor enlace (anotações da aula: "tabela comparando hw, lanes,
# gerações, fatores controlados e observados, em ordem crescente do pior hw para o melhor").
# Uso: Rscript entrega-e3/R/tabela_hosts.R <hardware.csv> <saida-tabelas>
suppressMessages({library(readr); library(dplyr)})
a <- commandArgs(trailingOnly = TRUE); hw <- read_csv(a[1], show_col_types = FALSE); out <- a[2]
rk <- read_csv(file.path(out, "ranking-host-condicao.csv"), show_col_types = FALSE)
prec <- read_csv(file.path(out, "precisao-por-host.csv"), show_col_types = FALSE)
lid <- rk |> filter(rank == 1) |> count(host, name = "vezes_mais_rapido")
t <- hw |> select(any_of(c("host", "gpu", "cpu", "runtime", "gen", "lanes", "link_reference_GBps"))) |>
  left_join(prec |> select(host, J_aprovados, na_meta), by = "host") |>
  left_join(lid, by = "host") |> mutate(vezes_mais_rapido = coalesce(vezes_mais_rapido, 0L))
write_csv(t, file.path(out, "tabela-hosts.csv"))
esc <- function(x) gsub("([&%_#])", "\\\\\\1", as.character(x))
cols <- names(t)
linhas <- apply(t, 1, function(l) paste(esc(l), collapse = " & "))
tex <- c("\\begin{tabular}{" , paste(rep("l", length(cols)), collapse = ""), "}", "\\toprule",
         paste(esc(cols), collapse = " & "), "\\\\ \\midrule", paste0(linhas, " \\\\"), "\\bottomrule", "\\end{tabular}")
writeLines(c(paste0(tex[1], tex[2], tex[3]), tex[-(1:3)]), file.path(out, "tabela-hosts.tex"))
print(t, width = 200)
