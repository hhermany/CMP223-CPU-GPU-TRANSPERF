# O modelo do experimento (Aula 25, 30/11: "construir o modelo é o mais importante da disciplina"; Jain, cap. 15).
#
# Pergunta: que equação explica o tempo de uma cópia a partir dos fatores, com o menor número de parâmetros que basta?
# Três famílias de modelo, comparadas nos mesmos dados e validadas nos jobs que não entraram no ajuste:
#  1. Modelo estatístico (ANOVA em log t, Aula 25, slides 16 e 17): host × memória × direção × B × K como fatores.
#     O log porque os efeitos são multiplicativos e a variância cresce com o tempo (slide 21). A tabela de alocação de
#     variação diz quanto cada termo explica e se é significativo (asteriscos). Com dezenas de milhares de réplicas,
#     todo termo sai significativo; por isso a poda (parcimônia, slide 25) é pela fração da variação explicada, com o
#     princípio da hierarquia (slide 12): poda em 1% e em 0,1%.
#  2. Modelo físico de 3 parâmetros (Hockney; Jain, cap. 15: "prefira um modelo derivado do conhecimento do sistema,
#     latência mais tamanho/banda"): t = c0 + α·K + B/β, por host × memória × direção.
#  3. Modelo físico com o custo por chamada dependente do tamanho do pedaço B/K (achado A2): t = c0 + Σ α_s·K·[B/K ∈ s]
#     + B/β, com 2, 3 ou 6 classes de pedaço. Mesmo ajuste, mesmas réplicas.
#  4. Validação do modelo (05/12): o de 6 classes errava 6% nas AMD. Seleção passo a passo com uma regra fixa: entra o
#     termo com mecanismo físico que reduz o erro mediano fora do ajuste em pelo menos 0,1 ponto percentual no total ou
#     num fabricante; para quando nenhum candidato passa. Entraram, nessa ordem: o custo extra do caminho de cópias
#     pequenas (pedaço de até 16 KiB: c_p) e um segundo regime de banda para cópias de 16 MiB ou mais (β_g). Os dois
#     limites são os de menor erro entre os candidatos (tabela modelo-final-limiares.csv). Ficaram fora, por critério
#     físico: um c0 próprio em cada classe (c0 de até −1.110 µs, sem leitura física) e dividir as classes de 1 MiB ou
#     mais (α e β passam a dizer a mesma coisa e a banda deixa de ser estimada).
# Heterocedasticidade (slide 22): nos modelos físicos, mínimos quadrados ponderados com peso 1/t² (erro relativo
# constante), que mantém α e β em µs e GB/s; no estatístico, o log. Validação: ajuste nos jobs de índice ímpar, erro
# relativo de previsão nos de índice par. Um modelo por configuração com purrr::map (anotação da aula de 30/11).
# A "tabela completa" (uma média por célula, 1.760 parâmetros) entra só como referência: não é um modelo, é a lista das
# médias. LOESS não é usado (slide 28: explora a forma, não conclui).
# Revisão de 04/12 (achados R-022, R-023 e R-024):
#  - R-024: todos os modelos são comparados na MESMA população e com a MESMA agregação: o erro relativo de cada média
#    de job retida (jobs pares), resumido pela mediana de todas essas médias (a mediana das 44 medianas por
#    configuração fica ao lado, como descrição); IC95% da mediana por bootstrap de jobs;
#  - R-022: as linhas (job × condição) de um mesmo job são dependentes; IC dos coeficientes e testes entre modelos usam
#    erro-padrão robusto agrupado por job (inferencia_job.R); as frações da variação da ANOVA vêm com intervalo por
#    bootstrap de jobs, e os valores p do F por linha, que supõem independência, não são usados;
#  - R-023: diagnóstico do modelo escolhido (resíduos, Q-Q, escala-locação, influência) nas 44 configurações.
# Uso: Rscript entrega-e3/R/modelo_final.R <tabelas> <hardware-ordem.csv> <figuras>
invisible(Sys.setlocale("LC_CTYPE", "C.UTF-8"))
suppressMessages({library(readr); library(dplyr); library(tidyr); library(purrr); library(ggplot2)})
aqui <- dirname(sub("--file=", "", grep("--file=", commandArgs(FALSE), value = TRUE)))
source(file.path(aqui, "tema.R")); source(file.path(aqui, "inferencia_job.R"))
set.seed(20261204); NBOOT <- as.integer(Sys.getenv("CMP223_NBOOT", "4000"))   # 4.000 reamostragens, a regra registrada (R-029)
a <- commandArgs(trailingOnly = TRUE); tab <- a[1]; ordem <- read_csv(a[2], show_col_types = FALSE)$host; fig <- a[3]
virg <- function(x, d = 1) formatC(x, format = "f", digits = d, decimal.mark = ",", big.mark = ".")
fmtn <- function(x) formatC(x, format = "d", big.mark = ".", decimal.mark = ",")
estrelas <- function(p) ifelse(p < .001, "***", ifelse(p < .01, "**", ifelse(p < .05, "*", ifelse(p < .1, ".", ""))))
tamanhos <- c("1 KiB", "4 KiB", "16 KiB", "64 KiB", "256 KiB", "1 MiB", "4 MiB", "16 MiB", "64 MiB", "256 MiB")
classes6 <- c("1 KiB", "4 KiB", "16 KiB", "64 KiB", "256 KiB", "1 MiB ou mais")
classes9 <- c("1 KiB", "4 KiB", "16 KiB", "64 KiB", "256 KiB", "1 MiB", "4 MiB", "16 MiB", "64 MiB ou mais")
REGRA_GANHO <- 0.001   # um termo entra se reduz o erro mediano fora do ajuste em >= 0,1 ponto (total, NVIDIA ou AMD)
LIM_PEQ <- 16 * 1024; LIM_BANDA <- 16 * 2^20   # limites escolhidos pelo menor erro (seção "limites" abaixo)
ESC <- "físico + cópia pequena + banda (escolhido)"
FO_ESC <- us ~ peq + k:cls6 + bytes * grande   # = c0 + c_p·[B/K ≤ 16 KiB] + Σ α_s·K + B/β, com a_g e β_g a partir de 16 MiB

