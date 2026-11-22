# Item 3 (anotação de aula; Aula 20): boxplot por host. O boxplot resume mediana, quartis e caudas; não é IC da média.
# Por isso fica ao lado do histograma (F2), não no lugar dele: onde há dois picos, o boxplot sozinho os esconderia.
# Medidas brutas dos jobs aprovados, recorte central, 1 KiB e 256 MiB; hosts na ordem do enlace; eixo y desde zero;
# pontos fora dos bigodes mostrados, nenhum excluído.
# Uso: Rscript entrega-e3/R/boxplot.R <dir-verificacao> <hardware.csv> <dir-figuras>
suppressMessages({library(readr); library(dplyr); library(ggplot2)})
source(file.path(dirname(sub("--file=", "", grep("--file=", commandArgs(FALSE), value = TRUE))), "tema.R"))
a <- commandArgs(trailingOnly = TRUE); ver <- a[1]; ordem_hw <- read_csv(a[2], show_col_types = FALSE)$host; fig <- a[3]
jobs <- read_csv(file.path(ver, "verificacao-jobs.csv"), show_col_types = FALSE) |> filter(!reprovado) |> select(host, indice)
x <- read_csv(file.path(ver, "verificacao-amostras.csv.gz"), show_col_types = FALSE) |>
  semi_join(jobs, by = c("host", "indice")) |>
  filter(memoria == "pinned", direcao == "H2D", k == 1, bytes %in% c(1024, 268435456)) |>
  mutate(host = factor(host, levels = ordem_hw),
         valor = ifelse(bytes == 1024, ms * 1000, ms),
         painel = factor(ifelse(bytes == 1024, "1 KiB (µs)", "256 MiB (ms)"), c("1 KiB (µs)", "256 MiB (ms)")))
p <- ggplot(x, aes(host, valor)) +
  geom_boxplot(outlier.size = .4, outlier.alpha = .4, fill = "grey85") +
  facet_wrap(~ painel, scales = "free_y", ncol = 2) +
  scale_y_continuous(limits = c(0, NA), expand = expansion(mult = c(0, .05))) +
  labs(x = "host (do pior para o melhor enlace PCIe)", y = "tempo de uma transferência",
       caption = legenda("CPU→GPU, pinned, 1 chamada; todas as repetições dos jobs aprovados. Caixa = Q1 a Q3; traço = mediana; pontos = além de 1,5·IQR (não excluídos).", largura = 95)) +
  tema_cmp223(11) + theme(axis.text.x = element_text(angle = 45, hjust = 1))
ggsave(file.path(fig, "F3-boxplot-hosts.pdf"), p, width = 10, height = 4, device = cairo_pdf)
ggsave(file.path(fig, "F3-boxplot-hosts.png"), p, width = 10, height = 4, dpi = 170)
cat("F3 ok:", nrow(x), "medidas\n")
