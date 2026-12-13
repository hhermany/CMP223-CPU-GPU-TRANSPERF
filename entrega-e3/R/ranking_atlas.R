# Ranking dos 11 hosts em todos os tamanhos, no estilo dos benchmarks publicados (barras horizontais ordenadas, valor
# escrito na barra, um destaque), com as técnicas das aulas (pedido do autor, 12/12: "rank benchmark" de cada host em
# cada memória, direção e K, no lugar da figura de três tamanhos).
#  - Aula 19 (Jain, cap. 10): barras para categorias, do melhor para o pior; eixo a partir de zero; rótulo direto; cor só
#    com significado. Aqui a cor marca o resultado estatístico (1º grupo), não o host: o nome do host está no eixo, e
#    11 cores não se distinguem (nem para quem tem daltonismo).
#  - Aulas 20 a 22: média das médias de job com IC95% t; cada job como ponto (anotação de 18/11); 1º grupo pelo teste de
#    Welch nas médias de job com Holm nos 55 pares (coluna primeiro_grupo de sumarios.R).
#  - Diferença para o líder em µs ou ms, nunca razão.
# Saídas: F11-ranking-<memória>-<direção>-K1.pdf (as quatro páginas do relatório, K = 1) e A11-ranking-K-maior.pdf
# (complementar: K = 4, 16 e 64, uma página por memória × direção × K).
# Uso: Rscript entrega-e3/R/ranking_atlas.R <ranking-host-condicao.csv> <medias-por-job.csv> <saida-figuras>
suppressMessages({library(readr); library(dplyr); library(ggplot2)})
source(file.path(dirname(sub("--file=", "", grep("--file=", commandArgs(FALSE), value = TRUE))), "tema.R"))
a <- commandArgs(trailingOnly = TRUE)
r <- read_csv(a[1], show_col_types = FALSE); pj <- read_csv(a[2], show_col_types = FALSE); out <- a[3]
dir.create(out, showWarnings = FALSE, recursive = TRUE)
nm <- c(beagle = "Beagle", draco3 = "Draco3", blaise = "Blaise", cidia = "Cidia", hype5 = "Hype5", saude = "Saude",
        grace2 = "Grace2", lunaris = "Lunaris", poti2 = "Poti2", sirius = "Sirius", tupi4 = "Tupi4")
rot <- function(b) ifelse(b >= 2^20, paste(b / 2^20, "MiB"), paste(b / 2^10, "KiB"))
num <- function(x, d) formatC(x, format = "f", digits = d, decimal.mark = ",", big.mark = ".")
fmt_t <- function(us) vapply(us, function(u) if (u >= 1000) paste(num(u / 1000, if (u >= 1e5) 1 else 2), "ms")
                             else paste(num(u, if (u >= 100) 0 else 1), "µs"), "")
eixo_t <- function(x) sapply(x, function(v) if (is.na(v)) NA else if (v == 0) "0" else if (v >= 1000)
  paste(formatC(v / 1000, format = "fg", decimal.mark = ","), "ms") else paste(formatC(v, format = "fg", decimal.mark = ","), "µs"))
G1 <- "1º grupo: o líder e os hosts sem diferença detectada para ele"
cores <- c(COR_AZUL, "grey72"); names(cores) <- c(G1, "demais")

pagina <- function(m, dd, kk) {
  d <- r |> filter(memoria == m, direcao == dd, k == kk) |> group_by(bytes) |>
    mutate(dif = media - min(media), y = factor(paste(host, bytes), levels = paste(host, bytes)[order(-rank)]),
           txt = ifelse(rank == 1, paste0(fmt_t(media), "  (1º)"), paste0(fmt_t(media), "  (+", fmt_t(dif), ")")),
           grupo = factor(ifelse(primeiro_grupo, G1, "demais"), levels = names(cores))) |> ungroup() |>
    mutate(painel = factor(paste("B =", rot(bytes)), levels = paste("B =", rot(sort(unique(bytes))))))
  j <- pj |> filter(memoria == m, direcao == dd, k == kk, !reprovado) |>
    inner_join(d |> select(host, bytes, y, painel), by = c("host", "bytes"))
  # O texto começa depois do IC e do job mais lento do host, para não cobrir os pontos.
  d <- d |> left_join(j |> group_by(host, bytes) |> summarise(jmax = max(media_job), .groups = "drop"), by = c("host", "bytes")) |>
    mutate(xlab = pmax(ic_sup, coalesce(jmax, ic_sup)))
  ggplot(d, aes(media, y)) +
    geom_col(aes(fill = grupo), width = .72) +
    geom_point(data = j, aes(media_job, y), position = position_jitter(height = .16, width = 0, seed = 1),
               size = .25, colour = "grey15", alpha = .55) +
    geom_errorbar(aes(xmin = ic_inf, xmax = ic_sup), width = .4, linewidth = .3, orientation = "y") +
    geom_text(aes(x = xlab, label = txt), hjust = -0.06, size = 5.6 / .pt, colour = "grey10") +
    facet_wrap(~painel, scales = "free", ncol = 2, dir = "v") +
    scale_y_discrete(labels = function(x) unname(nm[sub(" [0-9]+$", "", x)])) +
    scale_x_continuous(limits = c(0, NA), expand = expansion(mult = c(0, 1.05)), n.breaks = 3, labels = eixo_t) +
    scale_fill_manual(values = cores, drop = FALSE) +
    labs(x = "tempo médio de uma transferência (cada painel com a sua escala, a partir de zero)", y = NULL, fill = NULL) +
    tema_cmp223(7) +
    theme(panel.grid.major.y = element_blank(), panel.grid.minor = element_blank(),
          axis.text.y = element_text(size = 6.3, colour = "grey10"), axis.text.x = element_text(size = 5.8),
          strip.text = element_text(size = 7, face = "bold"), axis.title.x = element_text(size = 7),
          legend.text = element_text(size = 7), legend.key.size = unit(3, "mm"), legend.margin = margin(0, 0, 0, 0),
          legend.box.spacing = unit(1.5, "mm"), panel.spacing.x = unit(3, "mm"), panel.spacing.y = unit(2, "mm"),
          plot.margin = margin(2, 4, 2, 2))
}
dirs <- c(H2D = "H2D", D2H = "D2H")
for (m in c("pinned", "pageable")) for (dd in dirs) {
  base <- file.path(out, sprintf("F11-ranking-%s-%s-K1", m, dd))
  ggsave(paste0(base, ".pdf"), pagina(m, dd, 1), width = 5.4, height = 7.6, device = cairo_pdf)
  ggsave(paste0(base, ".png"), pagina(m, dd, 1), width = 5.4, height = 7.6, dpi = 200)
}
cairo_pdf(file.path(out, "A11-ranking-K-maior.pdf"), width = 5.4, height = 7.6, onefile = TRUE)
for (kk in c(4, 16, 64)) for (m in c("pinned", "pageable")) for (dd in dirs) print(pagina(m, dd, kk))
invisible(dev.off())
cat("RANKING_ATLAS_OK", nrow(r), "combinações\n")
