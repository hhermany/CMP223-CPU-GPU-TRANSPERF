# Figuras dos slides da Etapa 3, versão de 13/12/2026 (pedido do autor: contar o trabalho como um benchmark, do processo
# experimental aos achados; docs/regras/slides.md). Uma figura por slide, letra de 20 pt (18 pt nos rótulos diretos) no
# tamanho exato em que a figura entra no slide, eixo do zero, grandeza medida, IC95% entre jobs aprovados.
# Cada host tem a mesma cor em todas as figuras que comparam hosts (COR_HOST em tema.R, a mesma do F12 do relatório).
# Figuras: S4 benchmark de vazão (F12, K = 1); S5 vazão por job e reinício do nó (F13); S6 custo de uma cópia pequena e
# vazão de uma grande (ficha do relatório); S7 pinned contra pageable (F10/G1). Nenhum número digitado: os valores do
# texto dos slides saem daqui para tabelas/slides-valores.csv.
# Uso: Rscript entrega-e3/R/slides_e3.R <tabelas> <hardware-ordem.csv> <figuras> <dados-verificacao-da-campanha>
suppressMessages({library(readr); library(dplyr); library(tidyr); library(ggplot2)})
source(file.path(dirname(sub("--file=", "", grep("--file=", commandArgs(FALSE), value = TRUE))), "tema.R"))
a <- commandArgs(trailingOnly = TRUE); tab <- a[1]; hw <- read_csv(a[2], show_col_types = FALSE); fig <- a[3]
dir.create(fig, showWarnings = FALSE, recursive = TRUE)

FS <- 20; txt <- FS / .pt; RT <- 18 / .pt
virg <- function(x, d = 1) formatC(x, format = "f", digits = d, decimal.mark = ",", big.mark = ".")
nome <- function(h) paste0(toupper(substr(h, 1, 1)), substring(h, 2))
rot <- function(b) ifelse(b >= 2^20, paste(b / 2^20, "MiB"), paste(b / 2^10, "KiB"))
gpu <- setNames(hw$gpu, hw$host)
rotulo <- function(h) paste0(nome(h), " · ", gpu[h])
ordem <- hw |> arrange(hardware_order) |> pull(host)
dia <- function(t) format(as.POSIXct(t, tz = "UTC"), "%d/%m")
lista <- function(x) sub(", ([^,]*)$", " e \\1", paste(x, collapse = ", "))
tema <- function() theme_minimal(base_size = FS) +
  theme(text = element_text(size = FS, colour = "black"), axis.text = element_text(size = FS, colour = "grey15"),
        axis.title = element_text(size = FS), strip.text = element_text(size = FS, face = "bold", hjust = 0),
        panel.grid.minor = element_blank(), panel.spacing = unit(2, "lines"), legend.position = "none",
        legend.text = element_text(size = FS), plot.margin = margin(6, 18, 6, 6))
salva <- function(p, arq, larg, alt, menor = 18) {
  f <- file.path(fig, arq); ggsave(f, p, width = larg, height = alt, dpi = 200, bg = "white")
  writeLines(sprintf('{"largura_in": %s, "altura_in": %s, "menor_fonte_pt": %s}', larg, alt, menor), sub("\\.png$", ".fonte.json", f))
}
# Rótulos diretos à direita das curvas, sem sobreposição: cada rótulo o mais perto possível do seu valor, com
# distância mínima `g` entre vizinhos, dentro de [lo, hi].
afasta <- function(y, g, lo, hi) {
  o <- order(y); v <- y[o]
  for (i in seq_along(v)[-1]) v[i] <- max(v[i], v[i - 1] + g)
  if (tail(v, 1) > hi) { v[length(v)] <- hi; for (i in rev(seq_along(v))[-1]) v[i] <- min(v[i], v[i + 1] - g) }
  v <- pmax(v, lo); r <- numeric(length(y)); r[o] <- v; r
}
val <- list()
r <- read_csv(file.path(tab, "ranking-host-condicao.csv"), show_col_types = FALSE)
pinH <- r |> filter(memoria == "pinned", direcao == "H2D", k == 1) |>
  mutate(v = bytes / (media * 1e3), v_inf = bytes / (ic_sup * 1e3), v_sup = bytes / (ic_inf * 1e3))
TAMS <- sort(unique(pinH$bytes)); ult <- max(TAMS)

