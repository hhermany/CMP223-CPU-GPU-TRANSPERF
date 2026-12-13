# Figura da alocação de variação para o relatório (autor, 13/12: "não entendi essa barra azul"), a partir de
# modelo-alocacao-variacao.csv (modelo.R). Mesmo cálculo (Jain, cap. 18; Aula 25): soma de quadrados de cada grupo de
# termos sobre o log das médias de job, modelo saturado B × M × D × K por host. Mudanças só de apresentação: nomes dos
# hosts como no resto do texto, na ordem do enlace; nome de cada fator escrito por extenso na legenda; a porcentagem
# escrita dentro de cada faixa com 4% ou mais, para não depender de ler o eixo.
# Uso: Rscript entrega-e3/R/alocacao_fig.R <dir-tabelas> <hardware.csv> <dir-figuras>
suppressMessages({library(readr); library(dplyr); library(ggplot2)})
source(file.path(dirname(sub("--file=", "", grep("--file=", commandArgs(FALSE), value = TRUE))), "tema.R"))
a <- commandArgs(trailingOnly = TRUE)
al <- read_csv(file.path(a[1], "modelo-alocacao-variacao.csv"), show_col_types = FALSE)
hw <- read_csv(a[2], show_col_types = FALSE); ordem <- hw$host[order(hw$hardware_order)]
cap <- function(h) paste0(toupper(substr(h, 1, 1)), substring(h, 2))
niv <- c("B: tamanho total", "K: número de chamadas", "interação B × K", "M, D e suas interações", "resíduo (entre jobs)")
g <- al |> transmute(host, frac_B, frac_K, frac_BK, frac_MD_todos, frac_residuo) |>
  tidyr::pivot_longer(-host, names_to = "t", values_to = "f") |>
  mutate(termo = factor(niv[match(t, c("frac_B", "frac_K", "frac_BK", "frac_MD_todos", "frac_residuo"))], levels = rev(niv)),
         host = factor(host, levels = rev(ordem)), pct = 100 * f) |>
  group_by(host) |> arrange(desc(termo), .by_group = TRUE) |> mutate(x = cumsum(pct) - pct / 2) |> ungroup()
cores <- setNames(c(COR_AZUL, COR_LARANJA, COR_AZUL_CLARO, COR_ROXO, "grey80"), niv)
p <- ggplot(g, aes(pct, host, fill = termo)) + geom_col(width = .72, colour = "white", linewidth = .25) +
  geom_text(data = g |> filter(pct >= 4), aes(x = x, label = paste0(formatC(pct, format = "f", digits = 0), "%")),
            size = 6.2 / .pt, colour = ifelse(g$termo[g$pct >= 4] == niv[1], "white", "grey10")) +
  scale_fill_manual(values = cores, breaks = niv, name = NULL) +
  scale_y_discrete(labels = function(h) cap(h)) +
  scale_x_continuous(limits = c(0, 100.5), breaks = seq(0, 100, 25), expand = c(0, 0)) +
  labs(x = "parte da variação de log(tempo) explicada por cada termo (%)", y = NULL) +
  guides(fill = guide_legend(nrow = 2, byrow = TRUE)) +
  tema_cmp223(8) + theme(panel.grid.major.y = element_blank(), panel.grid.minor = element_blank(),
                         legend.text = element_text(size = 7), legend.key.size = unit(3, "mm"))
ggsave(file.path(a[3], "M7-alocacao-variacao.pdf"), p, width = 5.4, height = 3.4, device = cairo_pdf)
ggsave(file.path(a[3], "M7-alocacao-variacao.png"), p, width = 5.4, height = 3.4, dpi = 200)
cat("ALOCACAO_FIG_OK\n")
