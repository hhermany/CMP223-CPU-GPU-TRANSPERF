# Figuras do relatório final (PDF vetorial), a partir dos resultados versionados. Mesma paleta e convenções
# em todas: pinned em vermelho, pageable em cinza; H2D linha cheia, D2H tracejada; IC95% sempre visível.
# Uso: Rscript --vanilla analysis/figuras_relatorio.R <diretório de saída>
suppressPackageStartupMessages({library(readr); library(dplyr); library(tidyr); library(ggplot2)})
out <- commandArgs(trailingOnly = TRUE)[1]; stopifnot(!is.na(out)); dir.create(out, showWarnings = FALSE, recursive = TRUE)
F <- "manuscript/etapa3-formal"; A <- file.path(F, "analise-final-20261030T0200Z"); M <- file.path(F, "modelos")
gpu <- c(beagle = "GTX 1080 Ti", saude = "GTX 1080 Ti", cidia = "RTX 2080 Ti", poti2 = "RTX 4070", tupi4 = "RTX 4090",
         grace2 = "L40S", lunaris = "RX 7900 XT", sirius = "RX 7900 XT", hype5 = "Tesla K80", draco3 = "Tesla K20m", blaise = "Tesla P100")
rot <- function(n) factor(paste0(n, " · ", gpu[n]), levels = paste0(names(gpu), " · ", gpu))
cor_mem <- c(pinned = "#C60000", pageable = "#555555")
lab_b <- c(`1` = "1 KiB", `64` = "64 KiB", `4096` = "4 MiB", `262144` = "256 MiB")
xb <- scale_x_log10(breaks = as.numeric(names(lab_b)), labels = lab_b)
tema <- theme_minimal(base_size = 9) + theme(panel.grid.minor = element_blank(), legend.position = "bottom",
                                             strip.text = element_text(size = 8), plot.title = element_blank(),
                                             panel.spacing.x = unit(2.2, "lines"), plot.margin = margin(5.5, 16, 5.5, 5.5))
num <- function(x) sub("\\.?0+$", "", format(x, big.mark = ".", decimal.mark = ",", scientific = FALSE, trim = TRUE, drop0trailing = TRUE))
# PDF vetorial para o relatório e PNG (200 dpi) para os slides, em <saída>/png/.
dir.create(file.path(out, "png"), showWarnings = FALSE)
salva <- function(p, nome, w = 7, h = 4.6) {
  ggsave(file.path(out, nome), p, width = w, height = h, device = cairo_pdf)
  ggsave(file.path(out, "png", sub("pdf$", "png", nome)), p, width = w, height = h, dpi = 200, bg = "white")
}

cond <- read_csv(file.path(A, "condicoes.csv"), show_col_types = FALSE)
amb <- read_csv(file.path(F, "ambiente/ambiente-hosts.csv"), show_col_types = FALSE) |> transmute(node = host, link = enlace)

# 0. Resultado central: banda efetiva B/t pelo volume, K = 1, por host, memória e direção, com IC95% da média.
#    Mesma escala y em todos os painéis (comparação entre hosts), origem em 0; x em log porque B cresce ×4 de 1 KiB a 256 MiB.
cu <- cond |> filter(k == 1) |> mutate(gbps = bytes / (mean_ms * 1e6), lo = gbps / (1 + h_rel), hi = gbps / pmax(1 - h_rel, 1e-9))
p0 <- ggplot(cu, aes(bytes / 1024, gbps, colour = memory, linetype = direction)) +
  geom_ribbon(aes(ymin = lo, ymax = hi, fill = memory, group = interaction(memory, direction)), colour = NA, alpha = 0.3, show.legend = FALSE) +
  geom_line() + geom_point(size = 0.5) + facet_wrap(~ rot(node), ncol = 4) + xb + expand_limits(y = 0) +
  scale_colour_manual(values = cor_mem, name = NULL) + scale_fill_manual(values = cor_mem) +
  labs(x = "tamanho total B (escala log)", y = "throughput efetivo B / T (GB/s), K = 1, IC95%", linetype = NULL) + tema
salva(p0, "fig-banda-volume.pdf", h = 5.4)

