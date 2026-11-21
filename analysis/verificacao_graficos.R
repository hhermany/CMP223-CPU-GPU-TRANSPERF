# Gráficos de verificação das medidas (Aula 22, "Simple Graphical Checks"; Jain cap. 12).
# Entrada: saídas de analysis/verificar_campanha.py. Uso: Rscript analysis/verificacao_graficos.R <dir-verificacao>
# Todos os eixos Y mostram o que foi medido (tempo em ms) ou contagens, a partir do zero, exceto o QQ-plot.
suppressMessages({library(readr); library(dplyr); library(tidyr); library(ggplot2)})
args <- commandArgs(trailingOnly = TRUE); dir <- args[1]
jobs <- read_csv(file.path(dir, "verificacao-jobs.csv"), show_col_types = FALSE)
cel  <- read_csv(file.path(dir, "verificacao-celulas.csv.gz"), show_col_types = FALSE)
am   <- read_csv(file.path(dir, "verificacao-amostras.csv.gz"), show_col_types = FALSE)
ordem_hw <- if (length(args) > 1) strsplit(args[2], ",")[[1]] else sort(unique(jobs$host))
tema <- theme_bw(base_size = 11)
salvar <- function(p, nome, w = 10, h = 6) ggsave(file.path(dir, nome), p, width = w, height = h, dpi = 150)

# V1. Quantos jobs cada host teve aprovados e reprovados (regra R1 = dentro do job, R2 = entre jobs).
v1 <- jobs |> mutate(motivo = case_when(R1 & R2 ~ "R1 e R2", R1 ~ "R1: tendência/dependência no job",
                                         R2 ~ "R2: média fora do padrão dos jobs anteriores", TRUE ~ "aprovado"),
                     host = factor(host, levels = ordem_hw)) |>
  count(host, motivo)
salvar(ggplot(v1, aes(host, n, fill = motivo)) + geom_col() + tema +
  scale_y_continuous(limits = c(0, NA), expand = expansion(mult = c(0, .05))) +
  scale_fill_manual(values = c("aprovado" = "grey70", "R1: tendência/dependência no job" = "#d95f02",
                               "R2: média fora do padrão dos jobs anteriores" = "#7570b3", "R1 e R2" = "#e7298a")) +
  labs(x = NULL, y = "jobs", fill = NULL, title = "Verificação das medidas: jobs aprovados e reprovados por host") +
  theme(legend.position = "bottom"), "verificacao-V1-jobs-por-host.png")

# V2. Os 4 gráficos da aula para a pior condição do pior job e para uma condição típica de um job aprovado.
pior <- cel |> filter(tendencia | dependencia) |> arrange(desc(abs(rho))) |> slice(1)
bom  <- cel |> semi_join(jobs |> filter(!reprovado), by = c("host", "indice")) |>
  filter(memoria == pior$memoria, bytes == pior$bytes, direcao == pior$direcao, k == pior$k) |>
  arrange(abs(rho)) |> slice(1)
casos <- bind_rows(pior |> mutate(caso = "reprovado"), bom |> mutate(caso = "aprovado")) |>
  mutate(rotulo = sprintf("%s job %d (%s): %s %s B %s K%d", caso, indice, host, memoria, bytes, direcao, k))
x <- am |> inner_join(casos |> select(host, indice, memoria, bytes, direcao, k, rotulo),
                      by = c("host", "indice", "memoria", "bytes", "direcao", "k")) |> arrange(rotulo, repeticao)
seqp <- ggplot(x, aes(repeticao, ms)) + geom_line(colour = "grey60") + geom_point() + facet_wrap(~rotulo, ncol = 1, scales = "free_y") +
  scale_y_continuous(limits = c(0, NA)) + tema + labs(x = "repetição (ordem de execução)", y = "tempo (ms)", title = "Sequence plot")
lagp <- x |> group_by(rotulo) |> mutate(prox = lead(ms)) |> ungroup() |> filter(!is.na(prox)) |>
  ggplot(aes(ms, prox)) + geom_point() + facet_wrap(~rotulo, ncol = 1, scales = "free") + tema +
  labs(x = "tempo[i] (ms)", y = "tempo[i+1] (ms)", title = "Lag plot")
hist <- ggplot(x, aes(ms)) + geom_histogram(bins = 15, boundary = 0) + facet_wrap(~rotulo, ncol = 1, scales = "free") +
  scale_y_continuous(limits = c(0, NA)) + tema + labs(x = "tempo (ms)", y = "repetições", title = "Histograma")
qq <- ggplot(x, aes(sample = ms)) + stat_qq() + stat_qq_line() + facet_wrap(~rotulo, ncol = 1, scales = "free") + tema +
  labs(x = "quantil teórico (normal)", y = "tempo (ms)", title = "Normal probability plot")
for (p in list(list(seqp, "seq"), list(lagp, "lag"), list(hist, "hist"), list(qq, "qq")))
  salvar(p[[1]], sprintf("verificacao-V2-%s.png", p[[2]]), 7, 6)

# V3. Aquecimento: em que repetição aparecem os valores extremos (> Q3 + 3·IQR da condição no job)?
v3 <- am |> group_by(host, indice, memoria, bytes, direcao, k) |>
  mutate(lim = quantile(ms, .75) + 3 * IQR(ms), extremo = ms > lim) |> ungroup() |>
  group_by(repeticao) |> summarise(taxa = mean(extremo), .groups = "drop")
salvar(ggplot(v3, aes(repeticao, 100 * taxa)) + geom_col() + tema +
  scale_y_continuous(limits = c(0, NA), expand = expansion(mult = c(0, .05))) +
  labs(x = "repetição (1 = primeira vez que a condição roda no job)", y = "% de medidas extremas",
       title = "Aquecimento: a 1ª repetição concentra mais valores extremos?"), "verificacao-V3-aquecimento.png", 9, 4.5)

# V4. Sequence plot entre jobs: média de cada job, em ordem de execução, numa condição de referência por tamanho.
v4 <- cel |> filter(memoria == "pinned", direcao == "H2D", k == 1, bytes %in% c(1024, 1048576, 268435456)) |>
  left_join(jobs |> select(host, indice, reprovado), by = c("host", "indice")) |>
  mutate(host = factor(host, levels = ordem_hw), tamanho = factor(bytes, labels = c("1 KiB", "1 MiB", "256 MiB")))
salvar(ggplot(v4, aes(indice, media, colour = reprovado)) + geom_point(size = .9) +
  facet_grid(tamanho ~ host, scales = "free") + scale_y_continuous(limits = c(0, NA)) + tema +
  scale_colour_manual(values = c(`FALSE` = "grey30", `TRUE` = "red")) +
  labs(x = "job (ordem de execução)", y = "tempo médio do job (ms)", colour = "reprovado",
       title = "Deriva entre jobs: média de cada job ao longo da campanha (pinned, H2D, K=1)") +
  theme(legend.position = "bottom", axis.text.x = element_text(size = 6)), "verificacao-V4-entre-jobs.png", 14, 6)
cat("ok\n")
