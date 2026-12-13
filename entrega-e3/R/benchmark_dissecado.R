# Benchmark dissecado (pedido do autor, 13/12): o gráfico único com os 11 hosts ficava poluído e sem zoom.
#  1. Um gráfico por tamanho total B (10 páginas): linhas = K (1, 4, 16, 64), colunas = direção × memória. Em cada painel,
#     os 11 hosts na ordem do enlace (do pior, no topo, ao melhor), barra = média das médias de job, traço = IC95%,
#     pontos = cada job; escala própria por painel, a partir de zero, para ver quem é mais rápido em cada condição.
#     Barra cheia = 1º grupo (o líder e os hosts sem diferença detectada para ele: Welch nas médias de job, Holm nos 55
#     pares; coluna primeiro_grupo de sumarios.R); barra clara = os demais. A cor é a do host (COR_HOST, tema.R).
#  2. Um gráfico por geração e lanes do enlace (Gen2, Gen3 ×16, Gen4 ×16): vazão B/T de cada host do grupo pelo tamanho,
#     com a banda nominal do enlace tracejada ("o que a geração promete"); linhas = K, colunas = direção × memória.
#     O rótulo de cada host traz a GPU e a memória dela, lida do nvidia-smi do job (analysis/memoria_gpu.py).
# Regras das aulas: grandeza medida no eixo, zero no eixo, IC95% entre jobs, jobs no gráfico, hosts na ordem do enlace,
# nenhuma razão entre tempos.
# Uso: Rscript entrega-e3/R/benchmark_dissecado.R <ranking-host-condicao.csv> <medias-por-job.csv> <hardware.csv> <memoria-gpu.csv> <saida>
suppressMessages({library(readr); library(dplyr); library(ggplot2)})
source(file.path(dirname(sub("--file=", "", grep("--file=", commandArgs(FALSE), value = TRUE))), "tema.R"))
a <- commandArgs(trailingOnly = TRUE)
r <- read_csv(a[1], show_col_types = FALSE); pj <- read_csv(a[2], show_col_types = FALSE)
hw <- read_csv(a[3], show_col_types = FALSE); mem <- read_csv(a[4], show_col_types = FALSE); out <- a[5]
dir.create(out, showWarnings = FALSE, recursive = TRUE)
cap <- function(h) paste0(toupper(substr(h, 1, 1)), substr(h, 2, nchar(h)))
rot <- function(b) ifelse(b >= 2^20, paste(b / 2^20, "MiB"), paste(b / 2^10, "KiB"))
num <- function(x, d = 1) formatC(x, format = "f", digits = d, decimal.mark = ",")
ordem <- hw$host[order(hw$hardware_order)]
nomes <- setNames(cap(ordem), ordem)
col_lv <- c("CPU→GPU · pinned", "CPU→GPU · pageable", "GPU→CPU · pinned", "GPU→CPU · pageable")
coluna <- function(dd, m) factor(paste(ifelse(dd == "H2D", "CPU→GPU", "GPU→CPU"), "·", m), levels = col_lv)
linha_k <- function(k) factor(paste("K =", k), levels = paste("K =", c(1, 4, 16, 64)))
tema_d <- function() tema_cmp223(7) +
  theme(panel.grid.minor = element_blank(), strip.text = element_text(size = 6.6, face = "bold", margin = margin(2, 2, 2, 2)),
        axis.text = element_text(size = 5.6, colour = "grey15"), axis.title = element_text(size = 6.8),
        panel.spacing.x = unit(4, "mm"), panel.spacing.y = unit(1.6, "mm"), plot.margin = margin(2, 4, 2, 2))

# 1. Um gráfico por tamanho ------------------------------------------------------------------------------------------
# Um painel por direção × memória × K, cada um com a sua escala; a ordem põe uma linha de painéis por K.
painel <- function(dd, m, k) factor(paste0(coluna(dd, m), "\nK = ", k),
                                    levels = as.vector(outer(paste0(col_lv, "\n"), paste("K =", c(1, 4, 16, 64)), paste0)))
d <- r |> mutate(host = factor(host, levels = rev(ordem)), pn = painel(direcao, memoria, k))
j <- pj |> filter(!reprovado) |> mutate(host = factor(host, levels = rev(ordem)), pn = painel(direcao, memoria, k))
eixo <- function(fator) function(x) ifelse(is.na(x), NA, formatC(x / fator, format = "fg", digits = 3, decimal.mark = ","))
por_tamanho <- function(b) {
  ms <- b >= 4 * 2^20; f <- if (ms) 1000 else 1          # o CSV está em µs; de 4 MiB em diante, o eixo em ms
  x <- d |> filter(bytes == b) |> mutate(cheia = ifelse(primeiro_grupo, "1º grupo", "demais"))
  jj <- j |> filter(bytes == b)
  ggplot(x, aes(media, host)) +
    geom_col(aes(fill = host), width = .74) +   # cor do host sempre cheia, igual em todas as figuras (autor, 13/12)
    geom_point(data = jj, aes(media_job, host), size = .12, colour = "grey10", alpha = .45,
               position = position_jitter(height = .18, width = 0, seed = 1)) +
    geom_errorbar(aes(xmin = ic_inf, xmax = ic_sup), width = .45, linewidth = .25, orientation = "y") +
    # 1º grupo marcado por um asterisco depois do IC, sem mudar a cor da barra.
    geom_text(data = x |> filter(primeiro_grupo), aes(x = ic_sup, label = "*"), hjust = -0.35, vjust = 0.75, size = 7 / .pt) +
    facet_wrap(~pn, ncol = 4, scales = "free_x") +
    scale_fill_manual(values = COR_HOST, guide = "none") +
    scale_y_discrete(labels = nomes) +
    scale_x_continuous(limits = c(0, NA), expand = expansion(mult = c(0, .14)), labels = eixo(f),
                       breaks = function(l) { b <- pretty(c(0, l[2]), n = 3); b[b <= 0.8 * l[2]] }) +   # sem rótulo na borda do painel
    labs(subtitle = sprintf("Tempo médio por transferência de %s (%s), IC95%% entre jobs. *: 1º grupo (Welch, Holm).", rot(b), if (ms) "ms" else "µs"),
         x = sprintf("tempo (%s); escala própria por painel, a partir de zero", if (ms) "ms" else "µs"),
         y = NULL) +
    tema_d() + theme(panel.grid.major.y = element_blank(), plot.subtitle = element_text(size = 6.8, hjust = 0.5, margin = margin(0, 0, 3, 0)))
}
for (b in sort(unique(r$bytes))) {
  base <- file.path(out, sprintf("B1-tamanho-%s", gsub(" ", "", rot(b))))
  p <- por_tamanho(b)
  ggsave(paste0(base, ".pdf"), p, width = 5.4, height = 7.4, device = cairo_pdf)
  ggsave(paste0(base, ".png"), p, width = 5.4, height = 7.4, dpi = 200)
}

