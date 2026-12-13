# Por que algumas condições têm dois picos (feedback da E2: "explorar o que causa as distribuições bimodais").
# Campanha da entrega, jobs aprovados, todas as medidas (nada removido).
# 1) Triagem de forma (exploratória, limiares fixados antes de rodar nesta campanha e iguais aos da investigação de
#    21/11 sobre a campanha de 28/10): KDE gaussiana (largura nrd0) entre os quantis 0,5% e 99,5%; um pico conta se a
#    sua bacia tem pelo menos 10% das medidas, se fica a pelo menos 2% do pico vizinho e se o vale entre os dois
#    fica abaixo de 75% da altura do menor. Repetido com a largura × 0,75 e × 1,5: só conta a condição com 2 ou mais
#    picos nas três larguras.
# 2) Para cada condição com dois picos, três explicações, testadas nesta ordem com regras escritas aqui antes de rodar:
#    E1 entre jobs: a variação do log do tempo entre jobs é ≥ 50% da variação total (cada job mora num pico);
#    E2 condição anterior: dentro do job, a diferença de tempo entre medidas precedidas por uma cópia de 16 MiB ou
#       mais e as demais tem IC95% (entre jobs, t) que exclui zero;
#    E2 condição anterior: também a anterior na outra direção ou no outro modo de memória (qualquer das três);
#    E3 deriva: a segunda metade do job difere da primeira (IC95% exclui zero);
#    nenhuma: os picos se alternam dentro do job sem associação detectada. A classificação segue a ordem E1, E2, E3;
#    os ICs de cada característica ficam na tabela. Exploratório: 4 testes por condição, sem correção.
# Saídas: picos-condicoes.csv, picos-resumo.csv, figuras P1 (exemplo de E2) e P2 (exemplo de E1).
# Uso: Rscript entrega-e3/R/picos.R <dados> <hardware-ordem.csv> <tabelas> <figuras>
invisible(Sys.setlocale("LC_CTYPE", "C.UTF-8"))
suppressMessages({library(readr); library(dplyr); library(ggplot2)})
a <- commandArgs(trailingOnly = TRUE); ver <- a[1]; hw <- read_csv(a[2], show_col_types = FALSE); tab <- a[3]; fig <- a[4]
source(file.path(dirname(sub("--file=", "", grep("--file=", commandArgs(FALSE), value = TRUE))), "tema.R"))
jobs <- read_csv(file.path(ver, "verificacao-jobs.csv"), show_col_types = FALSE) |> filter(!reprovado) |> select(host, indice)
am <- read_csv(file.path(ver, "verificacao-amostras.csv.gz"), show_col_types = FALSE) |>
  arrange(host, indice, sequencia) |> group_by(host, indice) |>
  mutate(ant_bytes = lag(bytes), ant_direcao = lag(direcao), ant_memoria = lag(memoria)) |> ungroup() |> semi_join(jobs, by = c("host", "indice"))

npicos <- function(x, adj) {
  lo <- quantile(x, .005); hi <- quantile(x, .995)
  if (hi <= lo) return(1L)
  d <- density(x, bw = "nrd0", adjust = adj, n = 512, from = lo, to = hi); y <- d$y
  mx <- which(diff(sign(diff(y))) == -2) + 1
  if (length(mx) < 2) return(length(mx))
  fx <- ecdf(x)
  repeat {                                     # funde picos que não passam nas regras, até estabilizar
    if (length(mx) < 2) break
    mn <- sapply(seq_len(length(mx) - 1), function(i) mx[i] - 1 + which.min(y[mx[i]:mx[i + 1]]))
    cortes <- c(-Inf, d$x[mn], Inf); massa <- diff(fx(cortes))
    vale_ok <- y[mn] < .75 * pmin(y[mx[-length(mx)]], y[mx[-1]])
    sep_ok <- diff(d$x[mx]) / d$x[mx[-1]] >= .02
    ruim <- which(!(vale_ok & sep_ok))
    if (any(massa < .10)) { i <- which.min(massa); mx <- mx[-i]; next }   # bacia pequena: tira o pico
    if (length(ruim)) { i <- ruim[1]; mx <- mx[-(if (y[mx[i]] < y[mx[i + 1]]) i else i + 1)]; next }
    break
  }
  length(mx)
}