d <- read_csv(file.path(tab, "medias-por-job.csv"), show_col_types = FALSE) |> filter(!reprovado) |>
  transmute(host, indice, memoria, direcao, bytes, k, us = media_job, ajuste = indice %% 2 == 1,
            Bf = factor(bytes), Kf = factor(k), ped = bytes / k,
            cls6 = factor(classes6[pmin(pmax(round(log(ped / 1024, 4)), 0), 5) + 1], classes6),
            cls3 = cut(ped, c(0, 16384, 262144, Inf), labels = c("até 16 KiB", "64 a 256 KiB", "1 MiB ou mais")),
            cls2 = factor(ifelse(ped >= 65536, "64 KiB ou mais", "até 16 KiB"), c("até 16 KiB", "64 KiB ou mais")),
            cls9 = factor(classes9[pmin(pmax(round(log(ped / 1024, 4)), 0), 8) + 1], classes9),
            peq = as.numeric(ped <= LIM_PEQ), grande = as.numeric(bytes >= LIM_BANDA))
tr <- filter(d, ajuste); te <- filter(d, !ajuste)
erro <- function(prev, obs) abs(prev - obs) / obs

# 1. Modelo estatístico: tabela de alocação de variação (ANOVA) com todos os jobs aprovados.
#    Com os fatores todos categóricos e o modelo saturado, as somas de quadrados sequenciais saem do ajuste ponderado
#    das médias de célula (peso = nº de linhas da célula), e o resíduo é a soma dos quadrados dentro das células: o
#    mesmo resultado do ajuste linha a linha, em segundos. Isso permite o bootstrap por job (R-022).
fatores <- c("host", "memoria", "direcao", "Bf", "Kf")
celulas <- function(dd) dd |> mutate(y = log(us)) |> group_by(across(all_of(fatores))) |>
  summarise(n = n(), m = mean(y), ssw = sum((y - mean(y))^2), .groups = "drop")
forma <- ~ host * memoria * direcao * Bf * Kf
X_cel <- model.matrix(forma, celulas(d)); asg <- attr(X_cel, "assign"); rot_termos <- attr(terms(forma), "term.labels")
fracoes <- function(dd) {
  cel <- celulas(dd); stopifnot(nrow(cel) == nrow(X_cel))   # as 1.760 células, na mesma ordem
  sw <- sqrt(cel$n); q <- qr(X_cel * sw); ef <- qr.qty(q, cel$m * sw)[seq_len(q$rank)]
  ss <- tapply(ef^2, asg[q$pivot[seq_len(q$rank)]], sum); gl <- tapply(ef^2, asg[q$pivot[seq_len(q$rank)]], length)
  ss <- ss[names(ss) != "0"]; gl <- gl[names(gl) != "0"]
  nm <- rot_termos[as.integer(names(ss))]
  list(ss = c(setNames(as.numeric(ss), nm), Residuals = sum(cel$ssw)), gl = c(setNames(as.integer(gl), nm), Residuals = nrow(dd) - q$rank))
}
f_all <- fracoes(d); fr_all <- f_all$ss / sum(f_all$ss)
# Bootstrap por pesos de job (R-029: 4.000 reamostragens em minutos). Sortear J_h jobs com reposição dentro do host
# é o mesmo que dar a cada job um peso multinomial w (soma J_h): o job sorteado duas vezes entra duas vezes, com as
# suas 160 linhas juntas. Como todo job tem uma linha em cada célula do seu host, cada célula recebe n = J_h linhas em
# qualquer reamostragem; os pesos do ajuste das células não mudam, a decomposição QR é a mesma, e só as médias e as
# somas de quadrados dentro das células mudam. O resultado é idêntico ao de fracoes(reamostra_jobs(dd)), conferido em
# boot_confere() abaixo, e cabe numa multiplicação de matrizes por lote de reamostragens.
pesos_jobs <- function(jobs, B) {   # jobs: tibble(host, job); devolve matriz jobs × B de contagens
  W <- matrix(0L, nrow(jobs), B)
  for (h in unique(jobs$host)) { i <- which(jobs$host == h); W[i, ] <- rmultinom(B, length(i), rep(1, length(i))) }
  W
}
prep_boot <- function(dd) {
  dd <- dd |> mutate(y = log(us), job = paste(host, indice))
  cel <- celulas(dd); chave_cel <- do.call(paste, c(cel[fatores], sep = "|"))
  ic <- match(do.call(paste, c(dd[fatores], sep = "|")), chave_cel)
  jobs <- distinct(dd, host, job); ij <- match(dd$job, jobs$job)
  n_h <- table(jobs$host)
  stopifnot(nrow(cel) == nrow(X_cel), all(cel$n == as.integer(n_h[as.character(cel$host)])),   # todo job em toda célula do host
            !anyDuplicated(paste(ic, ij)))
  A <- matrix(0, nrow(cel), nrow(jobs)); A2 <- A
  A[cbind(ic, ij)] <- dd$y; A2[cbind(ic, ij)] <- dd$y^2
  sw <- sqrt(cel$n); q <- qr(X_cel * sw); g <- asg[q$pivot[seq_len(q$rank)]]
  r <- which(g != 0); grupo <- rot_termos[g[r]]   # sem o intercepto, como em fracoes()
  list(A = A, A2 = A2, n = cel$n, sw = sw, q = q, r = r, grupo = grupo, jobs = jobs, dd = dd)
}
fracoes_boot <- function(pb, B, lote = 250) {   # matriz termos × B das frações da variação
  out <- NULL
  for (b0 in seq(1, B, by = lote)) {
    nb <- min(lote, B - b0 + 1); W <- pesos_jobs(pb$jobs, nb)
    S <- pb$A %*% W; S2 <- pb$A2 %*% W; m <- S / pb$n
    ssw <- colSums(S2 - pb$n * m^2)
    ef <- qr.qty(pb$q, m * pb$sw)[pb$r, , drop = FALSE]
    ss <- rbind(rowsum(ef^2, pb$grupo), Residuals = ssw)
    out <- cbind(out, sweep(ss, 2, colSums(ss), "/"))
  }
  out
}
boot_confere <- function(pb) {   # um sorteio pelos dois caminhos tem de dar as mesmas frações
  W <- pesos_jobs(pb$jobs, 1); idx <- rep(seq_len(nrow(pb$jobs)), W[, 1])
  dd <- pb$dd |> select(-y) |> inner_join(tibble(job = pb$jobs$job[idx], copia = seq_along(idx)), by = "job", relationship = "many-to-many") |>
    mutate(indice = copia)
  a <- fracoes(dd)$ss; a <- a / sum(a)
  S <- pb$A %*% W; m <- S / pb$n; ssw <- sum(pb$A2 %*% W - pb$n * m^2)
  ef <- qr.qty(pb$q, m * pb$sw)[pb$r, , drop = FALSE]; b <- c(rowsum(ef^2, pb$grupo)[, 1], Residuals = ssw); b <- b / sum(b)
  max(abs(a[names(b)] - b))
}
pb_d <- prep_boot(d)
dif_boot <- boot_confere(pb_d); cat(sprintf("BOOT_PESOS_CONFERE diferença máxima %.1e\n", dif_boot)); stopifnot(dif_boot < 1e-9)
t0 <- proc.time()[["elapsed"]]
boot_fr <- fracoes_boot(pb_d, NBOOT)[names(fr_all), , drop = FALSE]
cat(sprintf("BOOT_ANOVA %d reamostragens em %.0f s\n", NBOOT, proc.time()[["elapsed"]] - t0))
tabela_anova <- tibble(termo = names(fr_all), gl = f_all$gl, soma_quad = f_all$ss, frac = fr_all,
                       frac_inf = apply(boot_fr, 1, quantile, .025, na.rm = TRUE), frac_sup = apply(boot_fr, 1, quantile, .975, na.rm = TRUE)) |>
  arrange(desc(frac))