# ---------------------------------------------------------------------------------------------------------------
# S4: o benchmark de vazão (F12 do relatório, painel K = 1): vazão B/t de cada host em cada tamanho, os 11 hosts no
# mesmo gráfico, com a banda nominal do PCIe de cada enlace (especificação: o que o fabricante promete).
d4 <- pinH |> mutate(x = match(bytes, TAMS), host = factor(host, ordem))
teto <- hw |> distinct(gen, lanes, link_reference_GBps) |>
  mutate(txt = sprintf("Gen%d ×%d: %s", gen, lanes, virg(link_reference_GBps)))
fim <- d4 |> filter(bytes == ult) |> mutate(y_lab = afasta(v, 2.35, 0.8, 32), lab = rotulo(as.character(host)))
XL <- length(TAMS) + 0.45
p4 <- ggplot(d4, aes(x, v, colour = host, group = host)) +
  geom_hline(data = teto, aes(yintercept = link_reference_GBps), linetype = "22", colour = "grey45", linewidth = .6) +
  geom_text(data = teto, aes(x = 0.7, y = link_reference_GBps, label = txt), inherit.aes = FALSE, hjust = 0, vjust = -0.3,
            size = RT, colour = "grey30") +
  geom_line(linewidth = 1.3) +
  geom_errorbar(aes(ymin = v_inf, ymax = v_sup), width = .2, linewidth = .6) +
  geom_point(size = 2.6) +
  geom_segment(data = fim, aes(x = length(TAMS) + 0.08, xend = XL - 0.06, y = v, yend = y_lab), linewidth = .7) +
  geom_text(data = fim, aes(x = XL, y = y_lab, label = lab), hjust = 0, size = RT, colour = "black") +
  scale_colour_manual(values = COR_HOST) +
  scale_x_continuous(breaks = seq_along(TAMS), labels = ifelse(TAMS %in% c(2^10, 2^16, 2^22, 2^28), rot(TAMS), ""),
                     expand = expansion(add = c(0.3, 0.1))) +
  scale_y_continuous(limits = c(0, 33), breaks = seq(0, 30, 10), labels = function(v) paste(v, "GB/s"), expand = c(0, 0)) +
  coord_cartesian(clip = "off") +
  labs(x = "tamanho da cópia (cada marca: × 4)", y = NULL) + tema() +
  theme(panel.grid.major.x = element_blank(), plot.margin = margin(10, 300, 6, 6))
salva(p4, "S4-benchmark-vazao.png", 12.1, 4.3)
eta <- d4 |> filter(bytes == ult) |> mutate(host = as.character(host)) |>
  left_join(hw |> select(host, gen, lanes, link_reference_GBps), by = "host") |> mutate(eta = 100 * v / link_reference_GBps)
g4 <- eta |> filter(gen == 4, lanes == 16)
val$s4_eta_g4_min <- virg(min(g4$eta), 0); val$s4_eta_g4_max <- virg(max(g4$eta), 0)
val$s4_eta_min <- virg(min(eta$eta), 0); val$s4_eta_max <- virg(max(eta$eta), 0)
val$s4_g4_hosts <- lista(nome(sort(g4$host)))
val$s4_v_min <- virg(min(eta$v)); val$s4_v_min_host <- rotulo(eta$host[which.min(eta$v)])
val$s4_v_max <- virg(max(eta$v)); val$s4_v_max_host <- rotulo(eta$host[which.max(eta$v)])

# ---------------------------------------------------------------------------------------------------------------
# S5: por que placas de mesma geração e lanes diferem (F13 do relatório; entrega-e3/R/reinicio.R). Vazão de cada job,
# pinned, CPU→GPU, 256 MiB, K = 1, nos cinco hosts Gen4 ×16, pela data; tracejado na cor do host: reinício do nó.
vj <- read_csv(file.path(tab, "vazao-por-job-reinicio.csv.gz"), show_col_types = FALSE,
               col_types = cols(job = col_character(), utc = col_datetime(), boot = col_datetime())) |>
  mutate(vazao = bytes / (media_ms * 1e6))
mud <- read_csv(file.path(tab, "reinicio-mudancas.csv"), show_col_types = FALSE, col_types = cols(boot = col_datetime()))
tam <- read_csv(file.path(tab, "reinicio-tamanhos.csv"), show_col_types = FALSE)
G4 <- g4$host
mudou <- mud |> filter(abs(dif_rel) > .05, dif_inf * dif_sup > 0) |> pull(host) |> unique() |> sort()
PA <- lista(nome(mudou)); PB <- lista(nome(sort(setdiff(G4, mudou))))
d5 <- vj |> filter(host %in% G4, memoria == "pinned", direcao == "H2D", bytes == ult) |>
  mutate(painel = factor(ifelse(host %in% mudou, PA, PB), c(PA, PB)), host = factor(host, ordem))