cond <- am |> group_by(host, memoria, direcao, bytes, k) |> group_modify(function(d, g) {
  x <- d$ms
  p <- c(npicos(x, .75), npicos(x, 1), npicos(x, 1.5))
  lx <- log(d$ms); tot <- sum((lx - mean(lx))^2)
  ent <- d |> mutate(lx = lx) |> group_by(indice) |> summarise(n = n(), m = mean(lx), .groups = "drop")
  frac_entre <- sum(ent$n * (ent$m - mean(lx))^2) / tot
  # Diferença dentro do job (µs), com IC95% t entre jobs, para cada característica da medida
  difer <- function(sel) {
    dj <- d |> mutate(s = sel) |> filter(!is.na(s)) |> group_by(indice) |>
      summarise(dif = mean(ms[s]) - mean(ms[!s]), .groups = "drop") |> filter(is.finite(dif))
    if (nrow(dj) < 3 || sd(dj$dif) == 0) return(c(NA, NA, NA))
    1000 * c(mean(dj$dif), t.test(dj$dif)$conf.int)
  }
  gg <- difer(d$ant_bytes >= 2^24)                      # anterior grande (≥ 16 MiB)
  dr <- difer(d$ant_direcao != g$direcao)               # anterior na outra direção
  mm <- difer(d$ant_memoria != g$memoria)               # anterior com o outro modo de memória
  tm <- difer(d$repeticao > 15)                         # segunda metade do job (deriva no tempo)
  tibble(J = n_distinct(d$indice), n = length(x), picos_075 = p[1], picos_1 = p[2], picos_15 = p[3],
         dois_picos = min(p) >= 2, frac_entre_jobs = frac_entre,
         dif_anterior_grande_us = gg[1], ic_inf_us = gg[2], ic_sup_us = gg[3],
         dif_anterior_direcao_us = dr[1], ic_dir_inf = dr[2], ic_dir_sup = dr[3],
         dif_anterior_memoria_us = mm[1], ic_mem_inf = mm[2], ic_mem_sup = mm[3],
         dif_segunda_metade_us = tm[1], ic_tempo_inf = tm[2], ic_tempo_sup = tm[3],
         mediana_us = 1000 * median(x))
}) |> ungroup() |>
  mutate(E1_entre_jobs = frac_entre_jobs >= .5,
         E2_anterior = (!is.na(ic_inf_us) & (ic_inf_us > 0 | ic_sup_us < 0)) | (!is.na(ic_dir_inf) & (ic_dir_inf > 0 | ic_dir_sup < 0)) |
                       (!is.na(ic_mem_inf) & (ic_mem_inf > 0 | ic_mem_sup < 0)),
         E3_tempo = !is.na(ic_tempo_inf) & (ic_tempo_inf > 0 | ic_tempo_sup < 0),
         explicacao = case_when(E1_entre_jobs ~ "entre jobs", E2_anterior ~ "condição anterior",
                                E3_tempo ~ "deriva ao longo do job",
                                TRUE ~ "dentro do job, sem associação detectada"))
write_csv(cond, file.path(tab, "picos-condicoes.csv"))
dp <- cond |> filter(dois_picos)
res <- dp |> count(explicacao, name = "condicoes") |> mutate(total_dois_picos = nrow(dp), total = nrow(cond))
write_csv(res, file.path(tab, "picos-resumo.csv"))
write_csv(dp |> count(host, memoria, name = "condicoes"), file.path(tab, "picos-por-host.csv"))

