# Figuras do ranking (feedback da E2 + Aula 19 "art of data presentation"):
# eixo Y = tempo medido (µs) a partir do zero; uma barra por host; IC95% em cada barra;
# hosts sempre na mesma ordem, do pior para o melhor enlace; o mais rápido destacado.
# Uso: Rscript entrega-e3/R/figuras.R <ranking-host-condicao.csv> <hardware.csv> <saida-figuras>
suppressMessages({library(readr); library(dplyr); library(ggplot2)})
source(file.path(dirname(sub("--file=", "", grep("--file=", commandArgs(FALSE), value = TRUE))), "tema.R"))
a <- commandArgs(trailingOnly = TRUE)
r <- read_csv(a[1], show_col_types = FALSE); ordem <- read_csv(a[2], show_col_types = FALSE)$host; out <- a[3]
dir.create(out, showWarnings = FALSE, recursive = TRUE)
rotulo_b <- function(b) ifelse(b >= 2^20, paste(b / 2^20, "MiB"), paste(b / 2^10, "KiB"))
r <- r |> mutate(host = factor(host, levels = ordem),
                 tamanho = factor(rotulo_b(bytes), levels = unique(rotulo_b(sort(unique(bytes))))),
                 destaque = ifelse(rank == 1, "mais rápido", "demais"))
painel <- function(d, titulo, base = 10) {
  ggplot(d, aes(host, media, fill = destaque)) +
    geom_col(width = .7) +
    geom_errorbar(aes(ymin = ic_inf, ymax = ic_sup), width = .3, linewidth = .4) +
    facet_wrap(~tamanho, scales = "free_y", ncol = 5) +
    scale_y_continuous(limits = c(0, NA), expand = expansion(mult = c(0, .08))) +
    scale_fill_manual(values = c("mais rápido" = "#C60000", "demais" = "grey65")) +
    labs(x = NULL, y = "tempo médio da transferência (µs)", fill = NULL, title = titulo,
         caption = legenda("Barra = média das médias por job (jobs aprovados na verificação); traço = IC95%. Hosts do pior para o melhor enlace PCIe.", largura = 110)) +
    tema_cmp223(base) +
    theme(axis.text.x = element_text(angle = 60, hjust = 1), legend.position = "top", panel.grid.major.x = element_blank())
}
# F1: a figura central (cópia CPU→GPU, memória pinned, uma chamada).
f1 <- r |> filter(memoria == "pinned", direcao == "H2D", k == 1)
ggsave(file.path(out, "F1-ranking-pinned-H2D-K1.pdf"),
       painel(f1, "Qual host transfere mais rápido? CPU→GPU, memória pinned, 1 chamada"), width = 11, height = 5.5, device = cairo_pdf)
ggsave(file.path(out, "F1-ranking-pinned-H2D-K1.png"),
       painel(f1, "Qual host transfere mais rápido? CPU→GPU, memória pinned, 1 chamada"), width = 11, height = 5.5, dpi = 200)
# F1s: mesma figura com letras maiores, para o slide (sem título; o slide tem o seu).
ggsave(file.path(out, "F1s-ranking-slide.png"),
       painel(f1, NULL, base = 15) + labs(caption = NULL) + theme(legend.position = "none"), width = 12, height = 6, dpi = 170)
# A1: atlas com as 16 combinações (memória × direção × K), uma página cada, para o caderno/anexo.
cairo_pdf(file.path(out, "A1-ranking-todas-condicoes.pdf"), width = 11, height = 5.5, onefile = TRUE)
for (g in split(r, list(r$memoria, r$direcao, r$k), drop = TRUE)) {
  dir_txt <- ifelse(g$direcao[1] == "H2D", "CPU→GPU", "GPU→CPU")
  print(painel(g, sprintf("%s, memória %s, K = %d chamadas", dir_txt, g$memoria[1], g$k[1])))
}
invisible(dev.off()); cat("figuras ok\n")
