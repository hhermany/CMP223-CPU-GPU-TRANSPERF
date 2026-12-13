# F2 e decisão média × mediana (Aula 20, Jain cap. 12): antes de resumir por uma média, olhar a forma das
# medidas (histograma) e aplicar os três critérios: tipo da variável, significado do total e forma.
# Uso: Rscript entrega-e3/R/histogramas.R <dir-verificacao> <hardware.csv> <dir-tabelas> <dir-figuras>
suppressMessages({library(readr); library(dplyr); library(ggplot2)})
source(file.path(dirname(sub("--file=", "", grep("--file=", commandArgs(FALSE), value = TRUE))), "tema.R"))
a <- commandArgs(trailingOnly = TRUE); ver <- a[1]; ordem_hw <- read_csv(a[2], show_col_types = FALSE)$host
tab <- a[3]; fig <- a[4]
jobs <- read_csv(file.path(ver, "verificacao-jobs.csv"), show_col_types = FALSE) |> filter(!reprovado) |> select(host, indice)
am <- read_csv(file.path(ver, "verificacao-amostras.csv.gz"), show_col_types = FALSE) |>
  semi_join(jobs, by = c("host", "indice")) |> mutate(us = ms * 1000)
# F2: medidas brutas (todas as repetições dos jobs aprovados) no recorte da figura central, nos dois extremos de tamanho.
x <- am |> filter(memoria == "pinned", direcao == "H2D", k == 1, bytes %in% c(1024, 268435456)) |>
  mutate(host = factor(host, levels = ordem_hw), tamanho = factor(ifelse(bytes == 1024, "1 KiB", "256 MiB"), c("1 KiB", "256 MiB")))
lin <- x |> group_by(host, tamanho) |> summarise(media = mean(us), mediana = median(us), .groups = "drop")
# Eixo x a partir de zero (regra dos eixos; checklist da Aula 19: origem em (0, 0)). Só a cauda acima do quantil 99,5%
# do próprio host fica fora do painel, para que poucos valores extremos não esmaguem o resto. Nada é excluído: média e
# mediana usam todas as medidas, e o número acima da janela está escrito em cada painel.
jan <- x |> group_by(host, tamanho) |> summarise(lo = 0, hi = quantile(us, .995),
  fora = sum(us > quantile(us, .995)), n = n(), .groups = "drop")
xw <- x |> inner_join(jan, by = c("host", "tamanho")) |> filter(us >= lo, us <= hi)
lin <- lin |> inner_join(jan, by = c("host", "tamanho"))
# F2 (refeita em 12/12 a pedido do autor): os 22 histogramas (11 hosts × 1 KiB e 256 MiB), cada host com o par lado a
# lado. O eixo x é a diferença de cada medida para a mediana do próprio host, em µs: o zero está no eixo (é a mediana),
# a grandeza continua sendo tempo medido, e a forma (cauda, dois picos) fica visível. Com o tempo absoluto e o eixo em
# zero, a dispersão (1% a 5% do tempo) virava um risco encostado na borda e, em 256 MiB, uma barra só. Mesma lógica da
# comparação por diferença (B − A) das Aulas 21 e 22. O valor da mediana vai no rótulo do painel.
hwt <- read_csv(a[2], show_col_types = FALSE)
cap1 <- function(h) paste0(toupper(substr(h, 1, 1)), substring(h, 2))
num <- function(v, d) format(round(v, d), nsmall = d, decimal.mark = ",", big.mark = ".", trim = TRUE)
dv <- x |> group_by(host, tamanho) |> mutate(med = median(us), d = us - med) |> ungroup()
jd <- dv |> group_by(host, tamanho) |> summarise(med = med[1], lo = quantile(d, .005), hi = quantile(d, .995), n = n(),
        fora = sum(d < lo | d > hi), media = mean(d), .groups = "drop") |>
  mutate(rotmed = ifelse(tamanho == "1 KiB", paste(num(med, 2), "µs"), paste(num(med / 1000, 2), "ms")),
         painel = sprintf("%s\n%s\n%s", cap1(as.character(host)), tamanho, rotmed))   # mediana do host (o texto diz)
niv <- unlist(lapply(ordem_hw, function(h) jd$painel[jd$host == h][order(jd$tamanho[jd$host == h])]))
jd <- jd |> mutate(painel = factor(painel, niv))
# 40 classes entre os quantis 0,5% e 99,5% da diferença; as medidas fora dessa janela (1% do total) entram nas
# estatísticas e são contadas na legenda, não no desenho.
cls <- dv |> inner_join(select(jd, host, tamanho, lo, hi, n, painel), by = c("host", "tamanho")) |> filter(d >= lo, d <= hi) |>
  group_by(painel) |> group_modify(function(z, k) {
    br <- seq(z$lo[1], z$hi[1], length.out = 41); h <- hist(z$d, breaks = br, plot = FALSE)
    tibble(x0 = head(br, -1), x1 = tail(br, -1), frac = h$counts / z$n[1]) }) |> ungroup()
