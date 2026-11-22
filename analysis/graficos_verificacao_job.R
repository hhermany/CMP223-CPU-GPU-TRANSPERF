# Gráficos de verificação de um job (Aula 22; anotação de 18/11: "adicionar ao workflow a geração de gráficos em R
# para já validar se o experimento deve ser considerado ou não"). Roda no fim de cada job, dentro do workload.
#
# Uso: Rscript graficos_verificacao_job.R <transfer.csv> <warmup-rounds.csv|-> <saida-sem-extensao> <titulo> <decisao>
#   <decisao>: resultado das regras R1/R2 (scripts/verificar_medidas.py), escrito na figura.
#
# Regra dos eixos (docs/regras/graficos-e-estatistica.md): a grandeza medida (tempo, em µs) no eixo, e todo eixo de
# grandeza não negativa começa em zero. Sem desvio relativo, sem posição negativa.
# Quatro condições fixas (as mesmas em todos os jobs; R-010), uma por coluna; quatro gráficos por condição:
#   sequência (tempo por execução; aquecimento em vermelho nas primeiras execuções), lag 1, histograma e QQ contra a
#   normal ajustada (quantis em µs nos dois eixos). R1/R2 continuam calculadas sobre as 160 condições.
suppressMessages({library(readr); library(dplyr); library(tidyr); library(ggplot2); library(grid)})
# R-012: tema e legenda comuns do projeto (entrega-e3/R/tema.R, copiado para o snapshot junto deste script).
.aqui <- dirname(sub("--file=", "", grep("--file=", commandArgs(FALSE), value = TRUE)))
source(file.path(.aqui, "..", "entrega-e3", "R", "tema.R"))

a <- commandArgs(trailingOnly = TRUE)
stopifnot(length(a) == 5)
le <- function(f) read_csv(f, show_col_types = FALSE, progress = FALSE)
formal <- le(a[1]) %>% mutate(fase = "formal")
dados <- if (a[2] != "-" && file.exists(a[2])) bind_rows(le(a[2]) %>% mutate(fase = "aquecimento"), formal) else formal
R <- sum(unique(dados$repetition) <= 0)

rotulo <- function(b) ifelse(b >= 2^20, paste(b / 2^20, "MiB"), paste(b / 2^10, "KiB"))
escolha <- tibble(host_memory = c("pinned", "pinned", "pinned", "pageable"),
                  bytes = c(1024, 1048576, 268435456, 268435456),
                  direction = c("H2D", "H2D", "H2D", "D2H"), k = 1)
dfgg <- dados %>%
  semi_join(escolha, by = c("host_memory", "bytes", "direction", "k")) %>%
  mutate(us = 1000 * elapsed_ms,
         execucao = repetition + R,  # aquecimento = execuções 1..R; formais = R+1..R+N
         condicao = factor(paste(host_memory, ifelse(direction == "H2D", "CPU→GPU", "GPU→CPU"), rotulo(bytes), "K=1"),
                           levels = paste(escolha$host_memory, ifelse(escolha$direction == "H2D", "CPU→GPU", "GPU→CPU"),
                                          rotulo(escolha$bytes), "K=1"))) %>%
  arrange(condicao, execucao)
formais <- filter(dfgg, fase == "formal")
cores <- c(aquecimento = "#C60000", formal = "#1E1E1E")
tema <- tema_cmp223(8) + theme(legend.position = "none", plot.title = element_text(size = 9, face = "bold", hjust = 0.5),
                               strip.text = element_text(size = 7))
# R-010: as quatro condições são fixas e as mesmas em todo job; a figura mostra evidência, não decide.
rodape <- legenda("Quatro condições fixas, as mesmas em todo job: pinned CPU→GPU com 1 KiB, 1 MiB e 256 MiB, e pageable GPU→CPU com",
                  "256 MiB, todas com K = 1. A decisão R1/R2 escrita no topo é calculada sobre as 160 condições por",
                  "scripts/verificar_medidas.py; estes gráficos mostram a evidência dessas quatro e não decidem nada.",
                  "Eixos de tempo a partir de zero.", largura = 120)
zero <- list(expand_limits(x = 0, y = 0), scale_x_continuous(expand = expansion(mult = c(0, .04))),
             scale_y_continuous(expand = expansion(mult = c(0, .04))))
painel <- function(g) g + facet_wrap(~condicao, nrow = 1, scales = "free") + zero + tema

g1 <- painel(ggplot(dfgg, aes(execucao, us, colour = fase)) + geom_point(size = .8) +
  scale_colour_manual(values = cores) +
  labs(title = sprintf("Sequência: nível e espalhamento constantes? (vermelho: %d passadas de aquecimento, fora dos dados)", R),
       x = "execução no job", y = "tempo de uma cópia (µs)"))
lagdf <- formais %>% group_by(condicao) %>% mutate(anterior = lag(us)) %>% ungroup() %>% filter(!is.na(anterior))
g2 <- painel(ggplot(lagdf, aes(anterior, us)) + geom_point(size = .8) +
  labs(title = "Lag 1: nuvem sem estrutura? (só medidas formais)", x = "tempo na repetição anterior (µs)",
       y = "tempo nesta repetição (µs)"))
g3 <- painel(ggplot(formais, aes(us)) + geom_histogram(bins = 30, fill = "grey40", boundary = 0) +
  labs(title = "Histograma das medidas formais (30 classes)", x = "tempo de uma cópia (µs)", y = "medidas"))
qq <- formais %>% group_by(condicao) %>% arrange(us, .by_group = TRUE) %>%
  mutate(teorico = qnorm(ppoints(n()), mean(us), sd(us))) %>% ungroup()
g4 <- painel(ggplot(qq, aes(teorico, us)) + geom_abline(colour = "#C60000") + geom_point(size = .8) +
  labs(title = "QQ contra a normal ajustada: pontos sobre a reta?", x = "quantil da normal ajustada (µs)",
       y = "quantil medido (µs)"))

desenha <- function() {
  grid.newpage()
  pushViewport(viewport(layout = grid.layout(6, 1, heights = unit(c(.07, .21, .21, .21, .21, .09), "npc"))))
  grid.text(a[4], y = .72, gp = gpar(fontsize = 11, fontface = "bold"), vp = viewport(layout.pos.row = 1))
  grid.text(a[5], y = .25, gp = gpar(fontsize = 10, col = if (grepl("REPROVADO", a[5])) "#C60000" else "#1E1E1E"),
            vp = viewport(layout.pos.row = 1))
  for (i in 1:4) print(list(g1, g2, g3, g4)[[i]], vp = viewport(layout.pos.row = i + 1))
  grid.text(rodape, y = .5, gp = gpar(fontsize = 8, lineheight = 1.2), vp = viewport(layout.pos.row = 6))
}
pdf(paste0(a[3], ".pdf"), width = 11, height = 11); desenha(); invisible(dev.off())
png(paste0(a[3], ".png"), width = 1650, height = 1650, res = 150); desenha(); invisible(dev.off())
write_csv(dfgg %>% select(condicao, fase, repetition, execucao, us), paste0(a[3], "-condicoes.csv"))
cat("graficos_ok", a[3], "\n")
