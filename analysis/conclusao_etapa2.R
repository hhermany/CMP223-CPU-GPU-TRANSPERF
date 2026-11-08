# Gráficos da conclusão da Etapa 2: quando pinned ou pageable, quando dividir a cópia, quanto custa ir e voltar.
# Entrada: CSV de médias por job (analysis/extrair_celulas_jobs.py). Saída: PNG e CSV de resumo.
# Estatística: diferença pareada por job (log), média entre jobs, IC95% t com J-1 graus de liberdade,
# p por t de uma amostra, correção de Holm dentro de cada host.
# Uso: Rscript --vanilla analysis/conclusao_etapa2.R <csv de células> <diretório de saída>
suppressPackageStartupMessages({ library(readr); library(dplyr); library(tidyr); library(ggplot2) })
args <- commandArgs(trailingOnly = TRUE)
entrada <- args[1]; saida <- args[2]
dir.create(saida, showWarnings = FALSE, recursive = TRUE)

d <- read_csv(entrada, show_col_types = FALSE) %>% mutate(lt = log(mean_ms))
hosts_ord <- c("beagle", "blaise", "cidia", "draco3", "grace2", "hype5", "lunaris", "poti2", "saude", "sirius", "tupi4")
rotulo_b <- function(b) {
  vapply(b, function(x) {
    u <- c("B", "KiB", "MiB", "GiB"); v <- x; i <- 1
    while (v >= 1024 && i < 4) { v <- v / 1024; i <- i + 1 }
    paste(format(v, big.mark = ".", decimal.mark = ",", trim = TRUE, scientific = FALSE), u[i])
  }, character(1))
}
tema <- theme_minimal(base_size = 11) +
  theme(panel.grid.minor = element_blank(), plot.title = element_text(face = "bold"),
        plot.caption = element_text(colour = "grey30", size = 8.5), legend.position = "bottom")

# 1) Pageable ÷ pinned por host, direção e tamanho (K = 1)
w1 <- d %>% filter(k == 1) %>%
  select(host, job, bytes, memory, direction, lt) %>%
  pivot_wider(names_from = memory, values_from = lt) %>%
  mutate(r = pageable - pinned)
r1 <- w1 %>% group_by(host, direction, bytes) %>%
  summarise(n = n(), m = mean(r), s = sd(r), .groups = "drop") %>%
  mutate(h = qt(0.975, n - 1) * s / sqrt(n), lo = m - h, hi = m + h,
         p = 2 * pt(-abs(m / (s / sqrt(n))), n - 1),
         razao = exp(m), razao_lo = exp(lo), razao_hi = exp(hi)) %>%
  group_by(host) %>% mutate(p_holm = p.adjust(p, method = "holm")) %>% ungroup()
write_csv(r1, file.path(saida, "r1-pageable-sobre-pinned.csv"))

g1 <- ggplot(r1 %>% mutate(host = factor(host, levels = hosts_ord)),
             aes(bytes, razao, colour = host, group = host)) +
  geom_hline(yintercept = 1, colour = "black", linewidth = 0.6) +
  geom_line(linewidth = 0.5, alpha = 0.8) +
  geom_pointrange(aes(ymin = razao_lo, ymax = razao_hi), size = 0.25, linewidth = 0.4,
                  position = position_dodge(width = 0.03)) +
  scale_x_log10(breaks = sort(unique(r1$bytes)), labels = rotulo_b(sort(unique(r1$bytes)))) +
  scale_y_log10(breaks = c(0.5, 0.75, 1, 1.5, 2, 3), labels = c("0,5", "0,75", "1", "1,5", "2", "3")) +
  facet_wrap(~ factor(direction, levels = c("H2D", "D2H")), labeller = as_labeller(c(H2D = "Ida: RAM → GPU (H2D)", D2H = "Volta: GPU → RAM (D2H)"))) +
  labs(title = "Pinned ganha a partir de 64 KiB na ida e a partir de 1 KiB na volta",
       subtitle = "Acima de 1: pinned mais rápida. Um ponto por host e tamanho; barra = IC95%.",
       x = "tamanho do bloco B (K = 1)", y = "tempo pageable ÷ tempo pinned", colour = NULL,
       caption = "Diferença pareada por job (442 jobs, 11 hosts), média entre jobs, IC95% t. Campanha formal, formal-20261028.") +
  tema + theme(axis.text.x = element_text(angle = 45, hjust = 1, size = 8))
ggsave(file.path(saida, "g1-pageable-vs-pinned.png"), g1, width = 12, height = 5.8, dpi = 200, bg = "white")

# 2) Fracionamento: K = 64 ÷ K = 1, pinned, ida e volta
w2 <- d %>% filter(memory == "pinned", k %in% c(1, 64)) %>%
  select(host, job, bytes, direction, k, lt) %>%
  pivot_wider(names_from = k, values_from = lt, names_prefix = "k") %>%
  mutate(r = k64 - k1)
