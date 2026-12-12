# Comparação de alternativas por blocking (Aula 21): dentro do mesmo job do mesmo host, as duas alternativas foram
# medidas no mesmo contexto. A comparação é a DIFERENÇA B − A em unidade de tempo, com IC95% t entre jobs, nunca a
# razão (feedback da E2: nada de razão de tempos no eixo; eixo é grandeza medida). Jobs aprovados.
#   memória:     t(pageable) − t(pinned)          positivo = pinned mais rápida
#   direção:     t(D2H) − t(H2D)                  positivo = H2D mais rápida
#   granularidade: t(K) − t(1), K = 4, 16, 64     positivo = dividir em K chamadas custa mais
# IC que inclui zero = diferença não detectada (não é prova de igualdade).
# Uso: Rscript entrega-e3/R/contrastes.R <dir-verificacao> <hardware.csv> <dir-tabelas> <dir-figuras>
suppressMessages({library(readr); library(dplyr); library(tidyr); library(ggplot2)})
source(file.path(dirname(sub("--file=", "", grep("--file=", commandArgs(FALSE), value = TRUE))), "tema.R"))
a <- commandArgs(trailingOnly = TRUE); ver <- a[1]; ordem_hw <- read_csv(a[2], show_col_types = FALSE)$host; tab <- a[3]; fig <- a[4]
jobs <- read_csv(file.path(ver, "verificacao-jobs.csv"), show_col_types = FALSE) |> filter(!reprovado) |> select(host, indice)
mj <- read_csv(file.path(ver, "verificacao-amostras.csv.gz"), show_col_types = FALSE) |>
  semi_join(jobs, by = c("host", "indice")) |>
  group_by(host, indice, memoria, bytes, direcao, k) |> summarise(us = mean(ms) * 1000, .groups = "drop")
ic <- function(d) d |> summarise(J = n(), dif_us = mean(dif), semi = qt(.975, J - 1) * sd(dif) / sqrt(J), .groups = "drop") |>
  mutate(ic_inf = dif_us - semi, ic_sup = dif_us + semi,
         sinal = case_when(ic_inf > 0 ~ "positivo", ic_sup < 0 ~ "negativo", TRUE ~ "nao detectada"))
mem <- mj |> pivot_wider(names_from = memoria, values_from = us) |> mutate(dif = pageable - pinned) |>
  group_by(host, bytes, direcao, k) |> ic()
dir <- mj |> pivot_wider(names_from = direcao, values_from = us) |> mutate(dif = D2H - H2D) |>
  group_by(host, bytes, memoria, k) |> ic()
gk <- mj |> group_by(host, indice, memoria, bytes, direcao) |> mutate(dif = us - us[k == 1]) |> ungroup() |>
  filter(k != 1) |> group_by(host, bytes, memoria, direcao, k) |> ic()
write_csv(mem, file.path(tab, "contraste-memoria.csv")); write_csv(dir, file.path(tab, "contraste-direcao.csv"))
write_csv(gk, file.path(tab, "contraste-granularidade.csv"))
res <- bind_rows(mem |> mutate(contraste = "pageable - pinned"), dir |> mutate(contraste = "D2H - H2D"),
                 gk |> mutate(contraste = "K - 1")) |> count(contraste, sinal) |> pivot_wider(names_from = sinal, values_from = n, values_fill = 0)
write_csv(res, file.path(tab, "contrastes-resumo.csv")); print(res)

rot <- function(b) ifelse(b >= 2^20, paste(b / 2^20, "MiB"), paste(b / 2^10, "KiB"))
# Diferenças vão de décimos de µs (1 KiB) a dezenas de ms (256 MiB): eixo y em µs com escala própria por host, linha
# do zero marcada. Sem razão e sem transformação do eixo y.
# Cada figura sai em duas faixas de tamanho, porque a diferença cresce com B e esconderia os tamanhos pequenos:
# "a" = 1 KiB a 256 KiB (custo fixo domina), "b" = 1 MiB a 256 MiB (enlace domina).
# Cores do tema (vermelho C60000, preto, cinza; nunca verde, checklist da Aula 19) e, além da cor, forma do ponto e
# tipo de linha, para a figura continuar legível impressa em preto e branco.
cores_de <- list(direcao = c(H2D = COR_AZUL, D2H = COR_LARANJA), memoria = c(pinned = COR_AZUL, pageable = COR_LARANJA),
                 K = COR_K)   # paleta do relatório (tema.R); os slides passam as cores da identidade abaixo
