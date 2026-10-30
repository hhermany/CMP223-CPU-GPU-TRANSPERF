# Figura do slide "resultado principal" com a campanha formal: banda H2D/K=1 da Cidia por volume e memória.
# Entrada: condicoes.csv da análise final da campanha formal (média entre jobs das médias de job, J = 41, N = 30,
# IC95% t entre jobs, semi-amplitude relativa h_rel). Mesmo layout de analysis/figura_slide_banda.R.
# Uso: Rscript --vanilla analysis/figura_slide_banda_formal.R <condicoes.csv> <saida.png> <dados.csv>
suppressPackageStartupMessages({library(readr); library(dplyr); library(ggplot2)})
args <- commandArgs(trailingOnly = TRUE)
stopifnot(length(args) == 3)
d <- read_csv(args[1], show_col_types = FALSE) |>
  filter(node == "cidia", direction == "H2D", k == 1) |>
  mutate(kib = bytes / 1024, memory = factor(memory, levels = c("pinned", "pageable")),
         half_ms = h_rel * mean_ms, bandwidth_from_mean_GBps = bytes / (mean_ms * 1e6),
         bw_lower95_GBps = bytes / ((mean_ms + half_ms) * 1e6), bw_upper95_GBps = bytes / ((mean_ms - half_ms) * 1e6))
stopifnot(nrow(d) == 20, all(d$J == 41), all(d$N == 30))
write_csv(select(d, node, bytes, memory, direction, k, J, N, mean_ms,
                 bandwidth_from_mean_GBps, bw_lower95_GBps, bw_upper95_GBps), args[3])
lab_b <- c(`1` = "1 KiB", `16` = "16 KiB", `256` = "256 KiB", `4096` = "4 MiB", `262144` = "256 MiB")
cores <- c(pinned = "#C60000", pageable = "#555555")
fim <- filter(d, bytes == max(bytes))
p <- ggplot(d, aes(kib, bandwidth_from_mean_GBps, colour = memory, shape = memory)) +
  annotate("rect", xmin = 0.8, xmax = 32, ymin = -Inf, ymax = Inf, fill = "#000000", alpha = 0.05) +
  annotate("text", x = 5, y = 8.1, label = "pinned um pouco\nmais lento", size = 4.6, colour = "#555555", lineheight = 0.9) +
  geom_line(linewidth = 1.3) + geom_point(size = 3) +
  geom_errorbar(aes(ymin = bw_lower95_GBps, ymax = bw_upper95_GBps), width = 0.08, linewidth = 0.6) +
  geom_text(data = fim, aes(label = sub(".", ",", sprintf("%.1f GB/s", bandwidth_from_mean_GBps), fixed = TRUE)),
            hjust = 0.85, vjust = -1.1, size = 5, fontface = "bold", show.legend = FALSE) +
  scale_x_log10(breaks = as.numeric(names(lab_b)), labels = lab_b) +
  scale_y_continuous(limits = c(0, 8.8), breaks = 0:8, expand = expansion(mult = c(0, 0))) +
  scale_colour_manual(values = cores, name = NULL) + scale_shape_manual(values = c(pinned = 17, pageable = 16), name = NULL) +
  labs(x = "Volume transferido B (escala log)", y = "Banda efetiva H2D (GB/s)") +
  theme_minimal(base_size = 17) +
  theme(legend.position = c(0.13, 0.62), legend.text = element_text(size = 17),
        panel.grid.minor = element_blank(), panel.grid.major.x = element_blank(),
        plot.background = element_rect(fill = "white", colour = NA),
        plot.margin = margin(8, 18, 6, 6))
ggsave(args[2], p, width = 7.2, height = 4.5, dpi = 220)
