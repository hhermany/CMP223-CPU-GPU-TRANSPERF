# F1d: o J de cada configuração (fixado pelo piloto P20 e registrado no plano) e o que a campanha final entregou.
# Substitui no relatório a fig-dimensionamento (analysis/figuras_relatorio.R), que rotulava as barras com a meta da
# campanha de 28/10 (auditoria de 10/12: o texto usa a campanha final). Barra = J do plano; cor = estimando que fixou o J;
# rótulo = jobs aprovados e condições na meta (IC95% de até ±5% da média), só com os jobs aprovados da campanha final.
# Uso: Rscript entrega-e3/R/dimensionamento.R <plano.json> <piloto mediana-resumo.json> <precisao-por-host.csv> <hardware.csv> <saida-figuras>
suppressMessages({library(readr); library(dplyr); library(ggplot2); library(jsonlite)})
source(file.path(dirname(sub("--file=", "", grep("--file=", commandArgs(FALSE), value = TRUE))), "tema.R"))
a <- commandArgs(trailingOnly = TRUE)
plano <- fromJSON(a[1]); piloto <- fromJSON(a[2]); prec <- read_csv(a[3], show_col_types = FALSE)
hw <- read_csv(a[4], show_col_types = FALSE) |> select(host, gpu); fig <- a[5]
num <- function(x) formatC(x, format = "d", big.mark = ".", decimal.mark = ",")
J <- unlist(plano$J_per_platform)
d <- tibble(host = names(J), J = as.integer(J)) |>
  inner_join(piloto |> transmute(host = node, J_media_conservador), by = "host") |>
  inner_join(prec |> select(host, J_aprovados, na_meta, condicoes), by = "host") |>
  inner_join(hw, by = "host")
stopifnot(nrow(d) == 11, all(d$condicoes == 160))
d <- d |> mutate(def = ifelse(J == J_media_conservador, "média das médias de job", "mediana por job"),
                 rotulo = factor(paste0(toupper(substr(host, 1, 1)), substring(host, 2), " · ", gpu),
                                 levels = (paste0(toupper(substr(host, 1, 1)), substring(host, 2), " · ", gpu))[order(J)]),
                 txt = paste0("J = ", J, " · ", J_aprovados, " aprovados · ", na_meta, "/160 na meta",
                              ifelse(J_media_conservador > J, paste0("  (média: ", num(J_media_conservador), ")"), "")))
p <- ggplot(d, aes(J, rotulo, fill = def)) + geom_col(width = 0.68) +
  geom_vline(xintercept = 20, linetype = 2, colour = "grey35") +
  geom_text(aes(x = pmax(J, 20) + 1.5, label = txt), hjust = 0, size = 2.7, colour = "grey15") +   # depois do tracejado do piloto
  scale_x_continuous(limits = c(0, 250), breaks = c(0, 20, 50, 100), expand = c(0, 0)) +
  scale_fill_manual(values = c("média das médias de job" = COR_AZUL, "mediana por job" = COR_LARANJA), name = "J fixado por:") +
  labs(x = "J do plano (jobs de 30 repetições); tracejado: piloto de 20 jobs", y = NULL) +
  # Legenda no canto vazio do painel e título do eixo alinhado à escala (autor, 12/12: a legenda abaixo parecia descentrada,
  # porque o painel se estende à direita para caber os rótulos).
  tema_cmp223(10) + theme(panel.grid.major.y = element_blank(), panel.grid.minor = element_blank(),
                          legend.position = c(0.985, 0.04), legend.justification = c(1, 0), legend.direction = "vertical",
                          legend.background = element_rect(fill = "white", colour = "grey80", linewidth = .3),
                          axis.title.x = element_text(hjust = 0))
ggsave(file.path(fig, "F1d-dimensionamento.pdf"), p, width = 6.5, height = 4.2, device = cairo_pdf)
ggsave(file.path(fig, "F1d-dimensionamento.png"), p, width = 6.5, height = 4.2, dpi = 200)
cat("DIMENSIONAMENTO_OK", sum(d$na_meta), "de", 160 * nrow(d), "na meta\n")
