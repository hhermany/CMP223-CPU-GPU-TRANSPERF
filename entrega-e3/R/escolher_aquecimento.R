# Escolha do número de passadas de aquecimento (R) da campanha 3, pela regra registrada no caderno em 22/11/2026
# ANTES da coleta do piloto (docs/CADERNO-ETAPA3-PILOTO-P20.md, "Piloto do aquecimento: plano").
#
# Uso: Rscript entrega-e3/R/escolher_aquecimento.R <raiz-do-piloto> <hardware.csv> <saida>
#
# Regra:
# 1. Em cada job e condição, a referência são as repetições formais 11 a 30 (longe do início do job).
#    Medida extrema = acima de Q3 + 3·IQR dessa referência (a mesma definição da Aula 22 usada na verificação).
# 2. Para cada host, a taxa de medidas extremas é calculada em cada execução do job, na ordem em que aconteceram:
#    passadas de aquecimento 1 a 5 (execuções 1 a 5) e repetições formais 1 a 10 (execuções 6 a 15).
# 3. Nível normal do host = a maior taxa entre as repetições formais 11 a 30.
# 4. R do host = o menor r (0 a 5) tal que todas as execuções de r + 1 até a 1ª repetição formal ficam no nível normal.
# 5. R da campanha 3 = o maior R entre os hosts. Se a 1ª repetição formal ainda estiver acima do nível normal com 5
#    passadas em algum host, o resultado é "5 passadas não bastam" e a decisão volta ao autor.
suppressMessages({library(readr); library(dplyr); library(tidyr); library(ggplot2)})
source(file.path(dirname(sub("--file=", "", grep("--file=", commandArgs(FALSE), value = TRUE))), "tema.R"))
a <- commandArgs(trailingOnly = TRUE); raiz <- a[1]; ordem <- read_csv(a[2], show_col_types = FALSE)$host; out <- a[3]
dir.create(out, showWarnings = FALSE, recursive = TRUE)

formais <- list.files(file.path(raiz, "results"), "^transfer\\.csv$", recursive = TRUE, full.names = TRUE)
le_job <- function(f) {
  job <- basename(dirname(dirname(dirname(f))))
  w <- file.path(dirname(f), "warmup-rounds.csv")
  bind_rows(read_csv(f, show_col_types = FALSE), read_csv(w, show_col_types = FALSE)) |> mutate(job = job)
}
d <- bind_rows(lapply(formais, le_job)) |> mutate(host = sub("_.*", "", sub("^CMP223-E3-PILOTO-AQUECIMENTO_", "", job)))
R_piloto <- -min(d$repetition) + 1

ref <- d |> filter(repetition >= 11) |>
  group_by(job, host_memory, bytes, k, direction) |>
  summarise(lim = quantile(elapsed_ms, .75) + 3 * IQR(elapsed_ms), .groups = "drop")
x <- d |> inner_join(ref, by = c("job", "host_memory", "bytes", "k", "direction")) |>
  mutate(extrema = elapsed_ms > lim, execucao = repetition + R_piloto,
         fase = ifelse(repetition <= 0, "aquecimento", "formal"), host = factor(host, levels = intersect(ordem, unique(host))))
taxa <- x |> group_by(host, execucao, repetition, fase) |>
  summarise(n = n(), extremas = sum(extrema), taxa = 100 * mean(extrema), .groups = "drop")
nivel <- taxa |> filter(repetition >= 11) |> group_by(host) |> summarise(nivel_normal = max(taxa), .groups = "drop")
cand <- taxa |> filter(repetition <= 1) |> inner_join(nivel, by = "host") |> mutate(ok = taxa <= nivel_normal)
r_host <- cand |> group_by(host) |> arrange(execucao, .by_group = TRUE) |>
  summarise(R = { r <- NA_integer_
                  for (rr in 0:R_piloto) if (all(ok[execucao >= rr + 1])) { r <- rr; break }
                  r },
            taxa_1a_formal = taxa[repetition == 1], nivel_normal = first(nivel_normal), .groups = "drop")
write_csv(taxa, file.path(out, "aquecimento-piloto-taxa-por-execucao.csv"))
write_csv(r_host, file.path(out, "aquecimento-piloto-R-por-host.csv"))
R_final <- if (any(is.na(r_host$R))) NA else max(r_host$R)
writeLines(if (is.na(R_final)) sprintf("R_CAMPANHA3=indefinido (%d passadas não bastam em algum host; decisão do autor)", R_piloto)
           else sprintf("R_CAMPANHA3=%d", R_final), file.path(out, "aquecimento-piloto-decisao.txt"))

p <- ggplot(taxa, aes(execucao, taxa, fill = fase)) +
  geom_col(width = .8) +
  geom_hline(data = nivel, aes(yintercept = nivel_normal), linetype = "dashed", colour = "grey30") +
  facet_wrap(~host, ncol = 5) +
  scale_fill_manual(values = c(aquecimento = "#C60000", formal = "grey55")) +
  scale_x_continuous(limits = c(0, NA), expand = expansion(mult = c(0, .02))) +
  scale_y_continuous(limits = c(0, NA), expand = expansion(mult = c(0, .05))) +
  labs(x = sprintf("execução no job (1 a %d: passadas de aquecimento; %d em diante: repetições formais)", R_piloto, R_piloto + 1),
       y = "medidas extremas (%)", fill = NULL,
       caption = legenda("Extrema = acima de Q3 + 3·IQR das repetições formais 11 a 30 da mesma condição no mesmo job.",
                         "Tracejado = nível normal do host (maior taxa entre as repetições 11 a 30).",
                         "Piloto de aquecimento; não entra em nenhuma estimativa.", largura = 110)) +
  tema_cmp223(9)
ggsave(file.path(out, "F7-piloto-aquecimento.pdf"), p, width = 11, height = 3.8, device = cairo_pdf)
ggsave(file.path(out, "F7-piloto-aquecimento.png"), p, width = 11, height = 3.8, dpi = 170)
print(r_host); cat(readLines(file.path(out, "aquecimento-piloto-decisao.txt")), "\n")