# 1. Precisão: h de cada uma das 160 condições por host, média e mediana por job.
med <- read_csv(file.path(A, "mediana-condicoes.csv"), show_col_types = FALSE)
pr <- bind_rows(transmute(cond, node, h = h_rel, estimando = "média"), transmute(med, node, h = h_rel_median, estimando = "mediana por job"))
p1 <- ggplot(pr, aes(100 * h, rot(node), colour = estimando)) + geom_vline(xintercept = 5, colour = "#C60000", linetype = 2) +
  geom_jitter(height = 0.18, width = 0, size = 0.6, alpha = 0.6) +
  scale_x_log10(breaks = c(0.001, 0.01, 0.1, 1, 5, 10), labels = function(x) format(x, decimal.mark = ",", scientific = FALSE, drop0trailing = TRUE, trim = TRUE)) +
  scale_colour_manual(values = c(`média` = "#1E1E1E", `mediana por job` = "#1f78b4"), name = NULL) +
  labs(x = "meia-largura relativa do IC95% (%, escala log); meta: 5%", y = NULL) + tema
salva(p1, "fig-precisao.pdf", h = 4)

# 2. Alocação de variação por host.
av <- read_csv(file.path(M, "alocacao-variacao.csv"), show_col_types = FALSE) |>
  mutate(grupo = case_when(termo == "bytes" ~ "B", termo == "k" ~ "K", termo == "bytes:k" ~ "B × K",
                           grepl("memory", termo) ~ "M e interações", grepl("direction", termo) ~ "D e interações",
                           TRUE ~ "job + resíduo")) |>
  group_by(node, grupo) |> summarise(pct = sum(pct), .groups = "drop") |>
  mutate(grupo = factor(grupo, levels = c("B", "K", "B × K", "M e interações", "D e interações", "job + resíduo")))
p2 <- ggplot(av, aes(pct, rot(node), fill = grupo)) + geom_col(width = 0.7) +
  scale_fill_manual(values = c("#1E1E1E", "#C60000", "#1f78b4", "#8d99ae", "#bbbbbb", "#f4a261"), name = NULL) +
  labs(x = "% da variação do log do tempo T (job + resíduo < 0,05%, invisível na escala)", y = NULL) + tema
salva(p2, "fig-alocacao-variacao.pdf", h = 3.8)

# 3. Pinned × pageable, comparação pareada com IC95%, K = 1.
pp <- read_csv(file.path(M, "pinned-vs-pageable-pareado.csv"), show_col_types = FALSE) |> filter(k == 1)
p3 <- ggplot(pp, aes(bytes / 1024, razao, linetype = direction)) + geom_hline(yintercept = 1, colour = "grey50") +
  geom_ribbon(aes(ymin = lo, ymax = hi, group = direction), fill = "#C60000", alpha = 0.25, show.legend = FALSE) + geom_line(colour = "#C60000") +
  facet_wrap(~ rot(node), ncol = 4) + xb + scale_y_log10() +
  labs(x = "tamanho total B (escala log)", y = "tempo pageable / pinned (razão geométrica pareada, IC95%)", linetype = NULL) + tema
salva(p3, "fig-pinned-pareado.pdf", h = 5.2)

# 4. Banda de saturação pinned por host e enlace.
# Enlace da tabela de ambiente (fonte única); eixo x a partir de 0 (banda é razão); IC95% menor que o símbolo.
en <- cu |> filter(memory == "pinned", bytes == 268435456) |> left_join(amb, by = "node")
en <- en |> mutate(rotulo = reorder(factor(paste0(as.character(rot(node)), " · ", link)), as.integer(rot(node))))
p4 <- ggplot(en, aes(gbps, rotulo, colour = link, shape = direction)) + geom_point(size = 2.4) + expand_limits(x = 0) +
  scale_colour_manual(values = c("Gen4 ×16" = "#C60000", "Gen3 ×16" = "#f4a261", "Gen2 ×16" = "#1f78b4", "Gen2 ×8" = "#1E1E1E"), name = "enlace") +
  labs(x = "throughput efetivo pinned em 256 MiB, K = 1 (GB/s); IC95% menor que o símbolo", y = NULL, shape = NULL) + tema
salva(p4, "fig-banda-enlace.pdf", h = 3.6)

# 5. Modelo linear: erro de previsão nos jobs retidos, por regime de volume (pinned e pageable, H2D).
ab <- read_csv(file.path(M, "modelo-alfa-beta.csv"), show_col_types = FALSE)
p5 <- ggplot(ab, aes(100 * erro_mediano, rot(node), colour = memory, shape = direction)) +
  geom_point(size = 2.2) + scale_colour_manual(values = cor_mem, name = NULL) + scale_x_log10() +
  labs(x = "erro relativo mediano da previsão nos jobs retidos (%, escala log)", y = NULL, shape = NULL) + tema
