# F5: vazão efetiva (GB/s) pelo tamanho do buffer, por host. Substitui a fig-banda-volume da E2 (tamanho em escala log).
# Regra dos eixos (docs/regras/graficos-e-estatistica.md): tamanho como categoria ordenada, vazão a partir de zero,
# mesma escala em todos os hosts para comparar. Vazão = B / tempo médio; o IC95% da vazão vem do IC95% do tempo
# (B / ic_sup, B / ic_inf), com as médias de job como unidade.
# Uso: Rscript entrega-e3/R/banda.R <ranking-host-condicao.csv> <hardware.csv> <saida-figuras>
suppressMessages({library(readr); library(dplyr); library(ggplot2)})
source(file.path(dirname(sub("--file=", "", grep("--file=", commandArgs(FALSE), value = TRUE))), "tema.R"))
a <- commandArgs(trailingOnly = TRUE)
r <- read_csv(a[1], show_col_types = FALSE); ordem <- read_csv(a[2], show_col_types = FALSE)$host; out <- a[3]
rot <- function(b) ifelse(b >= 2^20, paste(b / 2^20, "MiB"), paste(b / 2^10, "KiB"))
gbs <- function(b, us) b / (us * 1e3)   # bytes / (µs × 1000) = GB/s
d <- r |> filter(k == 1) |>
  mutate(host = factor(host, levels = ordem), tamanho = factor(rot(bytes), levels = rot(sort(unique(bytes)))),
         vazao = gbs(bytes, media), v_inf = gbs(bytes, ic_sup), v_sup = gbs(bytes, ic_inf),
         serie = paste(memoria, ifelse(direcao == "H2D", "CPU→GPU", "GPU→CPU")))
# Teto teórico do enlace de cada host (tabela_hosts.R: geração e largura lidas na GPU usada), como referência:
# o benchmark compara o medido com o anunciado (feedback do professor na E1: "a placa diz x16 ... tu não chega").
teto <- read_csv(file.path(dirname(a[1]), "tabela-hosts.csv"), col_types = cols(.default = col_character())) |>
  transmute(host = factor(host, levels = ordem), teto = as.numeric(sub(",", ".", trimws(banda_ref))),
            rotulo = paste0("teto ", gsub("\\$\\\\times\\$", "×", pcie), ": ", formatC(teto, format = "f", digits = 1, decimal.mark = ","), " GB/s"))
p <- ggplot(d, aes(tamanho, vazao, colour = serie, group = serie)) +
  geom_hline(data = teto, aes(yintercept = teto), linetype = "dashed", colour = "grey45", linewidth = .35) +
  geom_text(data = teto |> mutate(tamanho = factor(levels(d$tamanho)[1], levels = levels(d$tamanho))), aes(x = tamanho, y = teto, label = rotulo, vjust = ifelse(teto < 20, -0.5, 1.5)), inherit.aes = FALSE, hjust = 0, size = 2.6, colour = "grey30") +   # enlace lento: rótulo acima do tracejado, sem cobrir as curvas
  geom_line(linewidth = .4) + geom_point(size = .9) +
  geom_errorbar(aes(ymin = v_inf, ymax = v_sup), width = .3, linewidth = .3) +
  facet_wrap(~host, ncol = 4) +
  scale_y_continuous(limits = c(0, NA), expand = expansion(mult = c(0, .05))) +
  scale_colour_manual(values = c("pinned CPU→GPU" = COR_AZUL, "pinned GPU→CPU" = COR_AZUL_CLARO,
                                 "pageable CPU→GPU" = COR_VERMELHAO, "pageable GPU→CPU" = COR_LARANJA)) +   # paleta do relatório
  labs(x = "tamanho do buffer B", y = "throughput efetivo B / tempo (GB/s)", colour = NULL,
       caption = legenda("K = 1. Ponto = B dividido pela média das médias de job (jobs aprovados); traço = IC95%. Tracejado = teto teórico do enlace PCIe do host (geração e largura lidas na GPU usada). Mesma escala em todos os hosts, a partir de zero. Hosts do pior para o melhor enlace.", largura = 110)) +
  tema_cmp223(9) + theme(legend.position = "top", axis.text.x = element_text(angle = 45, hjust = 1))
ggsave(file.path(out, "F5-vazao-por-tamanho.pdf"), p, width = 7, height = 5.6, device = cairo_pdf)   # 7 in: no relatório a letra fica legível (auditoria 10/12)
ggsave(file.path(out, "F5-vazao-por-tamanho.png"), p, width = 7, height = 5.6, dpi = 200)
cat("BANDA_OK\n")
# F6: a mesma GPU em enlaces diferentes e GPUs diferentes no mesmo enlace (substitui a fig-mesma-gpu da E2, que tinha
# o tamanho em escala log). Pinned, CPU→GPU, K = 1; mesmas regras de eixo da F5.
grupos <- bind_rows(
  tibble(grupo = "A. GTX 1080 Ti em enlaces diferentes", host = c("beagle", "saude")),
  tibble(grupo = "B. RX 7900 XT no mesmo enlace (Gen4 ×16)", host = c("lunaris", "sirius")),
  tibble(grupo = "C. GPUs diferentes no mesmo enlace (Gen4 ×16)", host = c("grace2", "lunaris", "poti2", "sirius", "tupi4")))
d6 <- d |> filter(memoria == "pinned", direcao == "H2D") |> mutate(host = as.character(host)) |>
  inner_join(grupos, by = "host", relationship = "many-to-many") |> mutate(host = factor(host, levels = ordem))
# Cores do tema, sem verde (checklist da Aula 19), e uma forma de ponto por host: legível em preto e branco.
cor6 <- c(beagle = "#1E1E1E", saude = "#C60000", lunaris = "#C60000", sirius = "#1E1E1E", grace2 = "grey55",
          poti2 = "#F08080", tupi4 = "#7A0000")
forma6 <- c(beagle = 16, saude = 17, lunaris = 15, sirius = 18, grace2 = 1, poti2 = 2, tupi4 = 4)
p6 <- ggplot(d6, aes(tamanho, vazao, colour = host, shape = host, group = host)) +
  geom_line(linewidth = .4) + geom_point(size = 1.4) +
  geom_errorbar(aes(ymin = v_inf, ymax = v_sup), width = .3, linewidth = .3) +
  facet_wrap(~grupo, ncol = 3) +
  scale_colour_manual(values = cor6) + scale_shape_manual(values = forma6) +
  scale_y_continuous(limits = c(0, NA), expand = expansion(mult = c(0, .05))) +
  labs(x = "tamanho do buffer B", y = "throughput efetivo B / tempo (GB/s)", colour = NULL, shape = NULL,
       caption = legenda("Pinned, CPU→GPU, K = 1; ponto = B dividido pela média das médias de job (jobs aprovados); traço = IC95%. Mesma escala nos três painéis, a partir de zero.", largura = 110)) +
  tema_cmp223(9) + theme(legend.position = "top", axis.text.x = element_text(angle = 45, hjust = 1))
ggsave(file.path(out, "F6-mesma-gpu.pdf"), p6, width = 10, height = 4, device = cairo_pdf)
ggsave(file.path(out, "F6-mesma-gpu.png"), p6, width = 10, height = 4, dpi = 170)
cat("MESMA_GPU_OK\n")
