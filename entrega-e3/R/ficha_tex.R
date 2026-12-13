# Tabelas da ficha em LaTeX, a partir de ficha-hosts.csv (ficha.R). Pedido do autor (13/12): a tabela antiga, com dez
# colunas em símbolos (c0, α, β, n1/2), não se lia de bate-olho. Agora são duas:
#  - ficha-hosts.tex: o que cada host entrega, com cabeçalhos em palavras (Seção de resultados);
#  - modelo-tres-parametros.tex: os parâmetros do primeiro passo do modelo (t = c0 + α·K + B/β) e o erro dele, na seção
#    do modelo, onde os símbolos já foram definidos.
# Uso: Rscript entrega-e3/R/ficha_tex.R <dir-tabelas> <hardware.csv>
invisible(Sys.setlocale("LC_CTYPE", "C.UTF-8"))
suppressMessages({library(readr); library(dplyr)})
a <- commandArgs(trailingOnly = TRUE); tab <- a[1]
hw <- read_csv(a[2], show_col_types = FALSE)
f <- read_csv(file.path(tab, "ficha-hosts.csv"), show_col_types = FALSE) |> inner_join(hw |> select(host, enlace), by = "host")
virg <- function(x, d = 1) format(round(x, d), nsmall = d, decimal.mark = ",", big.mark = ".")
cap <- function(h) paste0(toupper(substr(h, 1, 1)), substring(h, 2))
n12 <- with(f, (c0_us + alfa_us_por_chamada) * beta_GBs * 1000 / 1024)   # n1/2 = (c0 + α)·β, em KiB
lin <- with(f, sprintf("%s & %s & %s $\\pm$ %s & %s & %s $\\pm$ %s & %s \\\\", cap(host), sub("×", "$\\times$", enlace, fixed = TRUE),
  virg(lat_1KiB_us, 2), virg((lat_ic_sup - lat_ic_inf) / 2, 2), virg(vazao_256MiB_GBs, 1),
  virg(pageable_menos_pinned_256MiB_ms, 1), virg((gp_ic_sup - gp_ic_inf) / 2, 1), virg(n12, 0)))
writeLines(c("% Gerado por entrega-e3/R/ficha_tex.R a partir de ficha-hosts.csv. CPU→GPU; jobs aprovados; hosts do pior para o melhor enlace.",
  "\\begin{tabular}{@{}llrrrr@{}}", "\\toprule",
  "Host & Enlace & Uma cópia & Vazão em & Economia da pinned & Tamanho de \\\\",
  " & & de 1 KiB ($\\mu$s) & 256 MiB (GB/s) & em 256 MiB (ms) & meia vazão (KiB) \\\\ \\midrule",
  lin, "\\bottomrule", "\\end{tabular}"), file.path(tab, "ficha-hosts.tex"))
lin2 <- with(f, sprintf("%s & %s & %s & %s & %s\\%% & %s\\%% \\\\", cap(host), virg(c0_us, 1), virg(alfa_us_por_chamada, 1),
  virg(beta_GBs, 2), virg(100 * erro_rel_mediano_modelo, 1), virg(100 * erro_rel_max_modelo, 1)))
writeLines(c("% Gerado por entrega-e3/R/ficha_tex.R a partir de ficha-hosts.csv. Pinned, CPU→GPU; jobs aprovados.",
  "\\begin{tabular}{@{}lrrrrr@{}}", "\\toprule",
  "Host & Custo fixo & Custo por chamada & Banda & Erro & Erro \\\\",
  " & $c_0$ ($\\mu$s) & $\\alpha$ ($\\mu$s) & $\\beta$ (GB/s) & mediano & máximo \\\\ \\midrule",
  lin2, "\\bottomrule", "\\end{tabular}"), file.path(tab, "modelo-tres-parametros.tex"))
cat("FICHA_TEX_OK", nrow(f), "hosts\n")
