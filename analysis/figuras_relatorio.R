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
                                             panel.spacing.x = unit(1.1, "lines"))
num <- function(x) sub("\\.?0+$", "", format(x, big.mark = ".", decimal.mark = ",", scientific = FALSE, trim = TRUE, drop0trailing = TRUE))
salva <- function(p, nome, w = 7, h = 4.6) ggsave(file.path(out, nome), p, width = w, height = h, device = cairo_pdf)

cond <- read_csv(file.path(A, "condicoes.csv"), show_col_types = FALSE)
amb <- read_csv(file.path(F, "ambiente/ambiente-hosts.csv"), show_col_types = FALSE) |> transmute(node = host, link = enlace)

# 0. Resultado central: banda efetiva B/t pelo volume, K = 1, por host, memória e direção, com IC95% da média.
#    Mesma escala y em todos os painéis (comparação entre hosts), origem em 0; x em log porque B cresce ×4 de 1 KiB a 256 MiB.
cu <- cond |> filter(k == 1) |> mutate(gbps = bytes / (mean_ms * 1e6), lo = gbps / (1 + h_rel), hi = gbps / pmax(1 - h_rel, 1e-9))
p0 <- ggplot(cu, aes(bytes / 1024, gbps, colour = memory, linetype = direction)) +
  geom_ribbon(aes(ymin = lo, ymax = hi, fill = memory, group = interaction(memory, direction)), colour = NA, alpha = 0.3, show.legend = FALSE) +
  geom_line() + geom_point(size = 0.5) + facet_wrap(~ rot(node), ncol = 4) + xb + expand_limits(y = 0) +
  scale_colour_manual(values = cor_mem, name = NULL) + scale_fill_manual(values = cor_mem) +
  labs(x = "volume B (bytes, escala log)", y = "banda efetiva B / t (GB/s), K = 1, IC95%", linetype = NULL) + tema
salva(p0, "fig-banda-volume.pdf", h = 5.4)

# 1. Precisão: h de cada uma das 160 condições por host, média e mediana por job.
med <- read_csv(file.path(A, "mediana-condicoes.csv"), show_col_types = FALSE)
pr <- bind_rows(transmute(cond, node, h = h_rel, estimando = "média"), transmute(med, node, h = h_rel_median, estimando = "mediana por job"))
p1 <- ggplot(pr, aes(100 * h, rot(node), colour = estimando)) + geom_vline(xintercept = 5, colour = "#C60000", linetype = 2) +
  geom_jitter(height = 0.18, width = 0, size = 0.6, alpha = 0.6) +
  scale_x_log10(breaks = c(0.001, 0.01, 0.1, 1, 5, 10), labels = function(x) format(x, decimal.mark = ",", scientific = FALSE, drop0trailing = TRUE, trim = TRUE)) +
  scale_colour_manual(values = c(`média` = "#1E1E1E", `mediana por job` = "#1f78b4"), name = NULL) +
  labs(x = "semi-amplitude relativa do IC95% (%, escala log); meta: 5%", y = NULL) + tema
salva(p1, "fig-precisao.pdf", h = 4)

# 2. Alocação de variação por host.
av <- read_csv(file.path(M, "alocacao-variacao.csv"), show_col_types = FALSE) |>
  mutate(grupo = case_when(termo == "bytes" ~ "B", termo == "k" ~ "K", termo == "bytes:k" ~ "B × K",
                           grepl("memory", termo) ~ "M e interações", grepl("direction", termo) ~ "D e interações",
                           TRUE ~ "job + resíduo")) |>
  group_by(node, grupo) |> summarise(pct = sum(pct), .groups = "drop") |>
  mutate(grupo = factor(grupo, levels = c("B", "K", "B × K", "M e interações", "D e interações", "job + resíduo")))
p2 <- ggplot(av, aes(pct, rot(node), fill = grupo)) + geom_col(width = 0.7) +
  scale_fill_manual(values = c("#1E1E1E", "#C60000", "#e76f51", "#8d99ae", "#bbbbbb", "#f4a261"), name = NULL) +
  labs(x = "% da variação do log da latência", y = NULL) + tema
