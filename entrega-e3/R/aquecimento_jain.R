# Número de passadas de aquecimento da campanha 3 pelo método de Jain, "Initial Data Deletion" (Jain 1991, cap. 25,
# remoção do transiente). A regra do piloto (escolher_aquecimento.R) deu "indefinido" em 22/11; por decisão do autor
# (22/11, 13:52), a escolha segue um método publicado, e não preferência. Critério fixado e registrado no caderno ANTES
# de rodar este script.
#
# Método (Jain, cap. 25):
#   - réplicas independentes = os jobs do piloto de cada host; observação j = a j-ésima execução do job, na ordem
#     real (1 a 5: passadas de aquecimento; 6 a 35: repetições formais 1 a 30);
#   - x_ij = tempo médio da execução j no job i, com cada uma das 160 condições dividida pela sua mediana nas repetições
#     formais 11 a 30 do mesmo job (peso igual para as 160 condições; sem isso, 256 MiB dominaria a soma);
#   - trajetória média x̄_j = média de x_ij entre os jobs;
#   - para l = 0, 1, ..., média geral das execuções l+1 até 35 e a variação relativa entre l e l+1;
#   - l no joelho = duração do transiente.
# Joelho, critério declarado: o menor l tal que descartar mais execuções (até l + 10) muda a média geral em no máximo
# 0,5%, um décimo da meta de precisão do projeto (IC95% de ±5%). Ou seja: depois de l, descartar mais não muda a
# estimativa de forma relevante para a meta.
# R do host = l (limitado a 0..5, as passadas medidas); se l > 5, o transiente entra nas repetições formais e isso é
# relatado. R da campanha = o maior R entre os hosts.
# Uso: Rscript entrega-e3/R/aquecimento_jain.R <raiz-do-piloto> <saida>
suppressMessages({library(readr); library(dplyr); library(ggplot2)})
source(file.path(dirname(sub("--file=", "", grep("--file=", commandArgs(FALSE), value = TRUE))), "tema.R"))
a <- commandArgs(trailingOnly = TRUE); raiz <- a[1]; out <- a[2]; dir.create(out, showWarnings = FALSE, recursive = TRUE)
LIM <- 0.005; JANELA <- 10

formais <- list.files(file.path(raiz, "results"), "^transfer\\.csv$", recursive = TRUE, full.names = TRUE)
le_job <- function(f) {
  job <- basename(dirname(dirname(dirname(f)))); host <- basename(dirname(dirname(dirname(dirname(f)))))
  bind_rows(read_csv(f, show_col_types = FALSE), read_csv(file.path(dirname(f), "warmup-rounds.csv"), show_col_types = FALSE)) |>
    mutate(job = job, host = host)
}
d <- bind_rows(lapply(formais, le_job))
R_piloto <- -min(d$repetition) + 1
ref <- d |> filter(repetition >= 11) |> group_by(job, host_memory, bytes, k, direction) |>
  summarise(ref = median(elapsed_ms), .groups = "drop")
x <- d |> inner_join(ref, by = c("job", "host_memory", "bytes", "k", "direction")) |>
  mutate(execucao = repetition + R_piloto, rel = elapsed_ms / ref) |>
  group_by(host, job, execucao) |> summarise(x_ij = mean(rel), .groups = "drop")
traj <- x |> group_by(host, execucao) |> summarise(xbar = mean(x_ij), jobs = n(), .groups = "drop")

jain <- traj |> group_by(host) |> arrange(execucao, .by_group = TRUE) |>
  group_modify(~ {
    n <- nrow(.x)
    tibble(l = 0:(n - 2), media_geral = sapply(0:(n - 2), function(l) mean(.x$xbar[(l + 1):n])))
  }) |> mutate(variacao_rel = (lead(media_geral) - media_geral) / media_geral) |> ungroup()
joelho <- jain |> group_by(host) |> arrange(l, .by_group = TRUE) |>
  summarise(l_joelho = {
    m <- media_geral; ll <- NA_integer_
    for (i in seq_along(m)) { fim <- min(length(m), i + JANELA)
      if (all(abs(m[i:fim] - m[i]) / m[i] <= LIM)) { ll <- l[i]; break } }
    ll },
    jobs = first(max(traj$jobs[traj$host == first(host)])), .groups = "drop") |>
  mutate(R = pmin(l_joelho, R_piloto),
         nota = ifelse(l_joelho > R_piloto, sprintf("transiente passa das %d passadas: entra %d repetição(ões) formal(is)", R_piloto, l_joelho - R_piloto), ""))
write_csv(traj, file.path(out, "jain-trajetoria.csv"))
write_csv(jain, file.path(out, "jain-media-geral.csv"))
write_csv(joelho, file.path(out, "jain-R-por-host.csv"))
R_final <- max(joelho$R)
writeLines(c(sprintf("R_CAMPANHA3=%d", R_final),
             sprintf("método: Jain (1991), cap. 25, Initial Data Deletion; joelho = menor l com variação <= %.1f%% nas %d exclusões seguintes", 100 * LIM, JANELA)),
           file.path(out, "jain-decisao.txt"))

p <- ggplot(jain |> filter(l <= 20), aes(l, 100 * abs(variacao_rel))) +
  geom_col(fill = "grey55", width = .8) +
  geom_hline(yintercept = 100 * LIM, linetype = "dashed", colour = "#C60000") +
  geom_vline(data = joelho, aes(xintercept = l_joelho), colour = "#C60000") +
  facet_wrap(~host, ncol = 5) +
  scale_x_continuous(limits = c(-0.5, 20.5), expand = expansion(mult = c(0, .01))) +
  scale_y_continuous(limits = c(0, NA), expand = expansion(mult = c(0, .05))) +
  labs(x = "execuções descartadas do início do job (l; 1 a 5 = passadas de aquecimento)",
       y = "mudança da média ao descartar mais uma (%)",
       caption = legenda("Método de Jain (1991, cap. 25), Initial Data Deletion, sobre a trajetória média dos jobs do piloto de cada host.",
                         "Linha vertical = joelho (menor l a partir do qual descartar mais muda a média em até 0,5%, tracejado).",
                         "Piloto de aquecimento; não entra em nenhuma estimativa.", largura = 110)) +
  tema_cmp223(9)
ggsave(file.path(out, "F7b-aquecimento-jain.pdf"), p, width = 11, height = 3.8, device = cairo_pdf)
ggsave(file.path(out, "F7b-aquecimento-jain.png"), p, width = 11, height = 3.8, dpi = 170)
print(joelho); cat(readLines(file.path(out, "jain-decisao.txt")), sep = "\n")
