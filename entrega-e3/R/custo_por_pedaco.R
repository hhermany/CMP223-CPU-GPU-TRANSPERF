# G4: o custo de cada chamada adicional depende do tamanho de cada pedaço? (achado dos resíduos do modelo, 26/11)
# O modelo t = c0 + αK + B/β supõe α constante. Os resíduos (M1) se agrupam por condição: com K > 1 e tamanhos médios
# ficam positivos. Pergunta: o acréscimo por chamada, [t(K) − t(1)] / (K − 1), medido no mesmo job (blocking, Aula 21),
# muda com o tamanho de cada pedaço, c = B/K? Se os pontos de K diferentes com o mesmo c coincidirem, quem decide o
# custo é o tamanho do pedaço, e não K nem B separados: é o fator que faltou no modelo (anotação de 25/11).
# Base: contraste-granularidade.csv (contrastes.R; jobs aprovados; IC95% t entre jobs), pinned, as duas direções.
# Uso: Rscript entrega-e3/R/custo_por_pedaco.R <dir-tabelas> <hardware.csv> <dir-figuras>
suppressMessages({library(readr); library(dplyr); library(ggplot2)})
source(file.path(dirname(sub("--file=", "", grep("--file=", commandArgs(FALSE), value = TRUE))), "tema.R"))
a <- commandArgs(trailingOnly = TRUE); tab <- a[1]; ordem <- read_csv(a[2], show_col_types = FALSE)$host; fig <- a[3]
rot <- function(b) ifelse(b >= 2^20, paste(b / 2^20, "MiB"), ifelse(b >= 2^10, paste(b / 2^10, "KiB"), paste(b, "B")))
g <- read_csv(file.path(tab, "contraste-granularidade.csv"), show_col_types = FALSE) |>
  filter(memoria == "pinned") |>
  mutate(pedaco = bytes / k, por_chamada = dif_us / (k - 1), inf = ic_inf / (k - 1), sup = ic_sup / (k - 1))
niv <- rot(sort(unique(g$pedaco)))
g <- g |> mutate(pedaco_rot = factor(rot(pedaco), levels = niv), host = factor(host, levels = ordem), K = factor(k))
# Resumo por host e direção: acréscimo por chamada com pedaços pequenos (até 4 KiB) e o maior entre os pedaços maiores
res <- g |> group_by(host, direcao) |>
  summarise(por_chamada_pequenos_us = mean(por_chamada[pedaco <= 1024]),
            maior_us = max(por_chamada), pedaco_do_maior = rot(pedaco[which.max(por_chamada)]),
            k_do_maior = k[which.max(por_chamada)],
            diferenca_us = maior_us - por_chamada_pequenos_us, .groups = "drop")
write_csv(res, file.path(tab, "custo-por-pedaco-resumo.csv"))
# Faixas por família (H2D): pedaços de até 1 KiB contra pedaços de 256 KiB ou mais (NVIDIA) e de 64 KiB ou mais (AMD)
amd <- c("lunaris", "sirius")
fx <- g |> filter(direcao == "H2D") |> mutate(fam = ifelse(host %in% amd, "AMD", "NVIDIA"),
  faixa = case_when(pedaco <= 1024 ~ "pequeno", fam == "NVIDIA" & pedaco >= 262144 ~ "grande", fam == "AMD" & pedaco >= 65536 ~ "grande")) |>
  filter(!is.na(faixa)) |> group_by(fam, host, faixa) |> summarise(us = mean(por_chamada), .groups = "drop")
write_csv(fx, file.path(tab, "custo-por-pedaco-faixas.csv"))
write_csv(g |> select(host, direcao, bytes, k, pedaco, por_chamada, inf, sup), file.path(tab, "custo-por-pedaco.csv"))
for (d in c("H2D", "D2H")) {
  p <- ggplot(g |> filter(direcao == d), aes(pedaco_rot, por_chamada, colour = K, shape = K)) +
    geom_errorbar(aes(ymin = inf, ymax = sup), width = .25, linewidth = .3, position = position_dodge(.5)) +
    geom_point(size = 1.2, position = position_dodge(.5)) +
    facet_todos_x(~host, ncol = 4, scales = "free_y", labeller = as_labeller(function(h) paste0(toupper(substr(h, 1, 1)), substring(h, 2)))) +
    scale_y_continuous(limits = c(0, NA), expand = expansion(mult = c(0, .06))) +
    scale_colour_manual(values = COR_K) + scale_shape_manual(values = c("4" = 16, "16" = 17, "64" = 15)) +   # paleta do relatório
    labs(x = "tamanho de cada pedaço B/K", y = "acréscimo por chamada adicional (µs)", colour = "K",
         caption = legenda(sprintf("Pinned, %s. Acréscimo por chamada = [t(K) − t(1)] / (K − 1), diferença medida no mesmo job (blocking), média entre jobs aprovados com IC95%%. O modelo supõe esse valor constante (α); se ele sobe com o tamanho do pedaço, o custo de cada chamada depende de B/K. Pontos de K diferentes com o mesmo pedaço aparecem lado a lado. Eixo y a partir de zero; escala própria por host.", ifelse(d == "H2D", "CPU→GPU", "GPU→CPU")), largura = 115)) +
    tema_cmp223(9) + theme(axis.text.x = element_text(angle = 60, hjust = 1, size = rel(0.85)))
  nome <- paste0("G4-custo-por-pedaco-", ifelse(d == "H2D", "a-htod", "b-dtoh"))
  ggsave(file.path(fig, paste0(nome, ".pdf")), p, width = 7.5, height = 6.2, device = cairo_pdf)   # letra legível no relatório (auditoria 10/12)
  ggsave(file.path(fig, paste0(nome, ".png")), p, width = 7.5, height = 6.2, dpi = 200)
}
# Versão para slide: três hosts representativos (duas NVIDIA de gerações diferentes e uma AMD), fonte grande
ps <- ggplot(g |> filter(direcao == "H2D", host %in% c("cidia", "grace2", "sirius")), aes(pedaco_rot, por_chamada, colour = K)) +
  geom_errorbar(aes(ymin = inf, ymax = sup), width = .3, linewidth = .4, position = position_dodge(.5)) +
  geom_point(size = 1.8, position = position_dodge(.5)) + facet_wrap(~host, ncol = 1, scales = "free_y") +
  scale_y_continuous(limits = c(0, NA), expand = expansion(mult = c(0, .08))) +
  scale_colour_manual(values = c("4" = "#1E1E1E", "16" = "#C60000", "64" = "grey55")) +
  labs(x = "tamanho de cada pedaço B/K", y = "custo de cada chamada a mais (µs)", colour = "K",
       caption = legenda("Pinned, CPU→GPU; IC95%. Os 11 hosts: material complementar.", largura = 55)) +
  tema_cmp223(13) + theme(axis.text.x = element_text(angle = 60, hjust = 1))
ggsave(file.path(fig, "G4s-custo-por-pedaco-slide.png"), ps, width = 5.5, height = 7, dpi = 170)
cat("CUSTO_POR_PEDACO_OK\n"); print(as.data.frame(res |> mutate(across(where(is.numeric), ~ round(.x, 2)))))
