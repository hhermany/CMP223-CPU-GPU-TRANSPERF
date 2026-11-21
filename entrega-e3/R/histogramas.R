# F2 e decisão média × mediana (Aula 20, Jain cap. 12): antes de resumir por uma média, olhar a forma das
# medidas (histograma) e aplicar os três critérios: tipo da variável, significado do total e forma.
# Uso: Rscript entrega-e3/R/histogramas.R <dir-verificacao> <hardware.csv> <dir-tabelas> <dir-figuras>
suppressMessages({library(readr); library(dplyr); library(ggplot2)})
a <- commandArgs(trailingOnly = TRUE); ver <- a[1]; ordem_hw <- read_csv(a[2], show_col_types = FALSE)$host
tab <- a[3]; fig <- a[4]
jobs <- read_csv(file.path(ver, "verificacao-jobs.csv"), show_col_types = FALSE) |> filter(!reprovado) |> select(host, indice)
am <- read_csv(file.path(ver, "verificacao-amostras.csv.gz"), show_col_types = FALSE) |>
  semi_join(jobs, by = c("host", "indice")) |> mutate(us = ms * 1000)
# F2: medidas brutas (todas as repetições dos jobs aprovados) no recorte da figura central, nos dois extremos de tamanho.
x <- am |> filter(memoria == "pinned", direcao == "H2D", k == 1, bytes %in% c(1024, 268435456)) |>
  mutate(host = factor(host, levels = ordem_hw), tamanho = factor(ifelse(bytes == 1024, "1 KiB", "256 MiB"), c("1 KiB", "256 MiB")))
lin <- x |> group_by(host, tamanho) |> summarise(media = mean(us), mediana = median(us), .groups = "drop")
p <- ggplot(x, aes(us)) + geom_histogram(bins = 40, fill = "grey55") +
  geom_vline(data = lin, aes(xintercept = media, colour = "média"), linewidth = .5) +
  geom_vline(data = lin, aes(xintercept = mediana, colour = "mediana"), linewidth = .5, linetype = "dashed") +
  facet_wrap(tamanho ~ host, scales = "free", ncol = 11) +
  scale_y_continuous(limits = c(0, NA), expand = expansion(mult = c(0, .05))) +
  scale_colour_manual(values = c("média" = "#b2182b", "mediana" = "#2166ac")) +
  labs(x = "tempo de uma transferência (µs)", y = "número de medidas", colour = NULL,
       title = "Forma das medidas antes de resumir: CPU→GPU, pinned, 1 chamada (todas as repetições dos jobs aprovados)",
       caption = "Linha cheia = média; tracejada = mediana. 40 classes por painel; eixo x próprio de cada host.") +
  theme_bw(base_size = 8) + theme(legend.position = "top", axis.text.x = element_text(angle = 60, hjust = 1))
ggsave(file.path(fig, "F2-histogramas-media-mediana.pdf"), p, width = 16, height = 4.5, device = cairo_pdf)
ggsave(file.path(fig, "F2-histogramas-media-mediana.png"), p, width = 16, height = 4.5, dpi = 170)
# F2s: versão para slide, 4 hosts (os três líderes do recorte central e um com dois picos), letras maiores.
xs <- x |> filter(host %in% c("poti2", "grace2", "sirius", "hype5")) |> mutate(host = droplevels(host))
ls <- lin |> filter(host %in% levels(xs$host))
ps <- ggplot(xs, aes(us)) + geom_histogram(bins = 40, fill = "grey55") +
  geom_vline(data = ls, aes(xintercept = media, colour = "média"), linewidth = .7) +
  geom_vline(data = ls, aes(xintercept = mediana, colour = "mediana"), linewidth = .7, linetype = "dashed") +
  facet_wrap(tamanho ~ host, scales = "free", ncol = 4) +
  scale_y_continuous(limits = c(0, NA), expand = expansion(mult = c(0, .05))) +
  scale_colour_manual(values = c("média" = "#b2182b", "mediana" = "#2166ac")) +
  labs(x = "tempo de uma transferência (µs)", y = "medidas", colour = NULL) +
  theme_bw(base_size = 15) + theme(legend.position = "top", axis.text.x = element_text(angle = 45, hjust = 1))
ggsave(file.path(fig, "F2s-histogramas-slide.png"), ps, width = 12, height = 5, dpi = 170)
# Tabela da decisão com os números de todas as 1.760 combinações host × condição.
rk <- read_csv(file.path(tab, "ranking-host-condicao.csv"), show_col_types = FALSE)
d <- tibble(
  criterio = c("1. Tipo da variável", "2. O total tem significado?", "3. Forma (assimetria)",
               "Consequência no ranking: 1º lugar", "Consequência no ranking: todas as posições", "Decisão"),
  evidencia = c("Tempo de transferência: numérica e contínua (não categórica)",
                "Sim: a soma dos tempos é o tempo total gasto em cópias; pelo Jain, total com significado → média",
                sprintf("Assimetria > 1 (cauda à direita) em %d de %d combinações; mediana da assimetria = %s",
                        sum(rk$assimetria > 1), nrow(rk), format(round(median(rk$assimetria), 2), decimal.mark = ",")),
                sprintf("Mesmo host em 1º pela média e pela mediana em %d de %d condições", 
                        sum(rk$rank == 1 & rk$rank_mediana == 1), n_distinct(paste(rk$memoria, rk$bytes, rk$direcao, rk$k))),
                sprintf("Mesma posição pela média e pela mediana em %d de %d combinações", sum(rk$rank == rk$rank_mediana), nrow(rk)),
                "Média por job como estimativa principal, com IC95%; mediana mostrada junto e diferenças declaradas"))
write_csv(d, file.path(tab, "decisao-media-mediana.csv"))
writeLines(c("% Gerado por entrega-e3/R/histogramas.R (Aula 20: tipo, significado do total, forma).",
             "\\begin{tabular}{lp{0.62\\linewidth}}", "\\toprule", "Critério & Evidência nos dados \\\\ \\midrule",
             paste0(d$criterio, " & ", gsub("%", "\\\\%", d$evidencia), " \\\\"), "\\bottomrule", "\\end{tabular}"),
           file.path(tab, "decisao-media-mediana.tex"))
print(d$evidencia)
