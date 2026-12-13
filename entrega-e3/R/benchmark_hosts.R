# Gráfico clássico de benchmark de transferência (pedido do autor, 13/12): os 11 hosts no mesmo gráfico, uma cor por
# host, vazão efetiva por tamanho, com a banda nominal do enlace PCIe de cada geração como referência ("o que o
# fabricante promete"). É a forma dos benchmarks de banda publicados (bandwidthTest e nvbandwidth da NVIDIA, OSU):
# banda × tamanho, uma curva por sistema. Uma página por memória × direção; os quatro painéis são K = 1, 4, 16 e 64.
# Regras das aulas: grandeza medida no eixo (B/T, em GB/s, a partir de zero), tamanho como categoria ordenada,
# IC95% em cada ponto, nada de razão entre tempos. 11 cores não se distinguem sozinhas: cada host tem também um
# símbolo, e o símbolo diz a geração do enlace (triângulo Gen2, quadrado Gen3, círculo Gen4); a legenda segue a ordem
# do enlace, do pior ao melhor.
# Uso: Rscript entrega-e3/R/benchmark_hosts.R <ranking-host-condicao.csv> <hardware.csv> <saida-figuras>
suppressMessages({library(readr); library(dplyr); library(ggplot2)})
source(file.path(dirname(sub("--file=", "", grep("--file=", commandArgs(FALSE), value = TRUE))), "tema.R"))
a <- commandArgs(trailingOnly = TRUE)
r <- read_csv(a[1], show_col_types = FALSE); hw <- read_csv(a[2], show_col_types = FALSE); out <- a[3]
dir.create(out, showWarnings = FALSE, recursive = TRUE)
rot <- function(b) ifelse(b >= 2^20, paste(b / 2^20, "MiB"), paste(b / 2^10, "KiB"))
num <- function(x, d = 1) formatC(x, format = "f", digits = d, decimal.mark = ",")
cap <- function(h) paste0(toupper(substr(h, 1, 1)), substr(h, 2, nchar(h)))
hw <- hw |> mutate(rotulo = sprintf("%s · %s · Gen%d ×%d", cap(host), gpu, gen, lanes))
ordem <- hw$host
# Tableau 10 + preto: cores com tons e luminâncias diferentes; a ordem segue o enlace.
cores <- setNames(c("#9C755F", "#79706E", "#B07AA1", "#76B7B2", "#FF9DA7", "#C9A227", "#59A14F", "#E15759", "#F28E2B", "#1E1E1E", "#4E79A7"),
                  hw$rotulo[match(c("beagle", "draco3", "blaise", "cidia", "hype5", "saude", "grace2", "lunaris", "poti2", "sirius", "tupi4"), hw$host)])
simbolo <- setNames(c(`2` = 17, `3` = 15, `4` = 16)[as.character(hw$gen)], hw$rotulo)
teto <- hw |> distinct(gen, lanes, link_reference_GBps) |>
  mutate(txt = sprintf("PCIe Gen%d ×%d: %s GB/s", gen, lanes, num(link_reference_GBps)))
d <- r |> inner_join(hw |> select(host, rotulo), by = "host") |>
  mutate(rotulo = factor(rotulo, levels = hw$rotulo), tamanho = factor(rot(bytes), levels = rot(sort(unique(bytes)))),
         v = bytes / (media * 1e3), v_inf = bytes / (ic_sup * 1e3), v_sup = bytes / (ic_inf * 1e3),
         painel = factor(sprintf("K = %d %s", k, ifelse(k == 1, "chamada", "chamadas")),
                         levels = sprintf("K = %d %s", c(1, 4, 16, 64), ifelse(c(1, 4, 16, 64) == 1, "chamada", "chamadas"))))
pagina <- function(m, dd) {
  x <- d |> filter(memoria == m, direcao == dd)
  ggplot(x, aes(tamanho, v, colour = rotulo, shape = rotulo, group = rotulo)) +
    geom_hline(data = teto, aes(yintercept = link_reference_GBps), linetype = "22", colour = "grey55", linewidth = .3) +
    geom_line(linewidth = .45) +
    geom_errorbar(aes(ymin = v_inf, ymax = v_sup), width = .25, linewidth = .3) +
    geom_point(size = 1.3) +
    geom_text(data = teto, aes(x = -Inf, y = link_reference_GBps, label = txt), inherit.aes = FALSE,
              hjust = -0.04, vjust = -0.35, size = 5.2 / .pt, colour = "grey35") +
    facet_wrap(~painel, ncol = 2) +
    scale_colour_manual(values = cores, name = NULL) + scale_shape_manual(values = simbolo, name = NULL) +
    scale_y_continuous(limits = c(0, 33), breaks = seq(0, 30, 5), expand = expansion(mult = c(0, .02))) +
    labs(x = "tamanho total B", y = "vazão efetiva B / tempo (GB/s)") +
    guides(colour = guide_legend(ncol = 3, byrow = TRUE), shape = guide_legend(ncol = 3, byrow = TRUE)) +
    tema_cmp223(7) +
    theme(axis.text.x = element_text(angle = 45, hjust = 1, size = 5.8), axis.text.y = element_text(size = 6),
          strip.text = element_text(size = 7, face = "bold"), legend.text = element_text(size = 5.9, margin = margin(l = 1.5)),
          legend.key.width = unit(3.5, "mm"), legend.key.height = unit(3, "mm"), legend.margin = margin(0, 0, 0, 0),
          legend.box.spacing = unit(1.5, "mm"), legend.spacing.x = unit(1, "mm"), panel.grid.minor = element_blank(), panel.spacing = unit(3, "mm"),
          plot.margin = margin(2, 4, 2, 2))
}
for (m in c("pinned", "pageable")) for (dd in c("H2D", "D2H")) {
  base <- file.path(out, sprintf("F12-benchmark-%s-%s", m, dd))
  ggsave(paste0(base, ".pdf"), pagina(m, dd), width = 5.4, height = 6.4, device = cairo_pdf)
  ggsave(paste0(base, ".png"), pagina(m, dd), width = 5.4, height = 6.4, dpi = 200)
}
cat("BENCHMARK_HOSTS_OK\n")