lim5 <- range(d5$utc)
b5 <- vj |> filter(host %in% G4) |> distinct(host, boot) |> arrange(host, boot) |> group_by(host) |>
  filter(c(TRUE, diff(as.numeric(boot)) > 6 * 3600)) |> ungroup() |> filter(boot > lim5[1], boot < lim5[2]) |>
  mutate(painel = factor(ifelse(host %in% mudou, PA, PB), c(PA, PB)), host = factor(host, ordem))
# Um rótulo por patamar: a vazão média dos jobs de cada painel antes e depois da mudança, sobre o primeiro job do patamar.
nivel <- d5 |> filter(host %in% mudou) |> mutate(pat = round(vazao)) |> group_by(painel, pat) |>
  summarise(ini = min(utc), fim = max(utc), y = max(vazao), m = mean(vazao), .groups = "drop") |>
  mutate(lab = paste(virg(m), "GB/s"), utc = if_else(fim == max(fim), fim, ini), hj = ifelse(fim == max(fim), 1, 0))
p5 <- ggplot(d5, aes(utc, vazao, colour = host)) +
  geom_hline(yintercept = max(g4$link_reference_GBps), linetype = "22", colour = "grey45", linewidth = .6) +
  geom_vline(data = b5, aes(xintercept = boot, colour = host), linetype = "longdash", linewidth = 1.1, show.legend = FALSE) +
  geom_point(size = 3.2, alpha = .85, position = position_jitter(width = 3600 * 6, height = 0, seed = 1)) +
  geom_text(data = nivel, aes(utc, y, label = lab, hjust = hj), inherit.aes = FALSE, vjust = -0.9, size = RT) +
  facet_wrap(~painel) +
  scale_colour_manual(values = COR_HOST, labels = function(h) rotulo(h), breaks = c(mudou, sort(setdiff(G4, mudou)))) +
  scale_y_continuous(limits = c(0, 33), breaks = seq(0, 30, 10), labels = function(v) paste(v, "GB/s"), expand = c(0, 0)) +
  scale_x_datetime(date_breaks = "1 week", date_labels = "%d/%m", expand = expansion(mult = .04)) +
  guides(colour = guide_legend(nrow = 2, override.aes = list(size = 4, alpha = 1))) +
  labs(x = NULL, y = NULL, colour = NULL) + tema() +
  theme(legend.position = "top", legend.justification = "left", legend.text = element_text(size = 18),
        legend.margin = margin(0, 0, 0, 0), legend.box.spacing = unit(2, "pt"), panel.grid.major.x = element_line(colour = "grey92"),
        panel.spacing = unit(3.5, "lines"))
salva(p5, "S5-reinicio-gen4.png", 12.1, 4.05)
mh <- mud |> filter(host %in% mudou, direcao == "H2D", abs(dif_rel) > .05) |> arrange(boot)
md <- mud |> filter(host %in% mudou, direcao == "D2H", abs(dif_rel) > .05)
val$s5_hosts <- PA; val$s5_outros_g4 <- PB
val$s5_antes <- virg(mean(mh$antes)); val$s5_depois <- virg(mean(mh$depois)); val$s5_perda <- virg(-mean(mh$dif))
val$s5_perda_pct <- virg(-100 * mean(mh$dif_rel), 0)
val$s5_d2h_antes <- virg(mean(md$antes)); val$s5_d2h_depois_min <- virg(min(md$depois)); val$s5_d2h_depois_max <- virg(max(md$depois))
val$s5_boots <- lista(sprintf("%s em %s", nome(mh$host), dia(mh$boot)))
outros <- mud |> filter(abs(dif_rel) <= .05)
val$s5_outros_reinicio <- lista(nome(sort(setdiff(unique(outros$host), mudou))))
val$s5_mesmo_host_sem_mudanca <- lista(nome(sort(intersect(unique(outros$host), mudou))))
val$s5_outros_max_pct <- virg(100 * max(abs(outros$dif_rel)), 2)
val$s5_sem_reinicio <- lista(nome(sort(setdiff(hw$host, unique(mud$host)))))
tp <- tam |> filter(memoria == "pinned")
val$s5_peq_max <- virg(max(abs(tp$dif_us[tp$bytes <= 2^18])), 1)
val$s5_um_mib_min <- virg(min(tp$dif_us[tp$bytes == 2^20]), 0); val$s5_um_mib_max <- virg(max(tp$dif_us[tp$bytes == 2^20]), 0)
val$s5_grande_min <- virg(min(tp$dif_us[tp$bytes == ult]) / 1000); val$s5_grande_max <- virg(max(tp$dif_us[tp$bytes == ult]) / 1000)
val$s5_jobs <- sum(mh$jobs_antes) + sum(mh$jobs_depois)