write_csv(tabela_anova, file.path(tab, "modelo-final-anova.csv"))

# Poda pela fração da variação, mantendo a hierarquia (todo termo de ordem menor contido num termo mantido)
fr_tr <- { x <- fracoes(tr)$ss; x / sum(x) }
ordena <- function(t) paste(sort(strsplit(t, ":")[[1]]), collapse = ":")
podado_de <- function(fr, lim) {
  manter <- setdiff(names(fr)[fr >= lim], "Residuals")
  contidos <- unique(unlist(lapply(manter, function(t) { f <- strsplit(t, ":")[[1]]
    unlist(lapply(seq_along(f), function(m) combn(f, m, function(z) paste(sort(z), collapse = ":"), simplify = FALSE))) })))
  names(fr)[sapply(names(fr), ordena) %in% contidos]
}
podado <- function(lim) podado_de(fr_tr, lim)
# Estabilidade da poda (R-022): em quantas reamostragens de jobs a poda escolhe os mesmos termos
fr_tr_boot <- fracoes_boot(prep_boot(tr), NBOOT)
p_um <- podado(.01); p_mil <- podado(.001)
cat(sprintf("BOOT_PODA %d reamostragens\n", ncol(fr_tr_boot)))
estab <- apply(fr_tr_boot, 2, function(x) c(um = setequal(podado_de(x, .01), p_um), mil = setequal(podado_de(x, .001), p_mil)))
modelos_est <- list(`ANOVA podada em 1%` = podado(.01), `ANOVA podada em 0,1%` = podado(.001))
# Erro de previsão de cada modelo em cada média de job retida (jobs pares): uma linha por modelo × média retida
chave <- c("host", "indice", "memoria", "direcao", "bytes", "k")
err_est <- imap_dfr(modelos_est, function(termos, nm) {
  m <- lm(as.formula(paste("log(us) ~", paste(termos, collapse = " + "))), data = tr)
  te |> select(all_of(chave), us) |> mutate(modelo = nm, erro = erro(exp(predict(m, te)), us), parametros = length(coef(m)))
})
celula <- tr |> group_by(host, memoria, direcao, bytes, k) |> summarise(prev = mean(us), .groups = "drop")
err_cel <- te |> select(all_of(chave), us) |> left_join(celula, by = c("host", "memoria", "direcao", "bytes", "k")) |>
  mutate(modelo = "tabela completa (média por célula)", erro = erro(prev, us), parametros = nrow(celula)) |> select(-prev)

# 2 e 3. Modelos físicos, um por host × memória × direção (purrr::map), ajuste nos ímpares, erro nos pares
formulas <- rlang::list2(`físico, 3 parâmetros (Hockney)` = us ~ k + bytes, `físico, pedaço em 2 classes` = us ~ k:cls2 + bytes,
                 `físico, pedaço em 3 classes` = us ~ k:cls3 + bytes, `físico, pedaço em 6 classes` = us ~ k:cls6 + bytes,
                 `físico + cópia pequena` = us ~ peq + k:cls6 + bytes, !!ESC := FO_ESC,
                 `físico, c0 em 9 classes (sem leitura física)` = us ~ cls9 + k:cls9 + bytes)