salva(p5, "fig-modelo-erro.pdf", h = 3.6)

# 6. Dois tipos de variabilidade.
pk <- read_csv("presentation/etapa2/figuras/variabilidade-pico.csv", show_col_types = FALSE) |> transmute(painel = "A. repetições de um job (Hype5, 16 KiB pinned D2H); x: repetição", x = repeticao, y = relativa)
lu <- read_csv("presentation/etapa2/figuras/variabilidade-lunaris.csv", show_col_types = FALSE) |> transmute(painel = "B. mediana de cada job (Lunaris, 256 KiB pageable D2H); x: job, em ordem de execução", x = ordem, y = relativa)
p6 <- ggplot(bind_rows(pk, lu), aes(x, y)) + geom_hline(yintercept = 1, colour = "grey60") + geom_point(size = 1.2) +
  facet_wrap(~ painel, ncol = 1, scales = "free_x") + scale_y_log10() +
  labs(x = "A: repetição dentro do job · B: job, em ordem de execução", y = "tempo relativo à mediana (escala log)") + tema
salva(p6, "fig-variabilidade.pdf", h = 3.6)

# 10. Distribuição: repetições dentro do job (r = tempo / mediana do job na condição) e médias de job entre jobs
#     (média do job / mediana das médias de job da condição), todas as condições de cada host; probabilidade por classe
#     de largura 0,002 em log10 (~0,5%), com as classes extremas acumulando r < 0,95 e r > 1,10 (bordas lidas do CSV).
dp <- file.path(F, "distribuicao/histograma-repeticoes.csv")
if (file.exists(dp)) {
  hr <- read_csv(dp, show_col_types = FALSE)
  edges <- round(log10(sort(unique(c(hr$r_inf, hr$r_sup)))), 3); w <- diff(edges)[1]
  centro <- function(i) ifelse(i == 0, edges[1] - w / 2, ifelse(i == length(edges), edges[length(edges)] + w / 2, (edges[pmax(i, 1)] + edges[pmin(i + 1, length(edges))]) / 2))
  hr <- hr |> mutate(x = 10^centro(classe), nivel = "repetições no job")
  mj <- read_csv("manuscript/etapa3-formal/medias-por-job/medias-por-job-formal.csv", show_col_types = FALSE) |>
    group_by(node, bytes, memory, direction, k) |> mutate(lr = log10(mean_ms / median(mean_ms))) |> ungroup() |>
    mutate(classe = ifelse(lr < edges[1], 0, ifelse(lr >= edges[length(edges)], length(edges), 1 + floor((lr - edges[1]) / w + 1e-9)))) |>
    count(node, classe) |> group_by(node) |> mutate(probabilidade = n / sum(n)) |> ungroup() |> mutate(x = 10^centro(classe), nivel = "médias de job")
  cd <- read_csv(file.path(F, "distribuicao/caudas-repeticoes.csv"), show_col_types = FALSE) |>
    mutate(rotulo = paste0("r > 1,5: ", format(round(100 * frac_r_maior_1_5, 2), decimal.mark = ","), "%"))
  p10 <- ggplot(bind_rows(hr, mj), aes(x, probabilidade, colour = nivel)) + geom_vline(xintercept = 1, colour = "grey70") +
    geom_step(direction = "mid") + facet_wrap(~ rot(node), ncol = 4) +
    geom_text(data = cd, aes(x = 1.105, y = 0.95, label = rotulo), inherit.aes = FALSE, hjust = 1, size = 2.3) +
    scale_x_log10(breaks = c(0.95, 1, 1.05, 1.1), labels = c("≤0,95", "1", "1,05", "≥1,10")) + coord_cartesian(ylim = c(0, 1)) +
    scale_colour_manual(values = c(`repetições no job` = "#C60000", `médias de job` = "#1E1E1E"), name = NULL) +
    labs(x = "tempo relativo à mediana (escala log; classes de ~0,5%)", y = "probabilidade da classe") + tema
  salva(p10, "fig-distribuicao.pdf", h = 5.2)
}