# ---------------------------------------------------------------------------------------------------------------
# S6: os dois parâmetros de cada máquina, medidos: tempo de uma cópia de 1 KiB (custo fixo, menor é melhor) e vazão em
# 256 MiB (banda, maior é melhor); pinned, CPU→GPU, 1 chamada; hosts ordenados pelo tempo de 1 KiB, o menor em cima.
pq <- pinH |> filter(bytes == min(TAMS)); gr <- pinH |> filter(bytes == ult)
ord6 <- pq |> arrange(desc(media)) |> pull(host)
P6 <- c(sprintf("%s: tempo (µs)", rot(min(TAMS))), sprintf("%s: vazão (GB/s)", rot(ult)))
d6 <- bind_rows(pq |> transmute(host, painel = P6[1], x = media, lo = ic_inf, hi = ic_sup, lab = virg(media)),
                gr |> transmute(host, painel = P6[2], x = v, lo = v_inf, hi = v_sup, lab = virg(v))) |>
  mutate(painel = factor(painel, P6), y = factor(rotulo(host), rotulo(ord6)), host = factor(host, ordem))
lim6 <- d6 |> group_by(painel) |> summarise(x = max(hi) * 1.36, .groups = "drop") |> mutate(y = d6$y[1])
p6 <- ggplot(d6, aes(x, y, fill = host)) + geom_col(width = .68) +
  geom_errorbar(aes(xmin = lo, xmax = hi), width = .3, linewidth = .6, orientation = "y") +
  geom_text(aes(x = hi, label = lab), hjust = -.15, size = RT) +
  geom_blank(data = lim6, aes(x = x, y = y), inherit.aes = FALSE) +
  facet_wrap(~painel, scales = "free_x") +
  scale_fill_manual(values = COR_HOST) +
  scale_x_continuous(expand = c(0, 0), breaks = function(l) { b <- pretty(c(0, l[2]), n = 3); b[b <= 0.8 * l[2]] }) +
  labs(x = NULL, y = NULL) + tema() + theme(panel.grid.major.y = element_blank(), panel.spacing = unit(3, "lines"),
                                            strip.text = element_text(size = FS, face = "bold", hjust = .5), strip.clip = "off", plot.margin = margin(6, 30, 6, 6))
salva(p6, "S6-custo-e-banda.png", 12.1, 4.1)
rx <- grepl("RX", gpu[pq$host])
val$s6_lento_host <- rotulo(pq$host[which.max(pq$media)]); val$s6_lento_us <- virg(max(pq$media))
val$s6_rapido_host <- rotulo(pq$host[which.min(pq$media)]); val$s6_rapido_us <- virg(min(pq$media))
val$s6_banda_host <- rotulo(gr$host[which.max(gr$v)]); val$s6_banda <- virg(max(gr$v))
val$s6_amd_us_min <- virg(min(pq$media[rx])); val$s6_amd_us_max <- virg(max(pq$media[rx]))
val$s6_amd_v_min <- virg(min(gr$v[grepl("RX", gpu[gr$host])])); val$s6_amd_v_max <- virg(max(gr$v[grepl("RX", gpu[gr$host])]))
val$s6_nv_us_max <- virg(max(pq$media[!rx]))
# RTX 4090 (Tupi4) contra RTX 4070 (Poti2): em quantos dos 10 tamanhos cada uma é mais rápida, com IC95% separados.
tp2 <- pinH |> filter(host %in% c("tupi4", "poti2")) |> select(bytes, host, media, ic_inf, ic_sup) |>
  pivot_wider(names_from = host, values_from = c(media, ic_inf, ic_sup))
val$s6_4090_mais_rapida <- sum(tp2$ic_sup_tupi4 < tp2$ic_inf_poti2); val$s6_4070_mais_rapida <- sum(tp2$ic_sup_poti2 < tp2$ic_inf_tupi4)
val$s6_tamanhos <- nrow(tp2)
gk <- read_csv(file.path(tab, "contraste-granularidade.csv"), show_col_types = FALSE) |>
  filter(bytes == min(TAMS), memoria == "pinned", direcao == "H2D", k == max(k))