# Testes entre modelos aninhados (R-022): Wald com erro-padrão robusto agrupado por job, ajuste em todos os jobs
# aprovados da configuração. 6 classes contra 3 classes: α(1 KiB) = α(4 KiB) = α(16 KiB) e α(64 KiB) = α(256 KiB);
# 6 classes contra 3 parâmetros: os seis α iguais.
nk <- function(cl) paste0("k:cls6", cl)
pares_3cl <- list(c(nk("4 KiB"), nk("1 KiB")), c(nk("16 KiB"), nk("1 KiB")), c(nk("256 KiB"), nk("64 KiB")))
pares_3par <- lapply(classes6[-1], function(cl) c(nk(cl), nk("1 KiB")))
por_conf <- d |> nest(g = -c(host, memoria, direcao)) |>
  mutate(aj = map(g, function(g) map(formulas, function(fo) lm(fo, data = filter(g, ajuste), weights = 1 / us^2))),
         err = map2(g, aj, function(g, ms) { te <- filter(g, !ajuste)
           imap_dfr(ms, function(m, nm) te |> select(indice, bytes, k, us) |>
             mutate(modelo = nm, erro = erro(predict(m, te), us), parametros = sum(!is.na(coef(m))), AIC = AIC(m))) }),
         m6 = map(g, function(g) lm(us ~ k:cls6 + bytes, data = g, weights = 1 / us^2)),
         W_6_vs_3cl = map2(m6, g, function(m, g) wald_job(m, g$indice, restricao_iguais(m, pares_3cl))),
         W_6_vs_3par = map2(m6, g, function(m, g) wald_job(m, g$indice, restricao_iguais(m, pares_3par))),
         p_6_vs_3cl = map_dbl(W_6_vs_3cl, ~ .x[["p"]]), p_6_vs_3par = map_dbl(W_6_vs_3par, ~ .x[["p"]]),
         # os dois termos novos, no modelo escolhido: c_p = 0 e (a_g, β_g) iguais ao regime de baixo
         mE = map(g, function(g) lm(FO_ESC, data = g, weights = 1 / us^2)),
         p_peq = map2_dbl(mE, g, function(m, g) wald_job(m, g$indice, restricao_zero(m, "peq"))[["p"]]),
         p_banda = map2_dbl(mE, g, function(m, g) wald_job(m, g$indice, restricao_zero(m, c("grande", "bytes:grande")))[["p"]]))
# Limites dos dois termos (05/12): erro mediano nos jobs pares, ajuste nos ímpares, para cada limite candidato
lim_erro <- function(lp, lb, fo) d |> mutate(peq = as.numeric(ped <= lp), grande = as.numeric(bytes >= lb)) |>
  nest(g = -c(host, memoria, direcao)) |> mutate(e = map2(g, host, function(g, h) { tr <- filter(g, ajuste); te <- filter(g, !ajuste)
    m <- lm(fo, data = tr, weights = 1 / us^2); tibble(host = h, erro = erro(predict(m, te), te$us)) })) |> pull(e) |> bind_rows()
amd <- c("lunaris", "sirius")
limiares <- bind_rows(
  map_dfr(1024 * 4^(0:4), function(lp) { e <- lim_erro(lp, LIM_BANDA, us ~ peq + k:cls6 + bytes)
    tibble(termo = "cópia pequena: pedaço até", limite_bytes = lp, erro_mediano = median(e$erro), erro_amd = median(e$erro[e$host %in% amd])) }),
  map_dfr(2^20 * 4^(0:4), function(lb) { e <- lim_erro(LIM_PEQ, lb, FO_ESC)
    tibble(termo = "regime de banda: cópia a partir de", limite_bytes = lb, erro_mediano = median(e$erro), erro_amd = median(e$erro[e$host %in% amd])) }))
write_csv(limiares, file.path(tab, "modelo-final-limiares.csv"))
stopifnot(limiares$limite_bytes[limiares$termo == "cópia pequena: pedaço até"][which.min(limiares$erro_mediano[limiares$termo == "cópia pequena: pedaço até"])] == LIM_PEQ,
          limiares$limite_bytes[limiares$termo == "regime de banda: cópia a partir de"][which.min(limiares$erro_mediano[limiares$termo == "regime de banda: cópia a partir de"])] == LIM_BANDA)
err_fis <- por_conf |> select(host, memoria, direcao, err) |> unnest(err)
fis_conf <- err_fis |> group_by(host, memoria, direcao, modelo) |>
  summarise(parametros = first(parametros), AIC = first(AIC), erro_mediano = median(erro), erro_p90 = quantile(erro, .9), .groups = "drop")
write_csv(fis_conf, file.path(tab, "modelo-final-por-configuracao.csv"))
write_csv(por_conf |> transmute(host, memoria, direcao, F_6_vs_3cl = map_dbl(W_6_vs_3cl, ~ .x[["F"]]), p_6_vs_3cl,
                                F_6_vs_3par = map_dbl(W_6_vs_3par, ~ .x[["F"]]), p_6_vs_3par, p_peq, p_banda, jobs = map_dbl(W_6_vs_3cl, ~ .x[["gl_den"]]) + 1),
          file.path(tab, "modelo-final-testes-wald.csv"))

# R-024: a mesma população (todas as médias de job retidas que todos os modelos preveem) e a mesma agregação
erros <- bind_rows(err_fis |> select(all_of(chave), modelo, erro, parametros) |> group_by(modelo) |>
                     mutate(parametros = sum(parametros[!duplicated(paste(host, memoria, direcao))])) |> ungroup(),
                   err_est |> select(all_of(chave), modelo, erro, parametros), err_cel |> select(all_of(chave), modelo, erro, parametros))
comum <- erros |> group_by(across(all_of(chave))) |> summarise(ok = sum(!is.na(erro)) == n_distinct(erros$modelo), .groups = "drop") |> filter(ok)
erros <- erros |> semi_join(comum, by = chave)
# IC95% da mediana por bootstrap de jobs retidos (reamostra os jobs dentro de cada host, as linhas do job juntas)
jobs_te <- distinct(erros, host, indice)
# Mediana ponderada pelas contagens dos jobs (o mesmo que repetir as linhas do job sorteado; R-029)
jobs_te <- jobs_te |> mutate(job = paste(host, indice))
W_te <- pesos_jobs(jobs_te, NBOOT)
boot_med <- sapply(split(erros, erros$modelo), function(e) {
  o <- order(e$erro); v <- e$erro[o]; j <- match(paste(e$host, e$indice)[o], jobs_te$job)
  apply(W_te, 2, function(w) { cs <- cumsum(w[j]); N <- cs[length(cs)]
    if (N %% 2) v[which(cs >= (N + 1) / 2)[1]] else (v[which(cs >= N / 2)[1]] + v[which(cs >= N / 2 + 1)[1]]) / 2 })
}) |> t()
cat(sprintf("BOOT_MEDIANA %d reamostragens, %d modelos\n", ncol(boot_med), nrow(boot_med)))
conf_med <- erros |> group_by(modelo, host, memoria, direcao) |> summarise(med = median(erro), .groups = "drop")
comparacao <- erros |> group_by(modelo) |>
  summarise(parametros = first(parametros), erro_mediano = median(erro), erro_p90 = quantile(erro, .9), linhas = n(), .groups = "drop") |>
  left_join(conf_med |> group_by(modelo) |> summarise(erro_mediano_das_configuracoes = median(med), .groups = "drop"), by = "modelo") |>
  mutate(erro_inf = apply(boot_med, 1, quantile, .025)[modelo], erro_sup = apply(boot_med, 1, quantile, .975)[modelo],
         familia = case_when(grepl("^físico", modelo) ~ "físico (WLS, peso 1/t²)", grepl("^ANOVA", modelo) ~ "estatístico (log t)",
                             TRUE ~ "referência, não é modelo"))
