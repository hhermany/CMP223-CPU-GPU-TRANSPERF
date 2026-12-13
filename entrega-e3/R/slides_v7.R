# Figuras do deck v7 (autor, 13/12): o deck usa as MESMAS figuras do relatório, recortadas para o slide, com a mesma
# linguagem visual (mesmo tema, mesmas cores de host, ordem do enlace, zero no eixo, IC95%, 1º grupo em barra cheia),
# em letra de slide (FONTE_SLIDE pt no tamanho exato em que a figura entra no slide).
#  V4: benchmark por tamanho, recorte de B1 (1 KiB e 256 MiB; pinned, CPU→GPU, K = 1).
#  V5: benchmark por enlace, recorte de B2 (Gen3 ×16 e Gen4 ×16; pinned, CPU→GPU, K = 1), com a banda nominal.
#  V6: recorte de F13 (vazão de cada job pela data) nos cinco hosts Gen4 ×16.
#  V7: pageable − pinned no mesmo job (contraste-memoria.csv), 4 KiB e 256 MiB, CPU→GPU, K = 1.
# Uso: Rscript entrega-e3/R/slides_v7.R <dir-tabelas> <hardware.csv> <dir-figuras>
suppressMessages({library(readr); library(dplyr); library(ggplot2)})
source(file.path(dirname(sub("--file=", "", grep("--file=", commandArgs(FALSE), value = TRUE))), "tema.R"))
a <- commandArgs(trailingOnly = TRUE); tab <- a[1]; fig <- a[3]
hw <- read_csv(a[2], show_col_types = FALSE); ordem <- hw$host[order(hw$hardware_order)]
r <- read_csv(file.path(tab, "ranking-host-condicao.csv"), show_col_types = FALSE)
pj <- read_csv(file.path(tab, "medias-por-job.csv"), show_col_types = FALSE) |> filter(!reprovado)
cap <- function(h) paste0(toupper(substr(h, 1, 1)), substring(h, 2))
nomes <- setNames(cap(ordem), ordem)
num <- function(x, d = 1) formatC(x, format = "f", digits = d, decimal.mark = ",")
rot <- function(b) ifelse(b >= 2^20, paste(b / 2^20, "MiB"), paste(b / 2^10, "KiB"))
f <- 20   # menor letra = f − 2 = 18 pt, a regra do corpo dos slides
tema_v <- function() theme_bw(base_size = f) +
  theme(text = element_text(size = f), axis.text = element_text(size = f - 2, colour = "grey15"), strip.text = element_text(size = f, face = "bold"),
        legend.text = element_text(size = f - 2), panel.grid.minor = element_blank(), legend.position = "top",
        plot.margin = margin(4, 12, 4, 4))
salva <- function(p, nome, w, h) {
  ggsave(file.path(fig, paste0(nome, ".png")), p, width = w, height = h, dpi = 200)
  writeLines(sprintf('{"largura_in": %s, "altura_in": %s, "menor_fonte_pt": %s}', w, h, f - 2), file.path(fig, paste0(nome, ".fonte.json")))
}

# V4 --------------------------------------------------------------------------------------------------------------------
x <- r |> filter(memoria == "pinned", direcao == "H2D", k == 1, bytes %in% c(1024, 2^28)) |>
  mutate(us = ifelse(bytes >= 2^20, media / 1000, media), inf = ifelse(bytes >= 2^20, ic_inf / 1000, ic_inf),
         sup = ifelse(bytes >= 2^20, ic_sup / 1000, ic_sup), host = factor(host, rev(ordem)),
         painel = factor(ifelse(bytes == 1024, "1 KiB (µs)", "256 MiB (ms)"), c("1 KiB (µs)", "256 MiB (ms)")),
         g = ifelse(primeiro_grupo, "1º grupo", "demais"),
         txt = ifelse(bytes >= 2^20, num(us, 1), num(us, 1)))
p4 <- ggplot(x, aes(us, host)) + geom_col(aes(fill = host, alpha = g), width = .74) +
  geom_errorbar(aes(xmin = inf, xmax = sup), width = .4, linewidth = .4, orientation = "y") +
  geom_text(aes(x = sup, label = txt), hjust = -0.2, size = (f - 2) / .pt, colour = "grey15") +
  facet_wrap(~painel, scales = "free_x") +
  scale_fill_manual(values = COR_HOST, guide = "none") +
  scale_alpha_manual(values = c("1º grupo" = 1, "demais" = .3), name = NULL,
                     labels = c("1º grupo: o mais rápido e os sem diferença detectada para ele", "demais")) +
  guides(alpha = guide_legend(override.aes = list(fill = "grey30"))) +
  scale_y_discrete(labels = nomes) + scale_x_continuous(limits = c(0, NA), expand = expansion(mult = c(0, .2)), n.breaks = 4) +
  labs(x = "tempo médio de uma cópia (cada painel na sua escala, a partir de zero)", y = NULL) +
  tema_v() + theme(panel.grid.major.y = element_blank(), axis.title.x = element_text(size = f - 2))
salva(p4, "V4-benchmark-tamanho", 12.1, 4.6)

# V5 --------------------------------------------------------------------------------------------------------------------
mem <- read_csv(file.path(tab, "memoria-gpu.csv"), show_col_types = FALSE)
h5 <- hw |> left_join(mem, by = "host") |> filter(gen >= 3) |>
  mutate(rotulo = sprintf("%s · %s%s", cap(host), sub("-SXM2-16GB", "", sub("^(Tesla|RTX|GTX) ", "", gpu)), ifelse(is.na(memoria_gpu_mib), "", paste0(" · ", num(memoria_gpu_mib / 1024, 0), " GiB"))),
         grupo = sprintf("Gen%d ×%d", gen, lanes))
