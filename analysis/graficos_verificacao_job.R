# Gráficos de verificação de um job (Aula 22; anotação de 18/11: "adicionar ao workflow a geração de gráficos em R
# para já validar se o experimento deve ser considerado ou não"). Roda no fim de cada job, dentro do workload.
#
# Uso: Rscript graficos_verificacao_job.R <transfer.csv> <warmup-rounds.csv|-> <saida-sem-extensao> <titulo> <decisao>
#   <decisao>: texto com o resultado das regras R1/R2 (calculado por scripts/verificar_medidas.py), escrito na figura.
#
# Uma medida é comparada com a mediana da própria condição no mesmo job: desvio = (t - mediana) / mediana, em %.
# Assim as 160 condições, com tempos de 1 µs a 10 ms, cabem no mesmo gráfico. É verificação, não resultado:
# o resultado continua em tempo, com eixo a partir de zero.
#
# Painéis (Aula 22): sequência, lag, histograma, QQ normal; e o perfil por repetição, que mostra o aquecimento
# (repetições <= 0 vêm de warmup-rounds.csv e ficam fora dos dados formais).
suppressMessages({library(readr); library(dplyr); library(tidyr); library(ggplot2); library(grid)})

a <- commandArgs(trailingOnly = TRUE)
stopifnot(length(a) == 5)
le <- function(f) read_csv(f, show_col_types = FALSE, progress = FALSE)
formal <- le(a[1]) %>% mutate(fase = "formal")
dados <- if (a[2] != "-" && file.exists(a[2])) bind_rows(formal, le(a[2]) %>% mutate(fase = "aquecimento")) else formal
C <- n_distinct(formal %>% select(host_memory, bytes, k, direction))

# Tabela tidy: uma linha por medida, com posição na execução e desvio da mediana formal da condição.
dfgg <- dados %>%
  group_by(host_memory, bytes, k, direction) %>%
  mutate(mediana = median(elapsed_ms[fase == "formal"]),
         desvio = 100 * (elapsed_ms - mediana) / mediana) %>%
  ungroup() %>%
  mutate(posicao = (repetition - 1) * C + condition_order) %>%
  arrange(posicao)

lim <- quantile(dfgg$desvio[dfgg$fase == "formal"], c(.005, .995))
fora <- sum(dfgg$fase == "formal" & (dfgg$desvio < lim[1] | dfgg$desvio > lim[2]))
cores <- c(formal = "#1E1E1E", aquecimento = "#C60000")
tema <- theme_bw(base_size = 9) + theme(legend.position = "bottom", plot.title = element_text(size = 9, face = "bold"))

g1 <- ggplot(dfgg, aes(posicao, desvio, colour = fase)) +
  geom_hline(yintercept = 0, colour = "grey60") +
  geom_point(size = .3, alpha = .25) +
  geom_smooth(data = filter(dfgg, fase == "formal"), method = "loess", formula = y ~ x, se = FALSE,
              colour = "#C60000", linewidth = .6) +
  coord_cartesian(ylim = lim) + scale_colour_manual(values = cores) +
  labs(title = "Sequência: nível e espalhamento constantes?", x = "posição na execução (aquecimento < 0)",
       y = "desvio da mediana da condição (%)", colour = NULL) + tema

lagdf <- dfgg %>% filter(fase == "formal") %>% arrange(host_memory, bytes, k, direction, repetition) %>%
  group_by(host_memory, bytes, k, direction) %>% mutate(anterior = lag(desvio)) %>% ungroup() %>%
  filter(!is.na(anterior))
g2 <- ggplot(lagdf, aes(anterior, desvio)) + geom_point(size = .3, alpha = .25) +
  coord_cartesian(xlim = lim, ylim = lim) +
  labs(title = "Lag 1: nuvem sem estrutura?", x = "desvio na repetição anterior (%)",
       y = "desvio nesta repetição (%)") + tema

g3 <- ggplot(filter(dfgg, fase == "formal", desvio >= lim[1], desvio <= lim[2]), aes(desvio)) +
  geom_histogram(bins = 40, fill = "grey40") +
  labs(title = sprintf("Histograma: %d medidas fora de 0,5%%-99,5%%", fora),
       x = "desvio da mediana da condição (%)", y = "medidas") + tema

g4 <- ggplot(filter(dfgg, fase == "formal"), aes(sample = desvio)) + stat_qq(size = .3, alpha = .25) +
  stat_qq_line(colour = "#C60000") + coord_cartesian(ylim = lim) +
  labs(title = "QQ normal", x = "quantil teórico", y = "desvio (%)") + tema

dfsum <- dfgg %>% group_by(fase, repetition) %>%
  summarise(media = mean(desvio), ep = sd(desvio) / sqrt(n()), .groups = "drop")
g5 <- ggplot(dfsum, aes(repetition, media, colour = fase)) +
  geom_hline(yintercept = 0, colour = "grey60") +
  geom_errorbar(aes(ymin = media - 2 * ep, ymax = media + 2 * ep), width = .3) + geom_point(size = 1) +
  scale_colour_manual(values = cores) +
  labs(title = "Perfil por repetição: aquecimento (<= 0) e formais", x = "repetição",
       y = "desvio médio (%), ± 2 EP", colour = NULL) + tema

desenha <- function() {
  grid.newpage()
  pushViewport(viewport(layout = grid.layout(3, 3, heights = unit(c(.09, .455, .455), "npc"))))
  grid.text(a[4], y = .7, gp = gpar(fontsize = 11, fontface = "bold"), vp = viewport(layout.pos.row = 1, layout.pos.col = 1:3))
  grid.text(a[5], y = .25, gp = gpar(fontsize = 10, col = if (grepl("REPROVADO", a[5])) "#C60000" else "#1E1E1E"),
            vp = viewport(layout.pos.row = 1, layout.pos.col = 1:3))
  pos <- list(c(2, 1), c(2, 2), c(2, 3), c(3, 1), c(3, 2:3))
  for (i in seq_along(pos)) print(list(g1, g2, g3, g4, g5)[[i]],
                                  vp = viewport(layout.pos.row = pos[[i]][1], layout.pos.col = pos[[i]][-1]))
}
pdf(paste0(a[3], ".pdf"), width = 11, height = 7.5); desenha(); invisible(dev.off())
png(paste0(a[3], ".png"), width = 1650, height = 1125, res = 150); desenha(); invisible(dev.off())
write_csv(dfsum, paste0(a[3], "-perfil-repeticao.csv"))
cat("graficos_ok", a[3], "\n")
