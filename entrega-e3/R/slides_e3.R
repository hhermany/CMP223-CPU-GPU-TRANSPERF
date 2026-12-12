# Figuras dos slides da Etapa 3 (roteiro aprovado pelo autor em 12/12/2026; docs/regras/slides.md).
# Uma figura por slide, letra >= 20 pt no tamanho exato em que a figura entra no slide, cores Okabe-Ito do relatório,
# eixo do zero, grandeza medida, IC95% entre jobs aprovados, cada job como ponto onde couber (aula de 18/11).
# Nenhum número digitado: tudo sai das tabelas do build e da verificação da campanha.
# Uso: Rscript entrega-e3/R/slides_e3.R <tabelas> <hardware-ordem.csv> <figuras> <dados-verificacao-da-campanha>
suppressMessages({library(readr); library(dplyr); library(tidyr); library(ggplot2)})
source(file.path(dirname(sub("--file=", "", grep("--file=", commandArgs(FALSE), value = TRUE))), "tema.R"))
a <- commandArgs(trailingOnly = TRUE); tab <- a[1]; hw <- read_csv(a[2], show_col_types = FALSE); fig <- a[3]; ver <- a[4]
dir.create(fig, showWarnings = FALSE, recursive = TRUE)

FS <- 20; txt <- FS / .pt
COR_VERDE <- "#009E73"
virg <- function(x, d = 1) formatC(x, format = "f", digits = d, decimal.mark = ",", big.mark = ".")
nome <- function(h) tools::toTitleCase(h)
rot <- function(b) ifelse(b >= 2^20, paste(b / 2^20, "MiB"), paste(b / 2^10, "KiB"))
gpu <- setNames(hw$gpu, hw$host)
rotulo <- function(h) paste0(nome(h), " · ", gpu[h])
ordem <- hw |> arrange(hardware_order) |> pull(host)
tema <- function() theme_minimal(base_size = FS) +
  theme(text = element_text(size = FS, colour = "black"), axis.text = element_text(size = FS, colour = "grey15"),
        axis.title = element_text(size = FS), strip.text = element_text(size = FS + 2, face = "bold", hjust = 0),
        panel.grid.minor = element_blank(), panel.spacing = unit(2, "lines"), legend.position = "none",
        legend.text = element_text(size = FS), plot.margin = margin(6, 18, 6, 6))
salva <- function(p, arq, larg, alt) {
  f <- file.path(fig, arq); ggsave(f, p, width = larg, height = alt, dpi = 200, bg = "white")
  writeLines(sprintf('{"largura_in": %s, "altura_in": %s, "menor_fonte_pt": %s}', larg, alt, FS), sub("\\.png$", ".fonte.json", f))
}
ms_us <- function(v) { m <- max(abs(v), na.rm = TRUE); if (m >= 1000) paste(virg(v / 1000, if (m < 5000) 1 else 0), "ms") else paste(virg(v, 0), "µs") }
val <- list()

r <- read_csv(file.path(tab, "ranking-host-condicao.csv"), show_col_types = FALSE)
pj <- read_csv(file.path(tab, "medias-por-job.csv"), show_col_types = FALSE) |> filter(!reprovado)

# ---------------------------------------------------------------------------------------------------------------
# Slide 4: quantos jobs cada máquina precisou e quantos foram descartados (Seções 4.4 e 4.6 do relatório; Figura F1d).
# Barra azul: jobs aprovados; laranja: jobs reprovados pela verificação no nó e refeitos. Rótulo: condições na meta.
pr <- read_csv(file.path(tab, "precisao-por-host.csv"), show_col_types = FALSE)
vj <- read_csv(file.path(ver, "verificacao-jobs.csv"), show_col_types = FALSE) |> count(host, reprovado)
d4 <- pr |> select(host, J_aprovados, condicoes, na_meta) |>
  left_join(vj |> filter(reprovado) |> select(host, rep = n), by = "host") |> mutate(rep = coalesce(rep, 0L),
    y = factor(rotulo(host), rev(rotulo(ordem))))
l4 <- d4 |> pivot_longer(c(J_aprovados, rep), names_to = "tipo", values_to = "n") |>
  mutate(tipo = factor(ifelse(tipo == "rep", "reprovados no nó e refeitos", "aprovados"), c("reprovados no nó e refeitos", "aprovados")))
p4 <- ggplot(l4, aes(n, y, fill = tipo)) + geom_col(width = .7) +
  geom_text(data = d4, aes(x = J_aprovados + rep, y = y, label = paste0(na_meta, "/", condicoes, " na meta")), inherit.aes = FALSE,
            hjust = -.08, size = txt * .9, colour = "grey25") +
  scale_fill_manual(values = c("aprovados" = COR_AZUL, "reprovados no nó e refeitos" = COR_LARANJA), breaks = c("aprovados", "reprovados no nó e refeitos")) +
  scale_x_continuous(limits = c(0, max(d4$J_aprovados + d4$rep) * 1.55), breaks = c(0, 50, 100), expand = c(0, 0)) +
  labs(x = "jobs por máquina", y = NULL, fill = NULL) + tema() +
  theme(legend.position = "top", legend.justification = "left", panel.grid.major.y = element_blank(),
        legend.margin = margin(0, 0, 0, 0), legend.box.spacing = unit(4, "pt"))
