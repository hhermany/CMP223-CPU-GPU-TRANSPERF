# Item 5 (Aula 22): réplicas sem efeito de aquecimento. A verificação mostrou mais medidas extremas na 1ª
# repetição de cada condição (5,4% contra ~2,9%), apesar dos 5 aquecimentos do benchmark.
# Análise de sensibilidade, decidida antes de olhar o efeito no ranking: refazer médias, IC e ranking SEM a 1ª
# repetição e comparar com o resultado principal (com todas as 30). Nada é apagado: as duas versões ficam.
# "Medida extrema" = acima de Q3 + 3·IQR das medidas da mesma condição no mesmo job (mesma regra da verificação).
# Uso: Rscript entrega-e3/R/aquecimento.R <dir-verificacao> <dir-tabelas> <dir-figuras>
suppressMessages({library(readr); library(dplyr); library(ggplot2)})
source(file.path(dirname(sub("--file=", "", grep("--file=", commandArgs(FALSE), value = TRUE))), "tema.R"))
a <- commandArgs(trailingOnly = TRUE); ver <- a[1]; tab <- a[2]; fig <- a[3]
jobs <- read_csv(file.path(ver, "verificacao-jobs.csv"), show_col_types = FALSE) |> filter(!reprovado) |> select(host, indice)
am <- read_csv(file.path(ver, "verificacao-amostras.csv.gz"), show_col_types = FALSE) |>
  semi_join(jobs, by = c("host", "indice")) |> mutate(us = ms * 1000)
cel <- c("host", "indice", "memoria", "bytes", "direcao", "k")
ext <- am |> group_by(across(all_of(cel))) |>
  mutate(lim = quantile(us, .75) + 3 * IQR(us), extrema = us > lim) |> ungroup()
por_rep <- ext |> group_by(repeticao) |> summarise(medidas = n(), extremas = sum(extrema), taxa = extremas / medidas, .groups = "drop")
write_csv(por_rep, file.path(tab, "aquecimento-taxa-por-repeticao.csv"))

resumo <- function(x) x |> group_by(across(all_of(cel))) |> summarise(m = mean(us), .groups = "drop") |>
  group_by(host, memoria, bytes, direcao, k) |>
  summarise(J = n(), media = mean(m), semi_ic = qt(.975, J - 1) * sd(m) / sqrt(J), .groups = "drop") |>
  group_by(memoria, bytes, direcao, k) |> mutate(rank = rank(media, ties.method = "first")) |> ungroup()
com <- resumo(am); sem <- resumo(am |> filter(repeticao > 1))
cmp <- com |> inner_join(sem, by = c("host", "memoria", "bytes", "direcao", "k"), suffix = c("_30", "_sem_rep1")) |>
  mutate(mudanca_rel = (media_sem_rep1 - media_30) / media_30,
         dentro_do_ic = abs(media_sem_rep1 - media_30) <= semi_ic_30)
write_csv(cmp, file.path(tab, "aquecimento-sensibilidade.csv"))
dec <- tibble(
  taxa_extremas_rep1 = por_rep$taxa[por_rep$repeticao == 1],
  taxa_extremas_rep2_30_mediana = median(por_rep$taxa[por_rep$repeticao > 1]),
  host_condicao = nrow(cmp),
  posicoes_iguais = sum(cmp$rank_30 == cmp$rank_sem_rep1),
  lider_igual = sum(cmp$rank_30 == 1 & cmp$rank_sem_rep1 == 1),
  condicoes = n_distinct(paste(cmp$memoria, cmp$bytes, cmp$direcao, cmp$k)),
  media_dentro_do_ic_original = sum(cmp$dentro_do_ic),
  mudanca_rel_mediana = median(cmp$mudanca_rel),
  mudanca_rel_max_abs = max(abs(cmp$mudanca_rel)))
write_csv(dec, file.path(tab, "decisao-aquecimento.csv"))
p <- ggplot(por_rep, aes(repeticao, 100 * taxa)) + geom_col(fill = "grey55") +
  scale_x_continuous(limits = c(0, 31), breaks = c(0, 1, 5, 10, 15, 20, 25, 30), expand = c(0, 0)) +
  scale_y_continuous(limits = c(0, NA), expand = expansion(mult = c(0, .05))) +
  labs(x = "repetição dentro do job (1 a 30)", y = "medidas extremas (%)",
       caption = legenda("Extrema = acima de Q3 + 3·IQR da mesma condição no mesmo job. Jobs aprovados, 11 hosts, 160 condições.", largura = 80)) +
  tema_cmp223(11)
ggsave(file.path(fig, "F4-aquecimento-por-repeticao.pdf"), p, width = 7, height = 3.2, device = cairo_pdf)
ggsave(file.path(fig, "F4-aquecimento-por-repeticao.png"), p, width = 7, height = 3.2, dpi = 170)
print(dec, width = 200); print(por_rep, n = 30)