# 7 a 9. Replicação, validação cruzada e afinidade NUMA, quando os resultados existirem.
np <- file.path(F, "numa/numa-condicoes.csv")
if (file.exists(np)) {
  n <- read_csv(np, show_col_types = FALSE) |> filter(k == 1)
  p9 <- ggplot(n, aes(bytes / 1024, razao_cpu0_local, colour = memory, linetype = direction)) + geom_hline(yintercept = 1, colour = "grey50") +
    geom_ribbon(aes(ymin = ic95_inf, ymax = ic95_sup, fill = memory, group = interaction(memory, direction)), colour = NA, alpha = 0.2, show.legend = FALSE) +
    geom_line() + facet_wrap(~ rot(node), ncol = 4) + xb + scale_y_log10() + scale_colour_manual(values = cor_mem, name = NULL) + scale_fill_manual(values = cor_mem) +
    labs(x = "tamanho total B (escala log)", y = "tempo CPU 0 / CPU local (IC95%)", linetype = NULL) + tema
  salva(p9, "fig-numa.pdf", h = 3.0)
}
rp <- file.path(F, "replicacao/replicacao-condicoes.csv")
if (file.exists(rp)) {
  r <- read_csv(rp, show_col_types = FALSE) |> filter(estimando == "media")
  p7 <- ggplot(r, aes(bytes / 1024, razao, colour = factor(dentro, labels = c("fora", "dentro")[sort(unique(r$dentro)) + 1]))) +
    geom_hline(yintercept = 1, colour = "grey50") + geom_point(size = 0.7) + facet_wrap(~ rot(node), ncol = 4) + xb +
    scale_colour_manual(values = c(dentro = "#555555", fora = "#C60000"), name = "intervalo de predição 95%") +
    labs(x = "tamanho total B (escala log)", y = "média da replicação / média formal") + tema
  salva(p7, "fig-replicacao.pdf", h = 5.2)
}
xp <- file.path(F, "validacao-cruzada/xval-vs-formal.csv")
if (file.exists(xp)) {
  x <- read_csv(xp, show_col_types = FALSE)
  p8 <- ggplot(x, aes(bytes / 1024, razao, colour = memory, linetype = direction)) + geom_hline(yintercept = 1, colour = "grey50") +
    geom_line() + facet_wrap(~ rot(node), ncol = 4) + xb + scale_y_log10() + scale_colour_manual(values = cor_mem, name = NULL) +
    labs(x = "tamanho total B (escala log)", y = "throughput por eventos da GPU / throughput do estudo", linetype = NULL) + tema
  salva(p8, "fig-validacao-cruzada.pdf", h = 5.2)
}
# 11 a 15. Resposta à pergunta (analysis/resposta_pergunta.py, manuscript/etapa3-formal/resposta).
R <- file.path(F, "resposta")
fab <- function(n) ifelse(n %in% c("lunaris", "sirius"), "AMD", "NVIDIA")
if (dir.exists(R)) {
  # 11. Onde a banda satura: com u = B / n½ e n½ = (c0 + α)·β, o modelo prevê banda/β = u / (1 + u) para qualquer host.
  co <- read_csv(file.path(R, "colapso.csv"), show_col_types = FALSE) |> mutate(fabricante = fab(node))
  cu11 <- tibble(u = 10^seq(-3, 3.5, length.out = 200)) |> mutate(y = u / (1 + u))
  p11 <- ggplot(co, aes(u, banda_sobre_beta)) + geom_vline(xintercept = 1, colour = "grey70", linetype = 2) +
    geom_line(data = cu11, aes(u, y), colour = "#1E1E1E") +
    geom_point(aes(colour = fabricante, shape = direction), size = 1.3, alpha = 0.8) +
    scale_x_log10(breaks = 10^(-3:3), labels = c("0,001", "0,01", "0,1", "1", "10", "100", "1000")) +
    scale_colour_manual(values = c(NVIDIA = "#C60000", AMD = "#1f78b4"), name = NULL) +
    labs(x = expression("B / " * n[1/2] * ",  com " * n[1/2] == (c[0] + alpha) %.% beta * "  (escala log)"),
         y = expression("throughput efetivo / " * beta), shape = NULL) + tema
  salva(p11, "fig-meia-banda.pdf", h = 3.4)

  # 12. Mesma GPU em sistemas diferentes, e GPUs diferentes no mesmo enlace. Memória fixada, K = 1, IC95%.
  grupos <- tibble(node = c("beagle", "saude", "lunaris", "sirius", "poti2", "tupi4", "grace2"),
                   painel = c(rep("A. GTX 1080 Ti, enlaces diferentes", 2), rep("B. RX 7900 XT, mesmo enlace", 2),
                              rep("C. Gen4 ×16, GPUs diferentes", 3)))
  mg <- cu |> filter(memory == "pinned", direction == "H2D") |> inner_join(grupos, by = "node") |>
    left_join(amb, by = "node") |> mutate(rotulo = paste0(node, " · ", gpu[node], " · ", link))
  p12 <- ggplot(mg, aes(bytes / 1024, gbps, colour = rotulo)) +
    geom_ribbon(aes(ymin = lo, ymax = hi, fill = rotulo), colour = NA, alpha = 0.3, show.legend = FALSE) +
    geom_line() + geom_point(size = 0.7) + facet_wrap(~ painel, ncol = 3) + xb + expand_limits(y = 0) +
    scale_colour_manual(values = c("#1E1E1E", "#C60000", "#1f78b4", "#6a3d9a", "#b15928", "#8d99ae", "#f4a261"), name = NULL) +
    scale_fill_manual(values = c("#1E1E1E", "#C60000", "#1f78b4", "#6a3d9a", "#b15928", "#8d99ae", "#f4a261")) +
    guides(colour = guide_legend(ncol = 2)) +
    labs(x = "tamanho total B (escala log)", y = "throughput H2D pinned (GB/s)") + tema +
    theme(panel.spacing.x = unit(1.4, "lines"), plot.margin = margin(5.5, 12, 5.5, 12))
  salva(p12, "fig-mesma-gpu.pdf", h = 3.8)

  # 13. Fracionamento: t(K) / t(1) pareado por job (pontos, IC95%) e previsto pelo modelo (linha). Memória fixada, H2D.
  fr <- read_csv(file.path(R, "fracionamento.csv"), show_col_types = FALSE) |> filter(direction == "H2D") |> mutate(K = factor(k))
  p13 <- ggplot(fr, aes(bytes / 1024, razao, colour = K)) + geom_hline(yintercept = 1, colour = "grey60") +
    geom_line(aes(y = previsto)) + geom_pointrange(aes(ymin = lo, ymax = hi), size = 0.12) +
    facet_wrap(~ rot(node), ncol = 4) + xb + scale_y_log10(breaks = c(1, 2, 5, 10, 20, 50)) +
    scale_colour_manual(values = c(`4` = "#f4a261", `16` = "#e76f51", `64` = "#C60000"), name = "K") +
    labs(x = "tamanho total B (escala log)", y = "tempo com K chamadas / tempo com K = 1 (escala log)") + tema
  salva(p13, "fig-fracionamento.pdf", h = 5.2)

  # 14. Direção: t(D2H) / t(H2D) pareado por job, K = 1, IC95%. Abaixo de 1, D2H é mais rápido.
  di <- read_csv(file.path(R, "direcao.csv"), show_col_types = FALSE)
  p14 <- ggplot(di, aes(bytes / 1024, razao_t_D2H_H2D, colour = memory)) + geom_hline(yintercept = 1, colour = "grey60") +
    geom_ribbon(aes(ymin = lo, ymax = hi, fill = memory), colour = NA, alpha = 0.25, show.legend = FALSE) + geom_line() +
    facet_wrap(~ rot(node), ncol = 4) + xb + scale_y_log10() + scale_colour_manual(values = cor_mem, name = NULL) + scale_fill_manual(values = cor_mem) +
    labs(x = "tamanho total B (escala log)", y = "tempo D2H / tempo H2D (pareado por job, IC95%)") + tema
  salva(p14, "fig-direcao.pdf", h = 5.2)

  # 15. Mapa do ganho da memória fixada: razão pareada pageable / pinned, K = 1. Vermelho: fixada mais rápida.
  mp <- pp |> mutate(B = factor(ifelse(bytes >= 1048576, paste0(bytes / 1048576, " MiB"), paste0(bytes / 1024, " KiB")),
                                levels = c(paste0(c(1, 4, 16, 64, 256), " KiB"), paste0(c(1, 4, 16, 64, 256), " MiB"))),
                     sig = !(lo <= 1 & hi >= 1),
                     txt = ifelse(sig, format(round(razao, 1), decimal.mark = ",", nsmall = 1), "="))
  p15 <- ggplot(mp, aes(B, rot(node), fill = log2(razao))) + geom_tile(colour = "white") +
    geom_text(aes(label = txt), size = 1.9) + facet_wrap(~ direction, ncol = 2) +
    scale_fill_gradient2(low = "#555555", mid = "white", high = "#C60000", midpoint = 0, limits = c(-2.7, 2.7), oob = scales::squish,
                         breaks = log2(c(1/4, 1/2, 1, 2, 4)), labels = c("1/4", "1/2", "1", "2", "4"), name = "tempo pageable / pinned") +
    labs(x = "tamanho total B, K = 1", y = NULL) + tema + theme(axis.text.x = element_text(angle = 45, hjust = 1), panel.grid = element_blank())
  salva(p15, "fig-pinned-mapa.pdf", h = 3.6)
}
# 16. A cópia pela CPU explica a banda paginável? Previsto min(β, m) contra o medido na formal, 256 MiB, K = 1.
mp16 <- file.path(F, "memcpy/memcpy-paginavel.csv")
if (file.exists(mp16)) {
  mc <- read_csv(mp16, show_col_types = FALSE)
  # Um rótulo por host (no ponto H2D); hosts com o mesmo ponto (Poti2 e Tupi4) dividem o rótulo.
  rot16 <- mc |> filter(direcao == "H2D") |> group_by(gx = round(log10(paginavel_GBps), 1), gy = round(log10(P2_sobreposto), 1)) |>
    summarise(host = paste(sort(host), collapse = ", "), paginavel_GBps = mean(paginavel_GBps), P2_sobreposto = mean(P2_sobreposto), .groups = "drop")
  lim <- c(2, 30)
  p16 <- ggplot(mc, aes(paginavel_GBps, P2_sobreposto, shape = direcao)) +
    geom_abline(slope = 1, intercept = 0, colour = "grey40") + geom_point(size = 2.2, colour = "#C60000") +
    geom_text(data = rot16, mapping = aes(paginavel_GBps, P2_sobreposto, label = host), inherit.aes = FALSE,
              size = 2.4, hjust = -0.2, vjust = 0.6) +
    scale_x_log10(limits = lim) + scale_y_log10(limits = lim) + coord_equal() +
    labs(x = "throughput pageable medido na campanha formal (GB/s, log)", y = "previsto: min(throughput pinned, cópia pela CPU) (GB/s, log)", shape = NULL) + tema
  salva(p16, "fig-memcpy.pdf", w = 5.2, h = 4.6)
}
# 17. Versão da precisão para slides: só o estimando principal (média), casos fora da meta em vermelho e a
#     contagem de condições na meta por host.
pr17 <- cond |> mutate(fora = h_rel > 0.05)
cont17 <- pr17 |> group_by(node) |> summarise(n = sum(!fora), .groups = "drop") |> mutate(rotulo = paste0(n, "/160"))
p17 <- ggplot(pr17, aes(100 * h_rel, rot(node))) + geom_vline(xintercept = 5, colour = "#C60000", linetype = 2) +
  geom_jitter(aes(colour = fora), height = 0.18, width = 0, size = 0.7, alpha = 0.55, show.legend = FALSE) +
  geom_text(data = cont17, aes(x = 30, y = rot(node), label = rotulo), size = 2.8, hjust = 0, colour = "#1E1E1E") +
  scale_colour_manual(values = c(`FALSE` = "#7A7A7A", `TRUE` = "#C60000")) +
  scale_x_log10(breaks = c(0.001, 0.01, 0.1, 1, 5), labels = c("0,001", "0,01", "0,1", "1", "5"), limits = c(0.0005, 80)) +
  labs(x = "meia-largura relativa do IC95% (%, escala log); linha: meta de 5%", y = NULL) + tema