# AIC só como descrição: supõe linhas independentes (R-022); a escolha é pelo erro nos jobs retidos, que respeita o job
melhor_aic <- fis_conf |> filter(!grepl("sem leitura física", modelo)) |> group_by(host, memoria, direcao) |> slice_min(AIC, n = 1) |> ungroup() |> count(modelo, name = "vence_aic")
comparacao <- comparacao |> left_join(melhor_aic, by = "modelo") |> mutate(vence_aic = if_else(familia == "físico (WLS, peso 1/t²)", coalesce(vence_aic, 0L), NA_integer_)) |>
  arrange(parametros)
comp_est <- comparacao |> filter(familia != "físico (WLS, peso 1/t²)")
write_csv(comparacao, file.path(tab, "modelo-final-comparacao.csv"))
# Regra de entrada (05/12) conferida nos jobs retidos: cada termo escolhido reduz o erro mediano em >= REGRA_GANHO no
# total ou num fabricante, em relação ao passo anterior
amd_hosts <- c("lunaris", "sirius")
med3 <- function(nm) { e <- err_fis |> filter(modelo == nm)
  c(total = median(e$erro), nvidia = median(e$erro[!e$host %in% amd_hosts]), amd = median(e$erro[e$host %in% amd_hosts])) }
passos <- tibble(de = c("físico, pedaço em 6 classes", "físico + cópia pequena"), para = c("físico + cópia pequena", ESC)) |>
  mutate(ganho = map2(de, para, ~ med3(.x) - med3(.y)), ganho_total = map_dbl(ganho, "total"), ganho_nvidia = map_dbl(ganho, "nvidia"),
         ganho_amd = map_dbl(ganho, "amd")) |> select(-ganho)
write_csv(passos, file.path(tab, "modelo-final-passos.csv"))
stopifnot(all(pmax(passos$ganho_total, passos$ganho_nvidia, passos$ganho_amd) >= REGRA_GANHO))

# Coeficientes do modelo escolhido, ajustado em todos os jobs aprovados, com IC95% robusto por job (R-022). β_g é a
# banda das cópias de 16 MiB ou mais: 1/(b_bytes + b_bytes:grande), com o IC da soma pela mesma matriz robusta.
coefs <- d |> nest(g = -c(host, memoria, direcao)) |> mutate(cf = map(g, function(g) {
  m <- lm(FO_ESC, data = g, weights = 1 / us^2); cf <- coef(m)
  ci <- ic_job(m, g$indice); G <- ci$G[1]; ci <- as.matrix(ci[, c("inf", "sup")]) |> `rownames<-`(ci$termo)
  V <- vcov_job(m, g$indice); sg <- sqrt(V["bytes", "bytes"] + V["bytes:grande", "bytes:grande"] + 2 * V["bytes", "bytes:grande"])
  bg <- cf[["bytes"]] + cf[["bytes:grande"]]; q <- qt(.975, G - 1)
  al <- grep("^k:cls6", names(cf), value = TRUE)
  bind_rows(tibble(termo = "c0 (µs)", classe = NA, est = cf[["(Intercept)"]], inf = ci["(Intercept)", 1], sup = ci["(Intercept)", 2]),
            tibble(termo = "c_p, cópia pequena (µs)", classe = NA, est = cf[["peq"]], inf = ci["peq", 1], sup = ci["peq", 2]),
            tibble(termo = "alfa (µs por chamada)", classe = sub("^k:cls6", "", al), est = cf[al], inf = ci[al, 1], sup = ci[al, 2]),
            tibble(termo = "beta (GB/s)", classe = NA, est = 1e-3 / cf[["bytes"]], inf = 1e-3 / ci["bytes", 2], sup = 1e-3 / ci["bytes", 1]),
            tibble(termo = "a_g, regime grande (µs)", classe = NA, est = cf[["grande"]], inf = ci["grande", 1], sup = ci["grande", 2]),
            tibble(termo = "beta_g, cópias de 16 MiB ou mais (GB/s)", classe = NA, est = 1e-3 / bg, inf = 1e-3 / (bg + q * sg), sup = 1e-3 / (bg - q * sg)))
})) |> select(-g) |> unnest(cf)
write_csv(coefs, file.path(tab, "modelo-final-coeficientes.csv"))
# Figura do slide 5 (R-026: substitui a G4s, que saía com letra de 7 pt): o custo de cada chamada, α, por classe de
# tamanho do pedaço, no modelo escolhido, num host NVIDIA (Poti2) e num AMD (Lunaris), pinned, CPU→GPU, com IC95%
# robusto por job; no tamanho exato do slide.
ax <- coefs |> filter(host %in% c("poti2", "lunaris"), memoria == "pinned", direcao == "H2D", termo == "alfa (µs por chamada)") |>
  mutate(classe = factor(classe, classes6, labels = c("≤1", "4", "16", "64", "256", "≥1024")),
         host = factor(host, c("poti2", "lunaris"), c("Poti2 (NVIDIA)", "Lunaris (AMD)")))
