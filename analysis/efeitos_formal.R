# Efeitos B × M × D × K na campanha formal da Etapa 3 (CMP223-E3-FORMAL, N = 30, J por host).
# Entrada: condicoes.csv da análise final (média entre jobs das médias de job, IC t entre jobs).
# Uso: Rscript --vanilla analysis/efeitos_formal.R <condicoes.csv> <diretório de saída>
suppressPackageStartupMessages({library(readr); library(dplyr); library(tidyr); library(ggplot2)})
args <- commandArgs(trailingOnly = TRUE); stopifnot(length(args) == 2)
out <- args[2]; dir.create(out, showWarnings = FALSE, recursive = TRUE)
gpu <- c(beagle = "GTX 1080 Ti", saude = "GTX 1080 Ti", cidia = "RTX 2080 Ti", poti2 = "RTX 4070",
         tupi4 = "RTX 4090", grace2 = "L40S", lunaris = "RX 7900 XT", sirius = "RX 7900 XT",
         hype5 = "Tesla K80", draco3 = "Tesla K20m", blaise = "Tesla P100")
d <- read_csv(args[1], show_col_types = FALSE) |>
  mutate(half_ms = h_rel * mean_ms, kib = bytes / 1024,
         gbps = bytes / (mean_ms * 1e6), gbps_lo = bytes / ((mean_ms + half_ms) * 1e6),
         gbps_hi = bytes / (pmax(mean_ms - half_ms, 1e-12) * 1e6),
         host = factor(paste0(node, "\n", gpu[node]), levels = paste0(names(gpu), "\n", gpu)),
         memory = factor(memory, levels = c("pinned", "pageable")))
stopifnot(nrow(d) == 11 * 160, all(d$N == 30))
lab_b <- c(`1` = "1K", `16` = "16K", `256` = "256K", `4096` = "4M", `262144` = "256M")
cores <- c(pinned = "#C60000", pageable = "#555555")
tema <- theme_minimal(base_size = 11) + theme(panel.grid.minor = element_blank(), legend.position = "bottom",
                                              plot.background = element_rect(fill = "white", colour = NA))

# 1. Banda efetiva por volume (K = 1), por host, memória e direção.
b1 <- filter(d, k == 1)
p1 <- ggplot(b1, aes(kib, gbps, colour = memory, linetype = direction)) +
  geom_line(linewidth = 0.7) + geom_errorbar(aes(ymin = gbps_lo, ymax = gbps_hi), width = 0.1, linewidth = 0.3) +
  facet_wrap(~host, ncol = 4, scales = "free_y") +
  scale_x_log10(breaks = as.numeric(names(lab_b)), labels = lab_b) + scale_colour_manual(values = cores) +
  labs(x = "Volume B (escala log)", y = "Banda efetiva B / latência média (GB/s)", colour = NULL, linetype = NULL,
       title = "Banda efetiva por volume, K = 1 (campanha formal, N = 30, J por host; IC95% entre jobs)") + tema
ggsave(file.path(out, "banda-por-host-k1.png"), p1, width = 11, height = 8, dpi = 160)

# 2. Ganho do pinned: latência pageable / pinned, K = 1.
g <- d |> filter(k == 1) |> select(node, host, direction, bytes, kib, memory, mean_ms) |>
  pivot_wider(names_from = memory, values_from = mean_ms) |> mutate(ratio = pageable / pinned)
p2 <- ggplot(g, aes(kib, ratio, colour = direction)) + geom_hline(yintercept = 1, colour = "grey50") +
  geom_line(linewidth = 0.8) + geom_point(size = 1.2) + facet_wrap(~host, ncol = 4) +
  scale_x_log10(breaks = as.numeric(names(lab_b)), labels = lab_b) + scale_y_log10() +
  scale_colour_manual(values = c(H2D = "#C60000", D2H = "#1f5f8b")) +
  labs(x = "Volume B (escala log)", y = "Latência pageable / pinned (escala log)", colour = NULL,
       title = "Ganho do pinned por volume, K = 1: acima de 1, pinned é mais rápido") + tema
ggsave(file.path(out, "ganho-pinned-k1.png"), p2, width = 11, height = 8, dpi = 160)

# 3. Efeito de fracionar o mesmo B em K chamadas: latência(K) / latência(K = 1), H2D.
kk <- d |> filter(direction == "H2D") |> select(node, host, memory, bytes, kib, k, mean_ms) |>
  group_by(node, memory, bytes) |> mutate(ratio = mean_ms / mean_ms[k == 1]) |> ungroup() |> filter(k > 1)
p3 <- ggplot(kk, aes(kib, ratio, colour = factor(k), linetype = memory)) + geom_hline(yintercept = 1, colour = "grey50") +
  geom_line(linewidth = 0.7) + facet_wrap(~host, ncol = 4) +
  scale_x_log10(breaks = as.numeric(names(lab_b)), labels = lab_b) + scale_y_log10() +
  scale_colour_manual(values = c(`4` = "#f4a261", `16` = "#e76f51", `64` = "#9d0208")) +
  labs(x = "Volume B total (escala log)", y = "Latência(K) / latência(K = 1) (escala log)", colour = "K", linetype = NULL,
       title = "Custo de fracionar o mesmo volume em K chamadas, H2D") + tema
ggsave(file.path(out, "efeito-k-h2d.png"), p3, width = 11, height = 8, dpi = 160)

# 4. Tabelas: banda de saturação (256 MiB, K = 1) e cruzamento pinned/pageable.
sat <- d |> filter(bytes == 268435456, k == 1) |> transmute(node, gpu = gpu[node], memory, direction, gbps = round(gbps, 2),
                                                              h_rel = round(h_rel, 4)) |> arrange(node, direction, memory)
write_csv(sat, file.path(out, "banda-saturacao-256MiB-k1.csv"))
cross <- g |> group_by(node, direction) |> arrange(bytes) |>
  summarise(menor_B_pinned_mais_rapido_KiB = if (any(ratio > 1)) min(kib[ratio > 1]) else NA_real_,
            ganho_max_pinned = round(max(ratio), 2), B_ganho_max_KiB = kib[which.max(ratio)], .groups = "drop")
write_csv(cross, file.path(out, "pinned-vs-pageable-k1.csv"))
kmax <- kk |> group_by(node, memory, k) |> summarise(razao_max = round(max(ratio), 1), razao_256MiB = round(ratio[bytes == 268435456], 2), .groups = "drop")
write_csv(kmax, file.path(out, "efeito-k-h2d.csv"))
print(sat, n = 50); print(cross, n = 30); print(filter(kmax, k == 64), n = 30)