# 2. Um gráfico por geração e lanes ----------------------------------------------------------------------------------
hw2 <- hw |> left_join(mem, by = "host") |>
  mutate(grupo = ifelse(gen == 2, "Gen2", sprintf("Gen%d-x%d", gen, lanes)),
         memtxt = ifelse(is.na(memoria_gpu_mib), "memória não registrada", paste(num(memoria_gpu_mib / 1024, 0), "GiB")),
         rotulo = sprintf("%s · %s · %s · Gen%d ×%d", cap(host), gpu, memtxt, gen, lanes))
v <- r |> inner_join(hw2 |> select(host, grupo, rotulo, gen, lanes, link_reference_GBps), by = "host") |>
  mutate(tamanho = factor(rot(bytes), levels = rot(sort(unique(bytes)))), col = coluna(direcao, memoria), lin = linha_k(k),
         vz = bytes / (media * 1e3), vz_inf = bytes / (ic_sup * 1e3), vz_sup = bytes / (ic_inf * 1e3))
por_geracao <- function(g) {
  x <- v |> filter(grupo == g)
  h <- hw2 |> filter(grupo == g)
  teto <- h |> distinct(gen, lanes, link_reference_GBps)
  cores <- setNames(COR_HOST[h$host], h$rotulo)
  ymax <- max(teto$link_reference_GBps) * 1.08
  # Banda nominal (tracejado) marcada no próprio eixo y, sem texto dentro do painel (autor, 13/12: o rótulo cortava as
  # curvas): as marcas comuns que ficam perto demais de um valor nominal saem, para os números não se encostarem.
  nom <- sort(teto$link_reference_GBps)
  marcas <- pretty(c(0, ymax), n = 4); marcas <- marcas[marcas <= ymax]
  marcas <- marcas[sapply(marcas, function(m) all(abs(m - nom) > 0.12 * max(nom)))]
  brk <- sort(c(marcas, nom)); lab <- trimws(formatC(brk, format = "fg", digits = 3, decimal.mark = ","))   # 4 e 8 sem ",0", no mesmo formato das outras marcas (autor, 13/12)
  ggplot(x, aes(tamanho, vz, colour = rotulo, group = rotulo)) +
    geom_hline(data = teto, aes(yintercept = link_reference_GBps), linetype = "22", colour = "grey40", linewidth = .35) +
    geom_line(linewidth = .45) +
    geom_errorbar(aes(ymin = vz_inf, ymax = vz_sup), width = .3, linewidth = .3) +
    geom_point(size = .9) +
    facet_grid(lin ~ col) +
    scale_colour_manual(values = cores, breaks = h$rotulo, name = NULL) +
    scale_x_discrete(breaks = levels(x$tamanho)[c(1, 4, 7, 10)]) +
    scale_y_continuous(limits = c(0, ymax), expand = expansion(mult = c(0, 0)), breaks = brk, labels = lab) +
    labs(x = "tamanho total B", y = "vazão efetiva B / tempo (GB/s); tracejado: banda nominal do enlace") +
    guides(colour = guide_legend(ncol = 1)) +
    tema_d() + theme(legend.text = element_text(size = 6.6), legend.key.width = unit(4, "mm"), legend.key.height = unit(2.6, "mm"),
                     legend.margin = margin(0, 0, 0, 0), legend.box.spacing = unit(1, "mm"),
                     axis.text.x = element_text(size = 5.4))
}
for (g in c("Gen2", "Gen3-x16", "Gen4-x16")) {
  base <- file.path(out, sprintf("B2-geracao-%s", g))
  p <- por_geracao(g)
  alt <- if (g == "Gen2") 3.8 else 7.2   # Gen2 tem só dois hosts: figura mais baixa, que cabe na página do texto (autor, 13/12)
  ggsave(paste0(base, ".pdf"), p, width = 5.4, height = alt, device = cairo_pdf)
  ggsave(paste0(base, ".png"), p, width = 5.4, height = alt, dpi = 200)
}
cat("BENCHMARK_DISSECADO_OK", length(unique(r$bytes)), "tamanhos e 3 grupos de enlace\n")