pa5 <- ggplot(ax, aes(classe, est, group = host, colour = host, shape = host)) + geom_line(linewidth = .9) +
  geom_errorbar(aes(ymin = inf, ymax = sup), width = .25, colour = "#1E1E1E") + geom_point(size = 2.6) +
  scale_colour_manual(values = c("#C60000", "#1E1E1E"), name = NULL) + scale_shape_manual(values = c(16, 17), name = NULL) +
  scale_y_continuous(limits = c(0, NA), expand = expansion(mult = c(0, .08))) +
  labs(x = "tamanho do pedaço B/K (KiB)", y = "custo por chamada α (µs)", caption = "pinned, CPU→GPU; IC95%") + tema_slide() +
  guides(colour = guide_legend(nrow = 2), shape = guide_legend(nrow = 2)) +
  theme(legend.position = "top", legend.margin = margin(0, 0, 0, 0), legend.box.margin = margin(0, 0, -6, 0))
salva_slide(pa5 + theme(axis.text.x = element_text(angle = 45, hjust = 1)), file.path(fig, "M13s-alfa-por-pedaco-slide.png"), 3.75, 3.7)

# Diagnóstico do modelo escolhido (Aula 24; R-023) nas 44 configurações, ajuste em todos os jobs aprovados:
# resíduo padronizado (linearidade e forma), Q-Q (normalidade), escala-locação (variância), ordem do job
# (independência) e distância de Cook (influência). Com as condições de um job dependentes, a ordem do job e o Cook
# por linha são leituras descritivas.
dg <- d |> nest(g = -c(host, memoria, direcao)) |> mutate(r = map(g, function(g) {
  m <- lm(FO_ESC, data = g, weights = 1 / us^2)
  tibble(indice = g$indice, bytes = g$bytes, k = g$k, ajustado = fitted(m), res = rstandard(m), cook = cooks.distance(m), n = nrow(g)) })) |>
  select(host, memoria, direcao, r) |> unnest(r)
diag_tab <- dg |> group_by(host, memoria, direcao) |>
  summarise(n = first(n), jobs = n_distinct(indice), frac_res_acima_2 = mean(abs(res) > 2), frac_res_acima_3 = mean(abs(res) > 3),
            cor_qq = cor(sort(res), qnorm(ppoints(n()))), cor_absres_ajustado = cor(abs(res), ajustado, method = "spearman"),
            cor_res_ordem_job = cor(res, indice, method = "spearman"), cook_max = max(cook), frac_cook_acima_4n = mean(cook > 4 / n),
            .groups = "drop")
write_csv(diag_tab, file.path(tab, "modelo-final-diagnostico.csv"))
legd <- function(...) legenda(..., "Modelo escolhido (α em 6 classes de pedaço, cópia pequena e 2 regimes de banda), ajuste ponderado (peso 1/t²) com todos os jobs aprovados.")
pdat <- dg |> filter(memoria == "pinned", direcao == "H2D") |> mutate(host = factor(host, ordem), tam = factor(tamanhos[log(bytes / 1024, 4) + 1], tamanhos))
pd <- ggplot(pdat, aes(tam, res)) + geom_hline(yintercept = c(-2, 2), colour = "grey60", linetype = 2) + geom_hline(yintercept = 0, colour = "#C60000") +
  geom_jitter(width = .2, height = 0, size = .4, alpha = .3) + facet_wrap(~host, ncol = 4) +
  labs(x = "tamanho da cópia B (categoria)", y = "resíduo padronizado",
       caption = legd("Pinned, da CPU para a GPU; os 4 valores de K juntos; tracejado em ±2. Linearidade: sem tendência com o tamanho.")) +
  tema_cmp223() + theme(axis.text.x = element_text(angle = 90, vjust = .5, hjust = 1))
ggsave(file.path(fig, "M8-modelo-final-residuos.pdf"), pd, width = 10, height = 6.5)
ggsave(file.path(fig, "M8-modelo-final-residuos.png"), pd, width = 10, height = 6.5, dpi = 150)
pq <- ggplot(pdat, aes(sample = res)) + stat_qq(size = .4, alpha = .4) + stat_qq_line(colour = "#C60000") + facet_wrap(~host, ncol = 4) +
  labs(x = "quantil teórico da normal", y = "quantil do resíduo padronizado",
       caption = legd("Pinned, da CPU para a GPU. Normalidade: pontos sobre a reta; curva nas pontas = caudas pesadas.")) + tema_cmp223()
ps <- ggplot(pdat, aes(ajustado / 1000, sqrt(abs(res)))) + geom_point(size = .4, alpha = .3) + facet_wrap(~host, ncol = 4, scales = "free_x") +
  scale_x_continuous(limits = c(0, NA)) + scale_y_continuous(limits = c(0, NA)) +
  labs(x = "tempo ajustado (ms)", y = "√|resíduo padronizado|",
       caption = legd("Pinned, da CPU para a GPU. Escala-locação: faixa de altura constante = variância relativa constante, o que o peso 1/t² pretende.")) + tema_cmp223()
# Resumo das 44 configurações: fração de resíduos além de ±2 (≈ 5% numa normal) e fração de pontos influentes (Cook > 4/n)
rs <- diag_tab |> mutate(host = factor(host, rev(ordem)), conf = paste(memoria, ifelse(direcao == "H2D", "CPU→GPU", "GPU→CPU"))) |>
  select(host, conf, `resíduos com |r| > 2 (%)` = frac_res_acima_2, `pontos com Cook > 4/n (%)` = frac_cook_acima_4n) |>
  pivot_longer(-c(host, conf), names_to = "medida", values_to = "v")
pr <- ggplot(rs, aes(100 * v, host, shape = conf, colour = conf)) + geom_vline(xintercept = 5, colour = "grey60", linetype = 2) +
  geom_point(size = 2) + facet_wrap(~medida, ncol = 2) + scale_x_continuous(limits = c(0, NA)) +
  scale_shape_manual(values = c(16, 17, 15, 4)) + scale_colour_manual(values = c("#C60000", "#7A0000", "#1E1E1E", "grey50")) +
  labs(x = "% das médias de job da configuração", y = NULL, shape = NULL, colour = NULL,
       caption = legd("As 44 configurações host × memória × direção. Tracejado em 5%: a fração de |r| > 2 esperada numa normal.")) +
  tema_cmp223() + theme(legend.position = "bottom")
