# Figuras das comparações no mesmo job (blocking, Aula 21), refeitas no padrão do benchmark (autor, 13/12: as linhas
# por direção com 11 painéis não mostravam pinned contra pageable, e só a última linha tinha o eixo x).
# Lê os contrastes já calculados por contrastes.R (diferença B − A no mesmo job, média e IC95% t entre jobs aprovados).
# Cada painel: os 11 hosts na ordem do enlace, barra = diferença média, traço = IC95%, linha vertical no zero, cor do
# host (COR_HOST, a mesma em todas as figuras), escala própria e eixo numerado em todos os painéis.
#   G1: t(pageable) − t(pinned), K = 1; colunas = direção; linhas = tamanho (a: 1 KiB a 256 KiB em µs; b: 1 MiB a 256 MiB em ms).
#   G2: t(GPU→CPU) − t(CPU→GPU), K = 1, 1 MiB a 256 MiB em ms; colunas = memória (um painel só pinned, outro só pageable).
#   G3: t(K chamadas) − t(1 chamada), pinned, CPU→GPU, 1 KiB a 256 KiB em µs; colunas = K.
# Uso: Rscript entrega-e3/R/contrastes_fig.R <dir-tabelas> <hardware.csv> <dir-figuras>
suppressMessages({library(readr); library(dplyr); library(ggplot2)})
source(file.path(dirname(sub("--file=", "", grep("--file=", commandArgs(FALSE), value = TRUE))), "tema.R"))
a <- commandArgs(trailingOnly = TRUE); tab <- a[1]; fig <- a[3]
hw <- read_csv(a[2], show_col_types = FALSE); ordem <- hw$host[order(hw$hardware_order)]
cap <- function(h) paste0(toupper(substr(h, 1, 1)), substring(h, 2))
rot <- function(b) ifelse(b >= 2^20, paste(b / 2^20, "MiB"), paste(b / 2^10, "KiB"))
num <- function(x) formatC(x, format = "fg", digits = 3, decimal.mark = ",")
tema_c <- function() tema_cmp223(7) +
  theme(panel.grid.minor = element_blank(), panel.grid.major.y = element_blank(),
        strip.text = element_text(size = 6.8, face = "bold", margin = margin(2, 2, 2, 2)),
        axis.text = element_text(size = 5.8, colour = "grey15"), axis.title = element_text(size = 7),
        plot.subtitle = element_text(size = 7, hjust = 0.5, margin = margin(0, 0, 3, 0)),
        panel.spacing.x = unit(4, "mm"), panel.spacing.y = unit(2, "mm"), plot.margin = margin(2, 6, 2, 2))
barras <- function(d, coluna, niveis_col, esc, unidade, subt, xtit, arq, alt) {
  d <- d |> mutate(host = factor(host, rev(ordem)),
                   pn = factor(paste0(rot(bytes), " · ", .data[[coluna]]),
                               levels = as.vector(outer(rot(sort(unique(bytes))), niveis_col, paste, sep = " · "))),   # uma linha por nível da coluna, um painel por tamanho
                   across(c(dif_us, ic_inf, ic_sup), ~ .x / esc))
  p <- ggplot(d, aes(dif_us, host)) +
    geom_vline(xintercept = 0, colour = "grey25", linewidth = .35) +
    geom_col(aes(fill = host), width = .72) +
    geom_errorbar(aes(xmin = ic_inf, xmax = ic_sup), width = .45, linewidth = .3, orientation = "y") +
    facet_wrap(~pn, ncol = length(unique(d$bytes)), scales = "free_x") +   # formato de página: um tamanho por coluna (autor, 13/12)
    scale_fill_manual(values = COR_HOST, guide = "none") +
    scale_y_discrete(labels = cap) +
    scale_x_continuous(n.breaks = 4, labels = num, expand = expansion(mult = .08)) +
    labs(x = sprintf("%s (%s); escala própria por painel", xtit, unidade), y = NULL) +   # sem subtítulo: a leitura está no texto
    tema_c()
  ggsave(file.path(fig, paste0(arq, ".pdf")), p, width = 7.2, height = alt, device = cairo_pdf)
  ggsave(file.path(fig, paste0(arq, ".png")), p, width = 7.2, height = alt, dpi = 200)
}
dirn <- function(x) ifelse(x == "H2D", "CPU→GPU", "GPU→CPU")
mem <- read_csv(file.path(tab, "contraste-memoria.csv"), show_col_types = FALSE) |> filter(k == 1) |> mutate(direcao = dirn(direcao))
dir <- read_csv(file.path(tab, "contraste-direcao.csv"), show_col_types = FALSE) |> filter(k == 1)
gk <- read_csv(file.path(tab, "contraste-granularidade.csv"), show_col_types = FALSE) |>
  filter(memoria == "pinned", direcao == "H2D", bytes <= 2^18) |> mutate(K = paste("K =", k))
sub_mem <- "Tempo pageable − tempo pinned, no mesmo job (K = 1). Barra à direita do zero: a pinned é mais rápida."
barras(mem |> filter(bytes <= 2^18), "direcao", c("CPU→GPU", "GPU→CPU"), 1, "µs", sub_mem, "pageable − pinned", "G1-memoria-a-pequenos", 3.6)
barras(mem |> filter(bytes >= 2^20), "direcao", c("CPU→GPU", "GPU→CPU"), 1000, "ms", sub_mem, "pageable − pinned", "G1-memoria-b-grandes", 3.6)
barras(dir |> filter(bytes >= 2^20), "memoria", c("pinned", "pageable"), 1000, "ms",
       "Tempo GPU→CPU − tempo CPU→GPU, no mesmo job (K = 1). Barra à direita do zero: CPU→GPU é mais rápida.",
       "GPU→CPU − CPU→GPU", "G2-direcao-b-grandes", 3.6)
barras(gk, "K", c("K = 4", "K = 16", "K = 64"), 1, "µs",
       "Tempo com K chamadas − tempo com 1 chamada, mesmo tamanho total, no mesmo job (pinned, CPU→GPU).",
       "K chamadas − 1 chamada", "G3-granularidade-a-pequenos", 5.0)
cat("CONTRASTES_FIG_OK\n")