salva(p2, "fig-alocacao-variacao.pdf", h = 3.8)

# 3. Pinned × pageable, comparação pareada com IC95%, K = 1.
pp <- read_csv(file.path(M, "pinned-vs-pageable-pareado.csv"), show_col_types = FALSE) |> filter(k == 1)
p3 <- ggplot(pp, aes(bytes / 1024, razao, linetype = direction)) + geom_hline(yintercept = 1, colour = "grey50") +
  geom_ribbon(aes(ymin = lo, ymax = hi, group = direction), fill = "#C60000", alpha = 0.25, show.legend = FALSE) + geom_line(colour = "#C60000") +
  facet_wrap(~ rot(node), ncol = 4) + xb + scale_y_log10() +
  labs(x = "volume B (bytes, escala log)", y = "latência pageable / pinned (razão geométrica pareada, IC95%)", linetype = NULL) + tema
salva(p3, "fig-pinned-pareado.pdf", h = 5.2)

# 4. Banda de saturação pinned por host e enlace.
# Enlace da tabela de ambiente (fonte única); eixo x a partir de 0 (banda é razão); IC95% menor que o símbolo.
en <- cu |> filter(memory == "pinned", bytes == 268435456) |> left_join(amb, by = "node")
en <- en |> mutate(rotulo = reorder(factor(paste0(as.character(rot(node)), " · ", link)), as.integer(rot(node))))
p4 <- ggplot(en, aes(gbps, rotulo, colour = link, shape = direction)) + geom_point(size = 2.4) + expand_limits(x = 0) +
  scale_colour_manual(values = c("Gen4 ×16" = "#C60000", "Gen3 ×16" = "#f4a261", "Gen2 ×16" = "#1f78b4", "Gen2 ×8" = "#1E1E1E"), name = "enlace") +
  labs(x = "banda pinned em 256 MiB, K = 1 (GB/s); IC95% menor que o símbolo", y = NULL, shape = NULL) + tema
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
  labs(x = NULL, y = "tempo relativo à mediana (escala log)") + tema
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
    labs(x = "volume B (bytes, escala log)", y = "tempo com CPU 0 / tempo com CPU no nó da GPU (IC95%)", linetype = NULL) + tema
  salva(p9, "fig-numa.pdf", h = 2.8)
}
rp <- file.path(F, "replicacao/replicacao-condicoes.csv")
if (file.exists(rp)) {
  r <- read_csv(rp, show_col_types = FALSE) |> filter(estimando == "media")
  p7 <- ggplot(r, aes(bytes / 1024, razao, colour = factor(dentro, labels = c("fora", "dentro")[sort(unique(r$dentro)) + 1]))) +
    geom_hline(yintercept = 1, colour = "grey50") + geom_point(size = 0.7) + facet_wrap(~ rot(node), ncol = 4) + xb +
    scale_colour_manual(values = c(dentro = "#555555", fora = "#C60000"), name = "intervalo de predição 95%") +
    labs(x = "volume B (bytes, escala log)", y = "média da replicação / média formal") + tema
  salva(p7, "fig-replicacao.pdf", h = 5.2)
}
xp <- file.path(F, "validacao-cruzada/xval-vs-formal.csv")
if (file.exists(xp)) {
  x <- read_csv(xp, show_col_types = FALSE)
  p8 <- ggplot(x, aes(bytes / 1024, razao, colour = memory, linetype = direction)) + geom_hline(yintercept = 1, colour = "grey50") +
    geom_line() + facet_wrap(~ rot(node), ncol = 4) + xb + scale_y_log10() + scale_colour_manual(values = cor_mem, name = NULL) +
    labs(x = "volume B (bytes, escala log)", y = "banda por eventos da GPU / banda do estudo", linetype = NULL) + tema
  salva(p8, "fig-validacao-cruzada.pdf", h = 5.2)
}
writeLines(sort(list.files(out, pattern = "pdf$")))