for (x in list(list(pq, "M10-modelo-final-qq", 6.5), list(ps, "M11-modelo-final-escala-locacao", 6.5), list(pr, "M12-modelo-final-diagnostico-44", 6))) {
  ggsave(file.path(fig, paste0(x[[2]], ".pdf")), x[[1]], width = 10, height = x[[3]])
  ggsave(file.path(fig, paste0(x[[2]], ".png")), x[[1]], width = 10, height = x[[3]], dpi = 150)
}

# Figura da escolha (R-024): a mesma população e a mesma agregação para todos os modelos. Ponto cinza = mediana de uma
# configuração; vermelho = mediana de todas as médias de job retidas, com IC95% por bootstrap de jobs.
ord_m <- comparacao$modelo
pts <- conf_med |> mutate(modelo = factor(modelo, rev(ord_m)))
cmp <- comparacao |> mutate(modelo = factor(modelo, rev(ord_m)))
pe <- ggplot(pts, aes(100 * med, modelo)) + geom_jitter(height = .15, width = 0, size = 1, alpha = .5, colour = "grey40") +
  geom_errorbarh(data = cmp, aes(y = modelo, xmin = 100 * erro_inf, xmax = 100 * erro_sup), height = .3, colour = "#C60000", inherit.aes = FALSE) +
  geom_point(data = cmp, aes(100 * erro_mediano), size = 3, colour = "#C60000") +
  geom_text(data = cmp, aes(100 * erro_mediano, label = paste0(virg(100 * erro_mediano), "% · ", fmtn(parametros), " parâmetros")),
            hjust = -0.15, vjust = -0.7, size = 2.5) +
  scale_x_continuous(limits = c(0, NA), expand = expansion(mult = c(0, .12))) +
  labs(x = "erro de previsão nos jobs fora do ajuste (%)", y = NULL,
       caption = NULL) +   # a legenda completa fica na legenda LaTeX (mesma população, bootstrap de jobs)
  tema_cmp223(8.5) + theme(axis.text = element_text(size = 7.5), axis.title = element_text(size = 8))
ggsave(file.path(fig, "M9-escolha-do-modelo.pdf"), pe, width = 5.4, height = 2.75)   # tamanho de impressão (largura do texto): letra de 7,5 pt
ggsave(file.path(fig, "M9-escolha-do-modelo.png"), pe, width = 5.4, height = 2.75, dpi = 200)

# Valores citados no texto (lidos por numeros.R)
fr <- setNames(tabela_anova$frac, tabela_anova$termo)
cm <- split(comparacao, comparacao$modelo)   # nomeado pelo próprio modelo
v <- tribble(~macro, ~valor,
  "nMFVarB", virg(100 * fr[["Bf"]]), "nMFVarK", virg(100 * fr[["Kf"]]), "nMFVarBK", virg(100 * fr[["Bf:Kf"]]),
  "nMFVarHost", virg(100 * fr[["host"]]), "nMFVarHostB", virg(100 * fr[["host:Bf"]]), "nMFVarMem", virg(100 * fr[["memoria"]]),
  "nMFVarDir", virg(100 * fr[["direcao"]], 3), "nMFVarRes", virg(100 * fr[["Residuals"]], 3),
  "nMFVarTres", virg(100 * (fr[["Bf"]] + fr[["Kf"]] + fr[["Bf:Kf"]])),
  "nMFTermos", as.character(sum(tabela_anova$termo != "Residuals")), "nMFBoot", formatC(NBOOT, format = "d", big.mark = "."),
  "nMFPodaEstavelUm", virg(100 * mean(estab["um", ]), 0), "nMFPodaEstavelMil", virg(100 * mean(estab["mil", ]), 0),
  "nMFVarBInf", virg(100 * tabela_anova$frac_inf[tabela_anova$termo == "Bf"], 2), "nMFVarBSup", virg(100 * tabela_anova$frac_sup[tabela_anova$termo == "Bf"], 2),
  "nMFVarHostInf", virg(100 * tabela_anova$frac_inf[tabela_anova$termo == "host"]), "nMFVarHostSup", virg(100 * tabela_anova$frac_sup[tabela_anova$termo == "host"]),
  "nMFLinhasRetidas", fmtn(nrow(comum)),
  "nMFErroSeisInf", virg(100 * cm[["físico, pedaço em 6 classes"]]$erro_inf), "nMFErroSeisSup", virg(100 * cm[["físico, pedaço em 6 classes"]]$erro_sup),
  "nMFErroHockneyConf", virg(100 * cm[["físico, 3 parâmetros (Hockney)"]]$erro_mediano_das_configuracoes),
  "nMFErroSeisConf", virg(100 * cm[["físico, pedaço em 6 classes"]]$erro_mediano_das_configuracoes),
  "nMFErroAnovaUmConf", virg(100 * cm[["ANOVA podada em 1%"]]$erro_mediano_das_configuracoes),
  "nMFDiagResDoisMax", virg(100 * max(diag_tab$frac_res_acima_2)), "nMFDiagResDoisMediana", virg(100 * median(diag_tab$frac_res_acima_2)),
  "nMFDiagCookMax", virg(100 * max(diag_tab$frac_cook_acima_4n)), "nMFDiagQQMin", virg(min(diag_tab$cor_qq), 2),
  "nMFDiagPiorConf", { w <- diag_tab |> slice_max(frac_res_acima_2, n = 1)
                       paste0(tools::toTitleCase(w$host), " ", w$memoria, " ", ifelse(w$direcao == "H2D", "CPU$\\rightarrow$GPU", "GPU$\\rightarrow$CPU")) },
  "nMFErroHockney", virg(100 * cm[["físico, 3 parâmetros (Hockney)"]]$erro_mediano),
  "nMFErroDuas", virg(100 * cm[["físico, pedaço em 2 classes"]]$erro_mediano),
  "nMFErroTres", virg(100 * cm[["físico, pedaço em 3 classes"]]$erro_mediano),
  "nMFErroSeis", virg(100 * cm[["físico, pedaço em 6 classes"]]$erro_mediano),
  "nMFErroPeq", virg(100 * cm[["físico + cópia pequena"]]$erro_mediano),
  "nMFErroEsc", virg(100 * cm[[ESC]]$erro_mediano, 2), "nMFErroEscInf", virg(100 * cm[[ESC]]$erro_inf, 2), "nMFErroEscSup", virg(100 * cm[[ESC]]$erro_sup, 2),
  "nMFErroEscPnoventa", virg(100 * cm[[ESC]]$erro_p90), "nMFParEsc", fmtn(cm[[ESC]]$parametros), "nMFParEscConf", as.character(cm[[ESC]]$parametros / nrow(por_conf)),
  "nMFErroEscConf", virg(100 * cm[[ESC]]$erro_mediano_das_configuracoes),
  "nMFErroNoveCzero", virg(100 * cm[["físico, c0 em 9 classes (sem leitura física)"]]$erro_mediano),
  "nMFFpeq", as.character(sum(por_conf$p_peq < .001)), "nMFFbanda", as.character(sum(por_conf$p_banda < .001)),
  "nMFRegra", virg(100 * REGRA_GANHO), "nMFErroSeisAmd", virg(100 * med3("físico, pedaço em 6 classes")[["amd"]]),
  "nMFLimPeq", paste0(LIM_PEQ / 1024, "~KiB"), "nMFLimBanda", paste0(LIM_BANDA / 2^20, "~MiB"),
  "nMFErroSeisPnoventa", virg(100 * cm[["físico, pedaço em 6 classes"]]$erro_p90),
  "nMFErroAnovaUm", virg(100 * cm[["ANOVA podada em 1%"]]$erro_mediano),
  "nMFErroAnovaMil", virg(100 * cm[["ANOVA podada em 0,1%"]]$erro_mediano),
  "nMFErroTabela", virg(100 * cm[["tabela completa (média por célula)"]]$erro_mediano, 2),
  "nMFParHockney", fmtn(cm[["físico, 3 parâmetros (Hockney)"]]$parametros),
  "nMFParSeis", fmtn(cm[["físico, pedaço em 6 classes"]]$parametros),
  "nMFParAnovaUm", fmtn(cm[["ANOVA podada em 1%"]]$parametros),
  "nMFParAnovaMil", fmtn(cm[["ANOVA podada em 0,1%"]]$parametros),
  "nMFParTabela", fmtn(cm[["tabela completa (média por célula)"]]$parametros),
  "nMFVenceAIC", as.character(cm[[ESC]]$vence_aic),
  "nMFConf", as.character(nrow(por_conf)),
  "nMFFseis", as.character(sum(por_conf$p_6_vs_3cl < .001)), "nMFFtres", as.character(sum(por_conf$p_6_vs_3par < .001)),
  "nMFPiorConf", { w <- fis_conf |> filter(modelo == ESC) |> slice_max(erro_mediano, n = 1)
                   paste0(tools::toTitleCase(w$host), " ", w$memoria, " ", ifelse(w$direcao == "H2D", "CPU$\\rightarrow$GPU", "GPU$\\rightarrow$CPU")) },
  "nMFPiorErro", virg(100 * max(fis_conf$erro_mediano[fis_conf$modelo == ESC])))