salva(p17, "fig-precisao-slide.pdf", w = 7, h = 4.2)
# 18. Para slides: throughput efetivo H2D (pinned, K = 1) pelo tamanho total em três plataformas, medido (pontos) e
#     previsto pelo modelo t = c0 + α + B/β (linha), com o tamanho de meia eficiência n½ = (c0 + α)·β marcado.
ab18 <- read_csv(file.path(M, "modelo-alfa-beta.csv"), show_col_types = FALSE) |> filter(memory == "pinned", direction == "H2D")
hs18 <- c(beagle = "Beagle · GTX 1080 Ti · Gen2 ×8", tupi4 = "Tupi4 · RTX 4090 · Gen4 ×16", grace2 = "Grace2 · L40S · Gen4 ×16 (CPU Arm)")
md18 <- ab18 |> filter(node %in% names(hs18)) |> mutate(n12 = (c0_us + alpha_us) * 1e-6 * beta_GBps * 1e9, host = factor(hs18[node], levels = hs18))
cv18 <- md18 |> tidyr::crossing(B = 2^seq(10, 28, length.out = 200)) |> mutate(gbps = B / ((c0_us + alpha_us) * 1e-6 * 1e9 + B / beta_GBps))
pt18 <- cu |> filter(node %in% names(hs18), memory == "pinned", direction == "H2D") |> mutate(host = factor(hs18[node], levels = hs18))
cor18 <- c("#1E1E1E", "#1f78b4", "#C60000"); names(cor18) <- hs18
p18 <- ggplot() + geom_line(data = cv18, aes(B / 1024, gbps, colour = host), linewidth = 0.7) +
  geom_point(data = pt18, aes(bytes / 1024, gbps, colour = host), size = 1.8) +
  geom_vline(data = md18, aes(xintercept = n12 / 1024, colour = host), linetype = 2, show.legend = FALSE) +
  geom_label(data = md18, aes(x = n12 / 1024, y = c(3, 9, 15)[as.integer(host)] + 4, label = paste0("n½ = ", round(n12 / 1024), " KiB"), colour = host),
            hjust = -0.05, size = 3, label.size = 0, fill = "white", show.legend = FALSE) +
  annotate("text", x = 1.2, y = 27, hjust = 0, vjust = 1, size = 3, colour = "grey30",
           label = "cópias pequenas:\no custo fixo\npor chamada domina") +
  annotate("text", x = 2^18, y = 9, hjust = 1, size = 3, colour = "grey30",
           label = "cópias grandes: o throughput\nsatura no valor β da plataforma") +
  scale_colour_manual(values = cor18, name = NULL) + xb + expand_limits(y = 0) +
  labs(x = "tamanho total B (escala log)", y = "throughput efetivo H2D, pinned, K = 1 (GB/s)") + tema