p <- ggplot(cls) + geom_rect(aes(xmin = x0, xmax = x1, ymin = 0, ymax = frac), fill = "grey55", colour = "white", linewidth = .15) +
  geom_vline(data = jd, aes(xintercept = 0, colour = "mediana", linetype = "mediana"), linewidth = .8) +
  geom_vline(data = jd, aes(xintercept = media, colour = "média", linetype = "média"), linewidth = .8) +
  facet_wrap(~painel, ncol = 6, scales = "free") + expand_limits(x = 0, y = 0) +   # 6 colunas: 1 KiB e 256 MiB de três hosts por linha; cabe numa página com o texto (autor, 13/12)
  scale_x_continuous(breaks = function(l) { for (n in 2:5) { b <- pretty(l, n = n); b <- b[b >= l[1] & b <= l[2]]; if (length(b) >= 2) break }; if (length(b) >= 3 && max(nchar(format(abs(b), trim = TRUE))) >= 3) { st <- diff(b)[1]; k <- b[abs(b / (2 * st) - round(b / (2 * st))) < 1e-9]; if (length(k) >= 2) b <- k }; b }, labels = scales::label_number(decimal.mark = ",", big.mark = ".", style_positive = "none")) +
  scale_y_continuous(expand = expansion(mult = c(0, .06)), breaks = function(l) pretty(c(0, l[2]), n = 2), labels = scales::label_percent(accuracy = 1)) +
  scale_colour_manual(values = c("média" = COR_VERMELHAO, "mediana" = COR_AZUL), name = NULL) +
  scale_linetype_manual(values = c("média" = "solid", "mediana" = "22"), name = NULL) +
  labs(x = "diferença de cada medida para a mediana do host (µs)", y = "fração das medidas por classe",
       caption = legenda(sprintf("%d das %s medidas (1%%) ficam fora do desenho, não das estatísticas.", sum(jd$fora), num(sum(jd$n), 0)), largura = 100)) +
  tema_cmp223(9.5) +
  theme(legend.position = "top", legend.key.width = unit(24, "pt"), legend.text = element_text(size = rel(0.95)),
        strip.background = element_rect(fill = "grey92", colour = NA), strip.text = element_text(size = rel(0.74), lineheight = 1.05, margin = margin(3, 0, 3, 0)),
        panel.grid.minor = element_blank(), axis.text = element_text(size = rel(0.85)), axis.title = element_text(size = rel(0.9)),
        panel.spacing.x = unit(10, "pt"), panel.spacing.y = unit(6, "pt"))
ggsave(file.path(fig, "F2-histogramas-media-mediana.pdf"), p, width = 7.2, height = 5.8, device = cairo_pdf)
ggsave(file.path(fig, "F2-histogramas-media-mediana.png"), p, width = 7.2, height = 5.8, dpi = 200)
# F2s: versão para slide, 4 hosts (os três líderes do recorte central e um com dois picos), letras maiores.
xs <- xw |> filter(host %in% c("poti2", "grace2", "sirius", "hype5")) |> mutate(host = droplevels(host))
ls <- lin |> filter(host %in% levels(xs$host))
ps <- ggplot(xs, aes(us, weight = 1 / n)) + geom_histogram(bins = 40, fill = "grey55") +
  geom_vline(data = ls, aes(xintercept = media, colour = "média"), linewidth = .7) +
  geom_vline(data = ls, aes(xintercept = mediana, colour = "mediana"), linewidth = .7, linetype = "dashed") +
  facet_wrap(tamanho ~ host, scales = "free", ncol = 4) +
  expand_limits(x = 0) + scale_x_continuous(expand = expansion(mult = c(0, .03))) +
  scale_y_continuous(limits = c(0, NA), expand = expansion(mult = c(0, .05))) +
  scale_colour_manual(values = c("média" = COR_VERMELHAO, "mediana" = COR_AZUL)) +
  labs(x = "tempo de uma transferência (µs)", y = "fração das medidas", colour = NULL) +
  tema_cmp223(15) + theme(legend.position = "top", axis.text.x = element_text(angle = 45, hjust = 1))
ggsave(file.path(fig, "F2s-histogramas-slide.png"), ps, width = 12, height = 5, dpi = 170)
# Sensibilidade à largura das classes (Aula 19: a largura da classe pode esconder ou criar picos): 1 KiB, 20 e 80 classes.
sens <- bind_rows(xw |> filter(tamanho == "1 KiB") |> mutate(classes = "20 classes"),
                  xw |> filter(tamanho == "1 KiB") |> mutate(classes = "80 classes")) |>
  mutate(host = factor(paste0(toupper(substr(host, 1, 1)), substring(host, 2)),
                       levels = paste0(toupper(substr(levels(factor(host)), 1, 1)), substring(levels(factor(host)), 2))))