r2 <- w2 %>% group_by(host, direction, bytes) %>%
  summarise(n = n(), m = mean(r), s = sd(r), .groups = "drop") %>%
  mutate(h = qt(0.975, n - 1) * s / sqrt(n), razao = exp(m), razao_lo = exp(m - h), razao_hi = exp(m + h))
write_csv(r2, file.path(saida, "r2-fracionamento-k64-sobre-k1.csv"))

g2 <- ggplot(r2 %>% filter(direction == "H2D") %>% mutate(host = factor(host, levels = hosts_ord)),
             aes(bytes, razao, colour = host, group = host)) +
  geom_hline(yintercept = 1, colour = "black", linewidth = 0.6) +
  geom_hline(yintercept = 1.10, colour = "#C0392B", linetype = "dashed", linewidth = 0.6) +
  geom_line(linewidth = 0.5, alpha = 0.8) +
  geom_pointrange(aes(ymin = razao_lo, ymax = razao_hi), size = 0.25, linewidth = 0.4) +
  scale_x_log10(breaks = sort(unique(r2$bytes)), labels = rotulo_b(sort(unique(r2$bytes)))) +
  scale_y_log10(breaks = c(1, 2, 5, 10, 20, 50), labels = c("1×", "2×", "5×", "10×", "20×", "50×")) +
  labs(title = "Dividir a cópia deixa de custar a partir de 64 MiB por pedaço",
       subtitle = "Tempo com 64 partes ÷ tempo com 1 cópia (pinned, ida). Linha vermelha: +10%.",
       x = "tamanho do bloco B", y = "tempo com K = 64 ÷ tempo com K = 1", colour = NULL,
       caption = "Mesmo volume B em 64 chamadas contra 1 chamada. Média pareada por job, IC95% t.") +
  tema + theme(axis.text.x = element_text(angle = 45, hjust = 1, size = 8))
ggsave(file.path(saida, "g2-fracionamento.png"), g2, width = 10, height = 5.8, dpi = 200, bg = "white")

# 3) Custo de ida e volta com pinned, K = 1, por host
w3 <- d %>% filter(memory == "pinned", k == 1, bytes %in% c(65536, 1048576, 268435456)) %>%
  select(host, job, bytes, direction, mean_ms) %>%
  pivot_wider(names_from = direction, values_from = mean_ms) %>%
  mutate(ida_volta = H2D + D2H)
r3 <- w3 %>% group_by(host, bytes) %>%
  summarise(n = n(), m = mean(ida_volta), s = sd(ida_volta), .groups = "drop") %>%
  mutate(h = qt(0.975, n - 1) * s / sqrt(n), lo = m - h, hi = m + h)
write_csv(r3, file.path(saida, "r3-custo-ida-volta-pinned.csv"))
ordem <- r3 %>% filter(bytes == 65536) %>% arrange(m) %>% pull(host)
g3 <- ggplot(r3 %>% mutate(host = factor(host, levels = ordem),
                           tamanho = factor(rotulo_b(bytes), levels = rotulo_b(c(65536, 1048576, 268435456)))),
             aes(m, host)) +
  geom_segment(aes(x = 0.005, xend = m, y = host, yend = host), colour = "#B8C4D6", linewidth = 2.2) +
  geom_pointrange(aes(xmin = lo, xmax = hi), colour = "#2F6DB5", size = 0.35) +
  geom_text(aes(label = ifelse(m < 1, sprintf("%.3f ms", m), sprintf("%.1f ms", m))),
            hjust = -0.25, size = 3) +
  scale_x_log10(limits = c(0.005, 1500), breaks = c(0.01, 0.1, 1, 10, 100),
                labels = c("0,01 ms", "0,1 ms", "1 ms", "10 ms", "100 ms")) +
  facet_wrap(~ tamanho, nrow = 1, scales = "free_x") +
  labs(title = "Custo de ida e volta com memória pinned, por host",
       subtitle = "Ordenado pelo custo em 64 KiB. Escala logarítmica.",
       x = "tempo de ida + volta (escala log)", y = NULL,
       caption = "Soma da cópia CPU → GPU e GPU → CPU, média entre jobs, IC95% t. Sem computação e sem alocação de memória.") +
  tema
ggsave(file.path(saida, "g3-custo-ida-volta.png"), g3, width = 13, height = 5.8, dpi = 200, bg = "white")

# Resumo dos números citados no slide
resumo <- tibble(
  afirmacao = c("menor razão pageable/pinned em 256 MiB (H2D)", "maior razão pageable/pinned em 256 MiB (H2D)",
                "K64/K1 em 1 KiB (pinned, H2D), mínimo", "K64/K1 em 1 KiB (pinned, H2D), máximo"),
  valor = c(
    min(r1$razao[r1$direction == "H2D" & r1$bytes == 268435456]),
    max(r1$razao[r1$direction == "H2D" & r1$bytes == 268435456]),
    min(r2$razao[r2$direction == "H2D" & r2$bytes == 1024]),
    max(r2$razao[r2$direction == "H2D" & r2$bytes == 1024]))
)
write_csv(resumo, file.path(saida, "resumo-numeros-do-slide.csv"))
cat("gráficos e resumo gravados em", saida, "\n")