salva(p18, "fig-throughput-tamanho.pdf", w = 7, h = 4.4)

# 19. Para slides: dimensionamento. Replicações (jobs) da campanha formal por host, fixadas pelo piloto (20 jobs por host)
#     como o maior J conservador entre os dois estimandos; rótulo: condições na meta de 5% pela média, na campanha formal.
pm19 <- jsonlite::fromJSON("manuscript/etapa3-piloto-p20/analise-final-20261028/mediana-resumo.json")
fr19 <- jsonlite::fromJSON(file.path(A, "resumo.json"))$platforms[, c("node", "J", "conditions_meeting_target")]
d19 <- inner_join(fr19, pm19[, c("node", "J_media_conservador", "J_mediana_conservador")], by = "node") |>
  mutate(def = ifelse(J == J_media_conservador, "média das médias de job", "mediana por job"),
         host = factor(paste0(node, " · ", gpu[node]), levels = paste0(node, " · ", gpu[node])[order(J)]),
         rot = paste0(J, " jobs · ", conditions_meeting_target, "/160 na meta",
                      ifelse(node == "tupi4", paste0("  (pela média, seriam ", num(J_media_conservador), ")"), "")))
p19 <- ggplot(d19, aes(J, host, fill = def)) + geom_col(width = 0.68) +
  geom_vline(xintercept = 20, linetype = 2, colour = "grey35") +
  annotate("text", x = 21.5, y = 0.45, label = "piloto: 20 jobs por host", hjust = 0, vjust = 0, size = 3.2, colour = "grey30") +
  geom_label(aes(label = rot), hjust = 0, nudge_x = 1.5, size = 3.3, colour = "grey15", fill = "white", label.size = 0,
             label.padding = unit(0.08, "lines")) +
  scale_x_continuous(limits = c(0, 205), breaks = c(0, 20, 50, 100), expand = c(0, 0)) +
  scale_fill_manual(values = c("média das médias de job" = "#C60000", "mediana por job" = "#9A9A9A"),
                    name = "J definido por:") +
  labs(x = "replicações (jobs) na campanha formal, com 30 repetições por job", y = NULL) + tema +
  theme(panel.grid.major.y = element_blank(), legend.position = "bottom", text = element_text(size = 11),
        axis.text = element_text(size = 10))
salva(p19, "fig-dimensionamento.pdf", w = 7, h = 4.6)
writeLines(sort(list.files(out, pattern = "pdf$")))