ps2 <- ggplot(mapping = aes(us, weight = 1 / n)) +
  geom_histogram(data = filter(sens, classes == "20 classes"), bins = 20, fill = "grey55") +
  geom_histogram(data = filter(sens, classes == "80 classes"), bins = 80, fill = "grey55") +
  facet_wrap(host ~ classes, ncol = 4, scales = "free", labeller = labeller(.multi_line = FALSE)) + expand_limits(x = 0) + scale_x_continuous(expand = expansion(mult = c(0, .03))) +
  scale_y_continuous(limits = c(0, NA), expand = expansion(mult = c(0, .05))) +
  labs(x = "tempo de uma cópia de 1 KiB (µs)", y = "fração das medidas",
       caption = legenda("Mesmas medidas da F2 (pinned, CPU→GPU, K = 1, jobs aprovados) com 20 e 80 classes; altura = fração das medidas do host (0 a 1). Um pico que aparece numa largura e some na outra não sustenta conclusão.", largura = 95)) +
  tema_cmp223(8) + theme(strip.text = element_text(margin = margin(1, 0, 1, 0)), panel.spacing.y = unit(3, "pt"))
# Uma linha por host e uma coluna por largura (03/12): legível na largura de uma página do material complementar.
ggsave(file.path(fig, "F2c-histogramas-sensibilidade-classes.pdf"), ps2, width = 7.2, height = 7.4, device = cairo_pdf)   # quatro colunas: ocupa a largura da página como as demais (autor, 13/12)
ggsave(file.path(fig, "F2c-histogramas-sensibilidade-classes.png"), ps2, width = 7.2, height = 7.4, dpi = 150)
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
# F2z: EXCEÇÃO DECLARADA à regra da origem em zero (checklist da Aula 19: "Origin is (0, 0), if not it should be
# clearly justified"). Só no material complementar e só para a pergunta da forma: em 256 MiB a dispersão é menor que 1%
# do tempo, e com o eixo em zero cada histograma vira uma barra (F2). Para ver se há dois picos (hype5, cidia, draco3),
# o eixo x vai do quantil 0,5% ao 99,5% do host, e a legenda diz isso. Nenhuma comparação entre hosts é feita aqui:
# cada painel tem a própria escala.
z0 <- x |> filter(tamanho == "256 MiB", host %in% c("draco3", "cidia", "hype5")) |> mutate(host = droplevels(host)) |>
  group_by(host) |> mutate(dentro = us >= quantile(us, .005) & us <= quantile(us, .995)) |> ungroup()
# R-008: base declarada em cada painel: J (jobs aprovados), n (medidas) e quantas ficaram abaixo e acima da janela.
cont <- z0 |> group_by(host) |> summarise(J = n_distinct(indice), n = n(), abaixo = sum(us < quantile(us, .005)),
                                          acima = sum(us > quantile(us, .995)), .groups = "drop") |>
  mutate(rotulo = sprintf("J = %d jobs, n = %d\nfora da janela: %d abaixo, %d acima", J, n, abaixo, acima))
write_csv(cont, file.path(tab, "F2z-contagens-janela.csv"))
xz <- z0 |> filter(dentro) |> left_join(select(cont, host, n), by = "host")   # n = todas as medidas do host
# R-009: sensibilidade à largura das classes também em 256 MiB (20, 60 e 80 classes), como a regra 5 pede.
pz <- function(classes) ggplot(xz, aes(us / 1000, weight = 1 / n)) + geom_histogram(bins = classes, fill = "grey55") +
  geom_text(data = cont, aes(x = Inf, y = Inf, label = rotulo), hjust = 1.03, vjust = 1.15, size = 2.3, inherit.aes = FALSE) +
  facet_wrap(~host, scales = "free", ncol = 3) +
  scale_y_continuous(limits = c(0, NA), expand = expansion(mult = c(0, .25))) +
  labs(x = "tempo de uma cópia de 256 MiB (ms) — eixo NÃO começa em zero", y = "fração das medidas",
       subtitle = sprintf("%d classes", classes),
       caption = legenda("Exceção declarada à origem em zero: com o eixo em zero (F2) cada painel é uma barra, porque a dispersão",
                       "é menor que 1% do tempo.\nAqui o eixo vai do quantil 0,5% ao 99,5% do host, só para ver a forma (dois picos?).",
                       "Pinned, CPU→GPU, K = 1, jobs aprovados; nada é excluído das estatísticas.",
                       "Escala própria por host: não compare hosts por esta figura.", largura = 110)) +
  tema_cmp223(9)
ggsave(file.path(fig, "F2z-histogramas-256MiB-forma.pdf"), pz(60), width = 10, height = 3.7, device = cairo_pdf)
ggsave(file.path(fig, "F2z-histogramas-256MiB-forma.png"), pz(60), width = 10, height = 3.7, dpi = 170)
cairo_pdf(file.path(fig, "F2zc-histogramas-256MiB-sensibilidade-classes.pdf"), width = 10, height = 3.7, onefile = TRUE)
for (cl in c(20, 80)) print(pz(cl) + labs(subtitle = sprintf("%d classes (sensibilidade; a F2z usa 60)", cl)))
invisible(dev.off())