graf <- function(d, cor, nome_cor, ytit, arq, legenda) {
  graf1(d |> filter(bytes <= 262144), cor, nome_cor, ytit, paste0(arq, "-a-pequenos"), paste(legenda, "Tamanhos de 1 KiB a 256 KiB."))
  # Tamanhos grandes em ms (auditoria 10/12): diferenças de milhares de µs ficam legíveis, e as legendas e o texto já falam em ms.
  graf1(d |> filter(bytes >= 1048576) |> mutate(across(c(dif_us, ic_inf, ic_sup), ~ .x / 1000)), cor, nome_cor, sub("µs", "ms", ytit),
        paste0(arq, "-b-grandes"), paste(legenda, "Tamanhos de 1 MiB a 256 MiB."))
}
graf1 <- function(d, cor, nome_cor, ytit, arq, legenda_txt) {
  cores <- cores_de[[cor]]
  # Tamanho como categoria ordenada (1 KiB ... 256 MiB): sem escala log no eixo x. A linha do zero fica sempre no eixo y.
  nb <- sort(unique(d$bytes)); eixo_x <- scale_x_discrete()
  d <- d |> mutate(tam = factor(rot(bytes), levels = rot(nb)))
  p <- ggplot(d |> mutate(host = factor(host, ordem_hw)), aes(tam, dif_us, colour = .data[[cor]], group = .data[[cor]])) +
    geom_hline(yintercept = 0, colour = "grey30") +
    geom_ribbon(aes(ymin = ic_inf, ymax = ic_sup, fill = .data[[cor]]), alpha = .25, colour = NA) +
    geom_line(aes(linetype = .data[[cor]])) + geom_point(aes(shape = .data[[cor]]), size = 1.1) +
    facet_wrap(~ host, scales = "free_y", ncol = 4) + eixo_x + expand_limits(y = 0) +
    scale_colour_manual(values = cores) + scale_fill_manual(values = cores) +
    labs(x = "tamanho total B", y = ytit, colour = nome_cor, fill = nome_cor, linetype = nome_cor, shape = nome_cor,
         caption = legenda(legenda_txt, largura = 110)) +
    tema_cmp223(9) + theme(legend.position = "top", axis.text.x = element_text(angle = 30, hjust = 1))
  ggsave(file.path(fig, paste0(arq, ".pdf")), p, width = 7, height = 5.4, device = cairo_pdf)   # 7 in: letra legível no relatório (auditoria 10/12)
  ggsave(file.path(fig, paste0(arq, ".png")), p, width = 7, height = 5.4, dpi = 200)
}
graf(mem |> filter(k == 1), "direcao", "direção", "t(pageable) − t(pinned)  [µs]", "G1-memoria",
     "Diferença pareada no mesmo job, K = 1, média e IC95% entre jobs aprovados. Acima de zero: a pinned é mais rápida.")
graf(dir |> filter(k == 1), "memoria", "memória", "t(D2H) − t(H2D)  [µs]", "G2-direcao",
     "Diferença pareada no mesmo job, K = 1, média e IC95% entre jobs aprovados. Acima de zero: CPU→GPU é mais rápida.")
graf(gk |> filter(memoria == "pinned", direcao == "H2D") |> mutate(K = factor(k)), "K", "K", "t(K chamadas) − t(1 chamada)  [µs]",
     "G3-granularidade", "Mesmo tamanho total B, pinned, CPU→GPU; diferença pareada no mesmo job, média e IC95% entre jobs aprovados.")
# Versões para slide: os mesmos três hosts da G4s (duas NVIDIA de gerações diferentes e uma AMD), um painel por host
# lado a lado e fonte grande; os 11 hosts ficam no relatório e no material complementar.
graf_slide <- function(d, cor, nome_cor, ytit, arq, legenda_txt, cores, unidade, escala_y = 1, rot = names(cores)) {
  nb <- sort(unique(d$bytes)); div <- if (unidade == "MiB") 2^20 else 2^10
  d <- d |> filter(host %in% c("cidia", "grace2", "sirius")) |>
    mutate(tam = factor(nb[match(bytes, nb)] / div, levels = nb / div), host = factor(host, intersect(ordem_hw, c("cidia", "grace2", "sirius"))),
           across(c(dif_us, ic_inf, ic_sup), ~ .x / escala_y))
  marcas <- as.character(nb[c(1, ceiling(length(nb) / 2), length(nb))] / div)
  p <- ggplot(d, aes(tam, dif_us, colour = .data[[cor]], group = .data[[cor]])) +
    geom_hline(yintercept = 0, colour = "grey30") +
    geom_ribbon(aes(ymin = ic_inf, ymax = ic_sup, fill = .data[[cor]]), alpha = .25, colour = NA) +
    geom_line(aes(linetype = .data[[cor]]), linewidth = .9) + geom_point(aes(shape = .data[[cor]]), size = 2.2) +
    facet_wrap(~ host, scales = "free_y", ncol = 3, labeller = as_labeller(function(h) paste0(toupper(substr(h, 1, 1)), substring(h, 2)))) +
    scale_x_discrete(breaks = marcas) +
    scale_y_continuous(expand = expansion(mult = c(0, .08)), n.breaks = 4) + expand_limits(y = 0) +
    scale_colour_manual(values = cores, labels = rot) + scale_fill_manual(values = cores, labels = rot) +
    scale_linetype_manual(values = setNames(c("solid", "22", "dotted")[seq_along(cores)], names(cores)), labels = rot) +
    scale_shape_manual(values = setNames(c(16, 17, 15)[seq_along(cores)], names(cores)), labels = rot) +
    labs(x = paste0("tamanho total B (", unidade, ")"), y = ytit, colour = nome_cor, fill = nome_cor, linetype = nome_cor, shape = nome_cor,
         caption = legenda_txt) +
    tema_slide()
  salva_slide(p, file.path(fig, paste0(arq, ".png")), 5.85, 3.55)   # tamanho exato no slide 6 (R-026)
}
graf_slide(mem |> filter(k == 1, bytes >= 1048576), "direcao", "direção", "pageable − pinned (ms)", "G1s-memoria-slide",
           "K = 1; IC95% entre jobs; acima de 0: pinned mais rápida", c(H2D = "#C60000", D2H = "#1E1E1E"), "MiB", 1000,
           c(H2D = "CPU→GPU", D2H = "GPU→CPU"))
graf_slide(gk |> filter(memoria == "pinned", direcao == "H2D", bytes <= 262144) |> mutate(K = factor(k)), "K", "K",
           "K chamadas − 1 chamada (µs)", "G3s-granularidade-slide",
           "pinned, CPU→GPU; IC95% entre jobs", c("4" = "grey55", "16" = "#C60000", "64" = "#1E1E1E"), "KiB")
cat("CONTRASTES_OK\n")