salva(p4, "S4-jobs-por-maquina.png", 12.1, 4.4)
val$s4_rep_total <- sum(d4$rep); val$s4_jobs_total <- sum(d4$J_aprovados) + sum(d4$rep)

# ---------------------------------------------------------------------------------------------------------------
# Slide 5: as 11 máquinas, pinned × pageable, nos três tamanhos da Figura F10 do relatório (4 KiB, 1 MiB, 256 MiB),
# CPU→GPU, 1 chamada. Um ponto por memória (média dos jobs aprovados, IC95%); o traço liga as duas memórias da mesma
# máquina. Máquinas na ordem do hardware (pior em cima, melhor embaixo; aula de 16/11).
TRES <- c(4 * 2^10, 2^20, 256 * 2^20)
pn <- function(b) factor(paste0(c("Curta\n", "Média\n", "Longa\n")[match(b, TRES)], rot(b)), paste0(c("Curta\n", "Média\n", "Longa\n"), rot(TRES)))
d5 <- r |> filter(direcao == "H2D", k == 1, bytes %in% TRES) |>
  mutate(painel = pn(bytes), y = factor(rotulo(host), rev(rotulo(ordem))), memoria = factor(memoria, c("pinned", "pageable")))
seg5 <- d5 |> select(painel, y, memoria, media) |> pivot_wider(names_from = memoria, values_from = media)
p5 <- ggplot(d5, aes(y = y)) +
  geom_segment(data = seg5, aes(x = pinned, xend = pageable, yend = y), colour = "grey70", linewidth = 1.2) +
  geom_errorbar(aes(xmin = ic_inf, xmax = ic_sup, colour = memoria), width = .35, linewidth = .7, orientation = "y") +
  geom_point(aes(x = media, colour = memoria, shape = memoria), size = 3.8) +
  facet_wrap(~painel, scales = "free_x") +
  scale_colour_manual(values = c(pinned = COR_AZUL, pageable = COR_LARANJA)) + scale_shape_manual(values = c(pinned = 16, pageable = 17)) +
  scale_x_continuous(labels = ms_us, limits = c(0, NA), expand = expansion(mult = c(0, .06)), breaks = function(l) { b <- pretty(c(0, l[2]), n = 2); b[b <= 0.88 * l[2]] }) +
  labs(x = "tempo de uma cópia (menor é melhor)", y = NULL, colour = NULL, shape = NULL) + tema() +
  theme(legend.position = "top", legend.justification = "left", panel.grid.major.y = element_line(colour = "grey93"),
        legend.margin = margin(0, 0, 0, 0), legend.box.spacing = unit(4, "pt"), panel.spacing = unit(4.2, "lines"),
        plot.margin = margin(6, 40, 6, 6), strip.text = element_text(size = FS, face = "bold", hjust = .5, lineheight = .9), strip.clip = "off")
salva(p5, "S5-maquinas-pinned-pageable.png", 12.1, 4.75)
lid <- function(m, b) { x <- r |> filter(memoria == m, direcao == "H2D", k == 1, bytes == b, rank == 1); rotulo(x$host) }
for (m in c("pinned", "pageable")) for (b in TRES) val[[paste0("lid_", m, "_", sub(" ", "", rot(b)))]] <- lid(m, b)

# ---------------------------------------------------------------------------------------------------------------
# Slide 6: quanto custa cada chamada a mais, por máquina: (tempo com 64 chamadas − tempo com 1) ÷ 63, em 1 KiB, pinned,
# CPU→GPU, diferença medida no mesmo job, IC95% (contraste-granularidade.csv; Seção 5.5 do relatório).
g6 <- read_csv(file.path(tab, "contraste-granularidade.csv"), show_col_types = FALSE) |>
  filter(bytes == min(bytes), memoria == "pinned", direcao == "H2D", k == max(k)) |>
  mutate(c = dif_us / (k - 1), lo = ic_inf / (k - 1), hi = ic_sup / (k - 1), y = factor(rotulo(host), rev(rotulo(ordem))))
p6 <- ggplot(g6, aes(c, y)) + geom_col(fill = COR_AZUL, width = .65) +
  geom_errorbar(aes(xmin = lo, xmax = hi), width = .3, linewidth = .7, orientation = "y") +
  geom_text(aes(x = hi, label = paste(virg(c), "µs")), hjust = -.15, size = txt) +
  scale_x_continuous(limits = c(0, max(g6$hi) * 1.25), labels = function(v) paste(v, "µs"), expand = c(0, 0)) +
  labs(x = "custo de cada chamada a mais", y = NULL) + tema() + theme(panel.grid.major.y = element_blank())