v <- r |> filter(memoria == "pinned", direcao == "H2D", k == 1) |> inner_join(h5 |> select(host, rotulo, grupo, link_reference_GBps), by = "host") |>
  mutate(tam = factor(rot(bytes), rot(sort(unique(bytes)))), vz = bytes / (media * 1e3), vi = bytes / (ic_sup * 1e3), vs = bytes / (ic_inf * 1e3),
         rotulo = factor(rotulo, h5$rotulo))
teto <- h5 |> distinct(grupo, link_reference_GBps) |> mutate(txt = paste0("nominal: ", num(link_reference_GBps), " GB/s"))
fim <- v |> filter(bytes == max(bytes))
p5 <- ggplot(v, aes(tam, vz, colour = rotulo, group = rotulo)) +
  geom_hline(data = teto, aes(yintercept = link_reference_GBps), linetype = "22", colour = "grey35", linewidth = .5) +
  geom_text(data = teto, aes(x = 0.6, y = link_reference_GBps, label = txt), inherit.aes = FALSE, hjust = 0, vjust = 1.6,
            size = (f - 2) / .pt, colour = "grey25") +
  geom_line(linewidth = .8) + geom_errorbar(aes(ymin = vi, ymax = vs), width = .3) + geom_point(size = 1.8) +
  facet_wrap(~grupo) + scale_colour_manual(values = setNames(COR_HOST[h5$host], h5$rotulo), name = NULL) +
  scale_x_discrete(breaks = levels(v$tam)[c(1, 4, 7, 10)]) +
  scale_y_continuous(limits = c(0, 34), breaks = seq(0, 30, 10), expand = c(0, 0)) +
  labs(x = "tamanho total da cópia", y = "vazão (GB/s)") +
  guides(colour = guide_legend(ncol = 3, byrow = TRUE)) + tema_v() + theme(legend.text = element_text(size = f - 2), axis.title = element_text(size = f - 2), panel.spacing = unit(9, "mm"))
salva(p5, "V5-benchmark-enlace", 12.1, 4.7)

# V6 --------------------------------------------------------------------------------------------------------------------
rj <- file.path(tab, "vazao-por-job-reinicio.csv.gz")
if (file.exists(rj)) {
  j <- read_csv(rj, show_col_types = FALSE) |> filter(memoria == "pinned", direcao == "H2D", bytes == 2^28, host %in% hw$host[hw$gen == 4]) |>
    mutate(vz = bytes / (media_ms * 1e6), host = factor(host, ordem[ordem %in% hw$host[hw$gen == 4]]))
  bt <- read_csv(file.path(tab, "reinicio-mudancas.csv"), show_col_types = FALSE) |> filter(direcao == "H2D", host %in% hw$host[hw$gen == 4]) |>
    mutate(host = factor(host, levels(j$host)))
  p6 <- ggplot(j, aes(utc, vz, colour = host)) +
    geom_vline(data = bt, aes(xintercept = boot, colour = host), linetype = "22", linewidth = .6) +
    geom_point(size = 1.6, alpha = .8) +
    facet_wrap(~host, nrow = 1, labeller = as_labeller(nomes)) +
    scale_colour_manual(values = COR_HOST, guide = "none") +
    scale_y_continuous(limits = c(0, 30), breaks = seq(0, 30, 10), expand = c(0, 0)) +
    scale_x_datetime(date_breaks = "2 weeks", date_labels = "%d/%m") +
    labs(x = "data do job (tracejado: reinício do nó)", y = "vazão em 256 MiB (GB/s)") +
    tema_v() + theme(axis.title = element_text(size = f - 2), panel.spacing = unit(4, "mm"))
  salva(p6, "V6-reinicio", 12.1, 4.2)
}

# V7 --------------------------------------------------------------------------------------------------------------------
cm <- read_csv(file.path(tab, "contraste-memoria.csv"), show_col_types = FALSE) |>
  filter(direcao == "H2D", k == 1, bytes %in% c(4096, 2^28)) |>
  mutate(esc = ifelse(bytes >= 2^20, 1000, 1), d = dif_us / esc, i = ic_inf / esc, s = ic_sup / esc,
         painel = factor(ifelse(bytes == 4096, "4 KiB (µs)", "256 MiB (ms)"), c("4 KiB (µs)", "256 MiB (ms)")),
         host = factor(host, rev(ordem)), vence = ifelse(i * s <= 0, "diferença não detectada", ifelse(d > 0, "pinned mais rápida", "pageable mais rápida")))
p7 <- ggplot(cm, aes(d, host, fill = vence)) + geom_vline(xintercept = 0, colour = "grey30") +
  geom_col(width = .7) + geom_errorbar(aes(xmin = i, xmax = s), width = .35, orientation = "y") +
  facet_wrap(~painel, scales = "free_x") +
  scale_fill_manual(values = c("pinned mais rápida" = COR_AZUL, "pageable mais rápida" = COR_LARANJA, "diferença não detectada" = "grey70"), name = NULL) +
  scale_y_discrete(labels = nomes) + scale_x_continuous(n.breaks = 4) +
  labs(x = "tempo pageable − tempo pinned, no mesmo job", y = NULL) +
  tema_v() + theme(panel.grid.major.y = element_blank(), axis.title.x = element_text(size = f - 2))
salva(p7, "V7-pinned-pageable", 12.1, 4.6)
cat("SLIDES_V7_OK\n")