ex <- coefs |> filter(host == "poti2", memoria == "pinned", direcao == "H2D")
al <- ex |> filter(termo == "alfa (µs por chamada)")
lu <- coefs |> filter(host == "lunaris", memoria == "pinned", direcao == "H2D")
v <- bind_rows(v, tribble(~macro, ~valor,
  "nMFExCzero", virg(ex$est[ex$termo == "c0 (µs)"], 3), "nMFExCzeroInf", virg(ex$inf[ex$termo == "c0 (µs)"], 3), "nMFExCzeroSup", virg(ex$sup[ex$termo == "c0 (µs)"], 3),
  "nMFExAlfaPeq", virg(al$est[al$classe == "1 KiB"], 2), "nMFExAlfaPeqInf", virg(al$inf[al$classe == "1 KiB"], 2), "nMFExAlfaPeqSup", virg(al$sup[al$classe == "1 KiB"], 2),
  "nMFExAlfaGr", virg(al$est[al$classe == "1 MiB ou mais"], 1), "nMFExAlfaGrInf", virg(al$inf[al$classe == "1 MiB ou mais"], 1), "nMFExAlfaGrSup", virg(al$sup[al$classe == "1 MiB ou mais"], 1),
  "nMFExBeta", virg(ex$est[ex$termo == "beta (GB/s)"], 1), "nMFExBetaInf", virg(ex$inf[ex$termo == "beta (GB/s)"], 1), "nMFExBetaSup", virg(ex$sup[ex$termo == "beta (GB/s)"], 1),
  "nMFExPeq", virg(ex$est[ex$termo == "c_p, cópia pequena (µs)"], 2), "nMFExPeqInf", virg(ex$inf[ex$termo == "c_p, cópia pequena (µs)"], 2), "nMFExPeqSup", virg(ex$sup[ex$termo == "c_p, cópia pequena (µs)"], 2),
  "nMFLuAlfaPeq", virg(lu$est[lu$termo == "alfa (µs por chamada)" & lu$classe == "1 KiB"], 1),
  "nMFLuAlfaGr", virg(lu$est[lu$termo == "alfa (µs por chamada)" & lu$classe == "1 MiB ou mais"], 1),
  "nMFLuPeq", virg(lu$est[lu$termo == "c_p, cópia pequena (µs)"], 1),
  "nMFExBetaG", virg(ex$est[ex$termo == "beta_g, cópias de 16 MiB ou mais (GB/s)"], 1),
  "nMFExBetaGInf", virg(ex$inf[ex$termo == "beta_g, cópias de 16 MiB ou mais (GB/s)"], 1), "nMFExBetaGSup", virg(ex$sup[ex$termo == "beta_g, cópias de 16 MiB ou mais (GB/s)"], 1)))
write_csv(v |> mutate(origem = "modelo-final-*.csv (entrega-e3/R/modelo_final.R)"), file.path(tab, "modelo-final-valores.csv"))
print(comparacao |> select(modelo, parametros, erro_mediano, erro_inf, erro_sup, erro_mediano_das_configuracoes, vence_aic), width = 200)
print(tabela_anova |> head(8)); print(rowMeans(estab)); print(summary(diag_tab))
cat("MODELO_FINAL_OK\n")
