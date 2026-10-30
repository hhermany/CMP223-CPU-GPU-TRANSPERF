# Figuras novas da Etapa 2 a partir da campanha formal (dados de analysis/figuras_etapa2_formal.py).
# Uso: Rscript --vanilla analysis/figuras_etapa2_formal.R <diretório com os CSVs e de saída>
suppressPackageStartupMessages({library(readr); library(dplyr); library(ggplot2)})
dir <- commandArgs(trailingOnly = TRUE)[1]; stopifnot(!is.na(dir))
tema <- theme_minimal(base_size = 17) + theme(panel.grid.minor = element_blank(),
  plot.background = element_rect(fill = "white", colour = NA))

# 1. Banda de saturação pinned (256 MiB, K = 1) por host, cor pela classe de enlace PCIe registrada.
e <- read_csv(file.path(dir, "enlace-banda-hosts.csv"), show_col_types = FALSE) |> filter(memory == "pinned") |>
  group_by(node, gpu, link) |> summarise(h2d = gbps[direction == "H2D"], d2h = gbps[direction == "D2H"], .groups = "drop") |>
  mutate(rotulo = paste0(node, " · ", gpu), rotulo = reorder(rotulo, h2d))
stopifnot(nrow(e) == 11)
cores <- c("Gen4 ×16" = "#C60000", "Gen3 ×16" = "#e76f51", "Gen2 ×16" = "#8d99ae", "Gen2 ×8" = "#555555", "não disponível" = "#bbbbbb")
p1 <- ggplot(e, aes(h2d, rotulo, fill = link)) + geom_col(width = 0.7) +
  geom_text(aes(label = sub(".", ",", sprintf("%.1f", h2d), fixed = TRUE)), hjust = -0.25, size = 4.6) +
  scale_fill_manual(values = cores, name = "Enlace PCIe") + scale_x_continuous(limits = c(0, 33), expand = c(0, 0)) +
  labs(x = "Banda pinned H2D, 256 MiB (GB/s)", y = NULL) +
  tema + theme(plot.margin = margin(6, 22, 6, 6), legend.position = c(0.8, 0.25), panel.grid.major.y = element_blank(), legend.background = element_rect(fill = "white", colour = NA))
ggsave(file.path(dir, "enlace-banda-hosts.png"), p1, width = 7.2, height = 4.5, dpi = 220)

# 2. Dois tipos de variabilidade: pico raro dentro do job × alocação inteira diferente.
pk <- read_csv(file.path(dir, "variabilidade-pico.csv"), show_col_types = FALSE) |>
  transmute(painel = "A. Pico dentro do job (Hype5, 16 KiB pinned D2H)", x = repeticao, y = relativa)
lu <- read_csv(file.path(dir, "variabilidade-lunaris.csv"), show_col_types = FALSE) |>
  transmute(painel = "B. Job inteiro diferente (Lunaris, 256 KiB pageable D2H)", x = ordem, y = relativa)
v <- bind_rows(pk, lu) |> group_by(painel) |> mutate(destaque = y == max(y)) |> ungroup()
p2 <- ggplot(v, aes(x, y)) + geom_hline(yintercept = 1, colour = "grey60") +
  geom_point(aes(colour = destaque), size = 2.6) + scale_colour_manual(values = c(`FALSE` = "#555555", `TRUE` = "#C60000"), guide = "none") +
  facet_wrap(~painel, ncol = 1, scales = "free_x") + scale_y_log10(breaks = c(0.5, 1, 2, 5, 10, 20)) +
  labs(x = "A: repetição · B: job, em ordem de execução", y = "relativo à mediana") +
  tema + theme(strip.text = element_text(hjust = 0, size = 15))
ggsave(file.path(dir, "variabilidade-dois-tipos.png"), p2, width = 7.2, height = 4.5, dpi = 220)
