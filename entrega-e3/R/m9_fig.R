# Figura M9 (escolha do modelo) refeita a partir das tabelas que modelo_v5.R grava, sem refazer o ajuste (autor, 13/12:
# legenda descentrada em relação à página e largura diferente das demais figuras). Mesmos dados e mesma leitura da M9
# de modelo_v5.R: erro mediano de previsão nos jobs pares (ponto azul, IC95% por bootstrap de jobs) e a mediana de cada
# configuração host × memória × direção (pontos cinza). Largura de 7,2 in, a mesma das figuras de comparação.
# Uso: Rscript entrega-e3/R/m9_fig.R <dir-tabelas> <dir-figuras>
suppressMessages({library(readr); library(dplyr); library(ggplot2)})
source(file.path(dirname(sub("--file=", "", grep("--file=", commandArgs(FALSE), value = TRUE))), "tema.R"))
a <- commandArgs(trailingOnly = TRUE); tab <- a[1]; fig <- a[2]
virg <- function(x, d = 1) formatC(x, format = "f", digits = d, decimal.mark = ",", big.mark = ".")
fmtn <- function(x) formatC(x, format = "d", big.mark = ".", decimal.mark = ",")
NOME_ESC <- "escolhido: 1ª chamada e seguintes, banda em 5 trechos"
comp <- read_csv(file.path(tab, "modelo-v5-comparacao.csv"), show_col_types = FALSE) |> arrange(parametros)
stopifnot(NOME_ESC %in% comp$modelo)
conf_med <- bind_rows(read_csv(file.path(tab, "modelo-final-comparacao-configuracoes.csv"), show_col_types = FALSE) |>
                        mutate(modelo = ifelse(grepl("^escolhido", modelo), "v4: 3 caminhos, banda em 3 trechos", modelo)),
                      read_csv(file.path(tab, "modelo-v5-por-configuracao.csv"), show_col_types = FALSE) |>
                        filter(campanha == "teste (pares)") |> transmute(modelo = NOME_ESC, host, memoria, direcao, med = erro_mediano))
stopifnot(setequal(unique(conf_med$modelo), comp$modelo))
ord_m <- comp$modelo; pts <- conf_med |> mutate(modelo = factor(modelo, rev(ord_m))); cmp <- comp |> mutate(modelo = factor(modelo, rev(ord_m)))
x_max <- 1.04 * max(100 * pts$med, 100 * cmp$erro_sup, na.rm = TRUE); x_rot <- 1.03 * x_max
pe <- ggplot(pts, aes(100 * med, modelo)) + geom_jitter(height = .15, width = 0, size = 1, alpha = .5, colour = "grey40") +
  geom_errorbarh(data = cmp, aes(y = modelo, xmin = 100 * erro_inf, xmax = 100 * erro_sup), height = .3, colour = COR_AZUL, inherit.aes = FALSE) +
  geom_point(data = cmp, aes(100 * erro_mediano), size = 3, colour = COR_AZUL) +
  geom_text(data = cmp, aes(x = x_rot, y = modelo, label = paste0(virg(100 * erro_mediano), "% · ", fmtn(parametros), " parâmetros")),
            hjust = 0, size = 2.6, inherit.aes = FALSE) +
  scale_x_continuous(expand = expansion(mult = c(0, 0))) + coord_cartesian(xlim = c(0, x_max), clip = "off") +
  labs(x = "erro de previsão nos jobs fora do ajuste (%)", y = NULL) +
  tema_cmp223(8.5) + theme(axis.text = element_text(size = 7.5), axis.title = element_text(size = 8), plot.margin = margin(5, 100, 5, 5))
ggsave(file.path(fig, "M9-escolha-do-modelo.pdf"), pe, width = 7.2, height = 3.2, device = cairo_pdf)
ggsave(file.path(fig, "M9-escolha-do-modelo.png"), pe, width = 7.2, height = 3.2, dpi = 200)
cat("M9_FIG_OK", nrow(comp), "modelos\n")