salva(p6, "S6-custo-por-chamada.png", 12.1, 4.6)

# ---------------------------------------------------------------------------------------------------------------
# Slide 7: saturação. Vazão medida (pontos, média dos jobs) por tamanho em três GPUs, pinned, CPU→GPU, 1 chamada, e a
# vazão prevista por dois modelos: o clássico (custo fixo + uma banda, t = c0 + α + B/β, ficha-hosts.csv) e o modelo
# final (custo da primeira chamada por classe de tamanho + banda em 5 trechos, modelo-v5-coeficientes.csv).
H7 <- c("poti2", "grace2", "sirius")
fi <- read_csv(file.path(tab, "ficha-hosts.csv"), show_col_types = FALSE) |> filter(host %in% H7)
co <- read_csv(file.path(tab, "modelo-v5-coeficientes.csv"), show_col_types = FALSE) |> filter(host %in% H7, memoria == "pinned", direcao == "H2D")
NOS <- c(1, 4, 16, 64) * 2^20
final_us <- function(h, B) {
  f <- co |> filter(host == h, tipo == "primeira chamada (µs)") |> arrange(classe) |> pull(est)
  s <- co |> filter(host == h, tipo == "banda do trecho (GB/s)") |> arrange(classe) |> pull(est)
  cl <- pmin(pmax(round(log(B / 1024, 4)), 0), length(f) - 1) + 1
  cortes <- c(0, NOS, Inf); seg <- matrix(sapply(seq_along(s), function(i) pmax(0, pmin(B, cortes[i + 1]) - cortes[i])), nrow = length(B))
  f[cl] + as.vector(seg %*% (1e-3 / s))
}
classico_us <- function(h, B) { x <- fi[fi$host == h, ]; x$c0_us + x$alfa_us_por_chamada + B / (x$beta_GBs * 1e3) }
P7 <- c("Modelo clássico", "Modelo final")
m7 <- r |> filter(memoria == "pinned", direcao == "H2D", k == 1, host %in% H7) |> mutate(vazao = bytes / (media * 1e3), Host = gpu[host])
lin <- bind_rows(m7 |> mutate(painel = P7[1], vz = bytes / (mapply(classico_us, host, bytes) * 1e3)),
                 m7 |> mutate(painel = P7[2], vz = bytes / (mapply(final_us, host, bytes) * 1e3))) |> mutate(painel = factor(painel, P7))
pts <- bind_rows(m7 |> mutate(painel = P7[1]), m7 |> mutate(painel = P7[2])) |> mutate(painel = factor(painel, P7))
TAMS <- sort(unique(m7$bytes))
cor7 <- setNames(c(COR_AZUL, COR_LARANJA, COR_VERDE), gpu[H7])  # mesmas cores das GPUs no slide 5
p7 <- ggplot(lin, aes(factor(bytes, TAMS), vz, colour = Host, group = Host)) +
  geom_line(linewidth = 1.5) +
  geom_point(data = pts, aes(y = vazao), shape = 21, fill = "white", size = 3.6, stroke = 1.5) +
  facet_wrap(~painel) +
  scale_colour_manual(values = cor7) +
  scale_x_discrete(labels = function(b) ifelse(as.numeric(b) %in% c(2^10, 2^16, 2^22, 2^28), rot(as.numeric(b)), "")) +
  scale_y_continuous(limits = c(0, NA), labels = function(v) paste(v, "GB/s"), expand = expansion(mult = c(0, .05))) +
  labs(x = "tamanho da cópia (cada marca: × 4)", y = NULL, colour = NULL) + tema() +
  theme(legend.position = "top", legend.justification = "left", panel.grid.major.x = element_blank(), strip.text = element_text(size = FS, face = "bold"),
        legend.margin = margin(0, 0, 0, 0), legend.box.spacing = unit(4, "pt"))
salva(p7, "S7-saturacao-modelo.png", 12.1, 3.85)
val$s7_hosts <- paste(gpu[H7], collapse = ", ")

# Alocação de variação (modelo.R; Figura M7 do relatório): faixa entre os 11 hosts, para o texto do slide 7.
NF <- c("frac_B", "frac_K", "frac_BK", "frac_MD_todos", "frac_residuo")
av <- read_csv(file.path(tab, "modelo-alocacao-variacao.csv"), show_col_types = FALSE)
for (i in seq_along(NF)) { lo <- 100 * min(av[[NF[i]]]); hi <- 100 * max(av[[NF[i]]])
  val[[paste0("s4_", i)]] <- if (hi < 1) paste0("até ", virg(hi, 2), "%") else paste0(virg(lo, if (lo < 1) 1 else 0), "% a ", virg(hi, if (hi < 10) 1 else 0), "%") }

for (h in hw$host) val[[paste0("gpu_", h)]] <- gpu[[h]]
write_csv(tibble(chave = names(val), valor = unlist(lapply(val, as.character))), file.path(tab, "slides-valores.csv"))
cat("SLIDES_FIGURAS_OK\n")