# Figuras: o exemplo mais forte de cada explicação, histograma de todas as medidas, eixo x de 0 (Aula 19). Eixo y em
# fração de todas as medidas da combinação (0 a 1; checklist da Aula 19): os dois grupos somam 1, e o tamanho relativo
# de cada pico continua visível.
rot <- function(b) ifelse(b >= 2^20, paste(b / 2^20, "MiB"), paste(b / 2^10, "KiB"))
nome_c <- function(r) sprintf("%s, %s, %s, %s, K = %d", tools::toTitleCase(r$host), rot(r$bytes), r$memoria, ifelse(r$direcao == "H2D", "CPU→GPU", "GPU→CPU"), r$k)
pega <- function(r) am |> filter(host == r$host, memoria == r$memoria, direcao == r$direcao, bytes == r$bytes, k == r$k)
e2 <- dp |> filter(E2_anterior, !E1_entre_jobs, !is.na(dif_anterior_grande_us), ic_inf_us > 0 | ic_sup_us < 0) |> arrange(desc(abs(dif_anterior_grande_us) / mediana_us)) |> slice_head(n = 1)
if (nrow(e2)) {
  d <- pega(e2) |> filter(!is.na(ant_bytes)) |> mutate(anterior = ifelse(ant_bytes >= 2^24, "anterior ≥ 16 MiB", "anterior < 16 MiB"), us = 1000 * ms)
  p <- ggplot(d, aes(us, fill = anterior, weight = 1 / nrow(d))) + geom_histogram(bins = 40, position = "identity", alpha = .6) +
    scale_x_continuous(limits = c(0, quantile(d$us, .995) * 1.05), expand = c(0, 0)) + scale_y_continuous(expand = expansion(mult = c(0, .05))) +
    scale_fill_manual(values = c("anterior ≥ 16 MiB" = "#C60000", "anterior < 16 MiB" = "#1E1E1E")) +
    labs(x = "tempo da cópia (µs)", y = "fração das medidas (0 a 1)", fill = NULL,
         caption = legenda(paste0(nome_c(e2), ". Todas as medidas dos jobs aprovados, separadas pelo tamanho da cópia feita logo antes no mesmo job. O pico mais rápido aparece depois de cópias de 16 MiB ou mais."), largura = 100)) +
    tema_cmp223(10) + theme(legend.position = "top")
  ggsave(file.path(fig, "P1-picos-condicao-anterior.pdf"), p, width = 7, height = 3.8, device = cairo_pdf)
  ggsave(file.path(fig, "P1-picos-condicao-anterior.png"), p, width = 7, height = 3.8, dpi = 150)
}
e1 <- dp |> filter(E1_entre_jobs) |> arrange(desc(frac_entre_jobs)) |> slice_head(n = 1)
if (nrow(e1)) {
  d <- pega(e1) |> mutate(us = 1000 * ms)
  mj <- d |> group_by(indice) |> summarise(m = median(us), .groups = "drop"); corte <- mean(range(mj$m))
  d <- d |> left_join(mj, by = "indice") |> mutate(grupo = ifelse(m > corte, "jobs do pico mais lento", "jobs do pico mais rápido"))
  p <- ggplot(d, aes(us, fill = grupo, weight = 1 / nrow(d))) + geom_histogram(bins = 40, position = "identity", alpha = .6) +
    # eixo x recortado na faixa das medidas (0,5% a 99,5%): a partir de zero, os dois picos ficavam espremidos na borda
    scale_x_continuous(limits = c(quantile(d$us, .005) * .98, quantile(d$us, .995) * 1.02), expand = c(0, 0)) + scale_y_continuous(expand = expansion(mult = c(0, .05))) +
    scale_fill_manual(values = c("jobs do pico mais lento" = "#C60000", "jobs do pico mais rápido" = "#1E1E1E")) +
    labs(x = "tempo da cópia (µs)", y = "fração das medidas (0 a 1)", fill = NULL,
         caption = legenda(paste0(nome_c(e1), ". Todas as medidas dos jobs aprovados; cada job pintado pelo pico em que fica a sua mediana. Os dois picos vêm de jobs diferentes."), largura = 100)) +
    tema_cmp223(10) + theme(legend.position = "top")
  ggsave(file.path(fig, "P2-picos-entre-jobs.pdf"), p, width = 7, height = 3.8, device = cairo_pdf)
  ggsave(file.path(fig, "P2-picos-entre-jobs.png"), p, width = 7, height = 3.8, dpi = 150)
}
write_csv(bind_rows(e2 |> mutate(exemplo = "P1"), e1 |> mutate(exemplo = "P2")), file.path(tab, "picos-exemplos.csv"))
cat("PICOS_OK", nrow(dp), "de", nrow(cond), "condições com dois picos\n")