val$s6_k <- max(gk$k); val$s6_k64_min <- virg(min(gk$dif_us) / 1000, 2); val$s6_k64_max <- virg(max(gk$dif_us) / 1000, 2)
val$s6_chamada_min <- virg(min(gk$dif_us / (gk$k - 1))); val$s6_chamada_max <- virg(max(gk$dif_us / (gk$k - 1)))

# ---------------------------------------------------------------------------------------------------------------
# S7: pinned contra pageable pela diferença medida no mesmo job (Aulas 21 e 22): tempo com pageable − tempo com pinned,
# média dos jobs aprovados e IC95% (contraste-memoria.csv; Figura G1 do relatório), CPU→GPU, 1 chamada, em 4 KiB, 1 MiB
# e 256 MiB. Barra para a direita: a pinned é mais rápida; para a esquerda: a pageable. Hosts na ordem do relatório.
TRES <- c(4 * 2^10, 2^20, 256 * 2^20)
un <- c(`4096` = 1, `1048576` = 1, `268435456` = 1000)
P7 <- setNames(sprintf("%s (%s)", rot(TRES), ifelse(TRES >= 2^28, "ms", "µs")), TRES)
L7 <- c("pinned mais rápida", "pageable mais rápida")
d7 <- read_csv(file.path(tab, "contraste-memoria.csv"), show_col_types = FALSE) |>
  filter(direcao == "H2D", k == 1, bytes %in% TRES) |>
  mutate(u = un[as.character(bytes)], x = dif_us / u, lo = ic_inf / u, hi = ic_sup / u,
         painel = factor(P7[as.character(bytes)], P7), y = factor(rotulo(host), rev(rotulo(ordem))),
         lado = factor(ifelse(x >= 0, L7[1], L7[2]), L7))
p7 <- ggplot(d7, aes(x, y, fill = lado)) +
  geom_vline(xintercept = 0, colour = "grey30", linewidth = .6) +
  geom_col(width = .66) +
  geom_errorbar(aes(xmin = lo, xmax = hi), width = .3, linewidth = .6, orientation = "y") +
  facet_wrap(~painel, scales = "free_x") +
  scale_fill_manual(values = setNames(c(COR_AZUL, COR_LARANJA), L7), drop = FALSE) +
  scale_x_continuous(breaks = function(l) { b <- pretty(l, n = 2); b[b >= l[1] & b <= 0.9 * l[2]] }, labels = function(v) sub("^-", "\u2212", virg(v, 0)),
                     expand = expansion(mult = c(.08, .08))) +
  labs(x = "pageable − pinned, no mesmo job", y = NULL, fill = NULL) + tema() +
  theme(legend.position = "none", panel.grid.major.y = element_blank(), panel.spacing = unit(2.2, "lines"),
        axis.text.y = element_text(size = 18, colour = "grey15"), strip.text = element_text(size = FS, face = "bold", hjust = .5))
salva(p7, "S7-pinned-pageable.png", 12.1, 4.15)
cm <- read_csv(file.path(tab, "contraste-memoria.csv"), show_col_types = FALSE)
nv <- cm |> filter(direcao == "H2D", k == 1, bytes <= 16 * 2^10, !grepl("RX", gpu[host]), ic_sup < 0)
val$s7_pag_casos <- nrow(nv); val$s7_pag_total <- sum(cm$direcao == "H2D" & cm$k == 1 & cm$bytes <= 16 * 2^10 & !grepl("RX", gpu[cm$host]))
val$s7_pag_max_us <- virg(max(-nv$dif_us), 1); val$s7_pag_min_us <- virg(min(-nv$dif_us), 2)
gpin <- cm |> filter(direcao == "H2D", k == 1, bytes == ult)
val$s7_pin_min_ms <- virg(min(gpin$dif_us) / 1000, 1); val$s7_pin_max_ms <- virg(max(gpin$dif_us) / 1000, 1)
val$s7_pin_max_host <- rotulo(gpin$host[which.max(gpin$dif_us)]); val$s7_pin_min_host <- rotulo(gpin$host[which.min(gpin$dif_us)])
c64 <- cm |> filter(direcao == "H2D", k == 1, bytes == 2^16)
val$s7_64k_pin_ganha <- sum(c64$ic_inf > 0); val$s7_64k_total <- nrow(c64)

for (h in hw$host) val[[paste0("gpu_", h)]] <- gpu[[h]]
write_csv(tibble(chave = names(val), valor = unlist(lapply(val, as.character))), file.path(tab, "slides-valores.csv"))
cat("SLIDES_FIGURAS_OK\n")
