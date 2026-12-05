# Validação adicional do modelo escolhido (verificação de 05/12/2026; Aulas 24 e 25; Jain, caps. 14 e 15).
#
# modelo_final.R escolhe o modelo e o valida numa divisão (ajuste nos jobs ímpares, erro nos pares). Aqui se confere,
# com o mesmo modelo (t = c0 + Σ α_s·K·[B/K ∈ s] + B/β, peso 1/t², por host × memória × direção):
#  1. outras divisões: a inversa (pares → ímpares) e 5 dobras de jobs inteiros sorteadas dentro do host;
#  2. validação externa: ajuste em todos os jobs aprovados da campanha final e previsão das médias de job da campanha
#     de 28/10 (outro mês, mesmos 11 hosts e 160 condições). O piso é a média de cada célula da campanha final usada
#     como previsão: ruído entre jobs mais a mudança real dos hosts entre campanhas;
#  3. erro por fabricante (NVIDIA, CUDA; AMD, HIP) e por host;
#  4. cobertura do intervalo de predição de 95% da média de um job novo nos jobs retidos (Aula 24, slide 20);
#  5. falta de ajuste: células (B, K) em que a média dos jobs se afasta da previsão, nas duas campanhas;
#  6. a hipótese do peso: o peso 1/t² supõe desvio relativo constante; mede-se o coeficiente de variação entre jobs de
#     cada célula e refaz-se o ajuste com peso 1/variância da célula (o remédio da Aula 25 quando a variância é medida);
#  7. classes mais finas: um α por tamanho de pedaço distinto (13 valores, de 16 B a 256 MiB);
#  8. independência entre jobs no tempo: resíduo médio de cada job contra a ordem de início (Spearman e lag 1);
#  9. leitura física: β contra a capacidade de referência do enlace, sinal de c0 e o custo de uma cópia de uma chamada
#     sem bytes, c0 + α(até 1 KiB).
# Uso: Rscript entrega-e3/R/validacao_modelo.R <tabelas> <hardware-ordem.csv> <figuras> <dados-campanha-final> <dados-campanha-28-10>
invisible(Sys.setlocale("LC_CTYPE", "C.UTF-8"))
suppressMessages({library(readr); library(dplyr); library(tidyr); library(purrr); library(ggplot2)})
aqui <- dirname(sub("--file=", "", grep("--file=", commandArgs(FALSE), value = TRUE)))
source(file.path(aqui, "tema.R")); source(file.path(aqui, "inferencia_job.R"))
a <- commandArgs(trailingOnly = TRUE); tab <- a[1]; hw <- read_csv(a[2], show_col_types = FALSE); fig <- a[3]; dfin <- a[4]; dant <- a[5]
set.seed(20261205)
virg <- function(x, d = 1) formatC(x, format = "f", digits = d, decimal.mark = ",", big.mark = ".")
pct <- function(x, d = 1) virg(100 * x, d)
cl6 <- c("1 KiB", "4 KiB", "16 KiB", "64 KiB", "256 KiB", "1 MiB ou mais")
cl9 <- c("1 KiB", "4 KiB", "16 KiB", "64 KiB", "256 KiB", "1 MiB", "4 MiB", "16 MiB", "64 MiB ou mais")
# Modelo escolhido (modelo_final.R): α por classe de pedaço (6 classes), custo extra do caminho de cópias pequenas
# (pedaço de até 16 KiB) e um segundo regime de banda para cópias de 16 MiB ou mais
FO <- us ~ peq + k:cls6 + bytes * grande
amd <- hw$host[grepl("HIP", hw$runtime)]
nome <- function(h) paste0(toupper(substr(h, 1, 1)), substring(h, 2))
tam <- function(b) ifelse(b >= 2^20, paste0(b / 2^20, "~MiB"), paste0(b / 1024, "~KiB"))
seta <- c(H2D = "CPU$\\rightarrow$GPU", D2H = "GPU$\\rightarrow$CPU")
prep <- function(x) x |> mutate(ped = bytes / k, lp = round(log(ped / 1024, 4)),
                                cls6 = factor(cl6[pmin(pmax(lp, 0), 5) + 1], cl6), cls9 = factor(cl9[pmin(pmax(lp, 0), 8) + 1], cl9), cls13 = factor(lp),
                                peq = as.numeric(ped <= 16384), grande = as.numeric(bytes >= 16 * 2^20), job = paste(host, indice))
ajusta <- function(g, fo = FO, w = NULL) { g$.w <- if (is.null(w)) 1 / g$us^2 else w; lm(fo, data = g, weights = .w) }
d <- read_csv(file.path(tab, "medias-por-job.csv"), show_col_types = FALSE) |> filter(!reprovado) |> mutate(us = media_job) |> prep()
cfg <- d |> nest(g = -c(host, memoria, direcao))

# 1 e 3. divisões alternativas e erro por fabricante
val <- function(treino, fo = FO, peso = "rel") cfg |> mutate(e = map(g, function(g) {
  tr <- g[treino(g), ]; te <- g[!treino(g), ]
  w <- if (peso == "var") { v <- tr |> group_by(bytes, k) |> mutate(v = var(us)) |> pull(v); 1 / v } else NULL
  m <- ajusta(tr, fo, w); tibble(job = te$job, bytes = te$bytes, k = te$k, err = abs(suppressWarnings(predict(m, te)) / te$us - 1)) })) |>
  select(-g) |> unnest(e)
impar <- function(g) g$indice %% 2 == 1
dob <- d |> distinct(host, job) |> group_by(host) |> mutate(dobra = sample(rep(1:5, length.out = n()))) |> ungroup()
cfg <- cfg |> mutate(g = map(g, ~ left_join(.x, select(dob, job, dobra), by = "job")))
cinco <- function(fo = FO, peso = "rel") bind_rows(lapply(1:5, function(f) val(function(g) g$dobra != f, fo, peso)))
e_imp <- val(impar)
divisoes <- list(`ímpares → pares (a do relatório)` = e_imp, `pares → ímpares` = val(function(g) !impar(g)),
                 `5 dobras de jobs` = cinco(), `5 dobras, peso 1/variância da célula` = cinco(peso = "var"),
                 `5 dobras, modelo anterior (6 classes, sem os termos de cópia pequena e de banda)` = cinco(us ~ k:cls6 + bytes),
                 `5 dobras, c0 próprio em cada uma de 9 classes (sem leitura física)` = cinco(us ~ cls9 + k:cls9 + bytes))
res <- imap_dfr(divisoes, ~ tibble(validacao = .y, linhas = nrow(.x), erro_mediano = median(.x$err), erro_p90 = unname(quantile(.x$err, .9)),
                                    erro_mediano_nvidia = median(.x$err[!.x$host %in% amd]), erro_mediano_amd = median(.x$err[.x$host %in% amd])))

# 2. validação externa na campanha de 28/10
fj <- read_csv(file.path(dant, "verificacao-jobs.csv"), show_col_types = FALSE) |> select(host, indice, reprovado)
fe <- read_csv(file.path(dant, "verificacao-celulas.csv.gz"), show_col_types = FALSE) |>
  transmute(host, indice, memoria, bytes, direcao, k, us = 1000 * media) |>      # verificacao-celulas está em ms
  left_join(fj, by = c("host", "indice")) |> filter(!reprovado) |> prep()
ext <- cfg |> inner_join(fe |> nest(h = -c(host, memoria, direcao)), by = c("host", "memoria", "direcao")) |>
  mutate(e = map2(g, h, function(g, h) { m <- ajusta(g); cm <- g |> group_by(bytes, k) |> summarise(med = mean(us), .groups = "drop")
    hh <- left_join(h, cm, by = c("bytes", "k"))
    tibble(job = h$job, bytes = h$bytes, k = h$k, us = h$us, prev = predict(m, h), err = abs(prev / us - 1), err_piso = abs(hh$med / hh$us - 1)) })) |>
  select(host, memoria, direcao, e) |> unnest(e)
res <- bind_rows(res, tibble(validacao = "externa: campanha final → campanha de 28/10", linhas = nrow(ext), erro_mediano = median(ext$err),
  erro_p90 = unname(quantile(ext$err, .9)), erro_mediano_nvidia = median(ext$err[!ext$host %in% amd]), erro_mediano_amd = median(ext$err[ext$host %in% amd])),
  tibble(validacao = "piso externo: média de cada célula da campanha final → 28/10", linhas = nrow(ext), erro_mediano = median(ext$err_piso),
  erro_p90 = unname(quantile(ext$err_piso, .9)), erro_mediano_nvidia = median(ext$err_piso[!ext$host %in% amd]), erro_mediano_amd = median(ext$err_piso[ext$host %in% amd])))
write_csv(res, file.path(tab, "modelo-validacao-resumo.csv"))
piso_int <- cfg |> mutate(e = map(g, function(g) { tr <- g[impar(g), ]; te <- g[!impar(g), ]
  cm <- tr |> group_by(bytes, k) |> summarise(med = mean(us), .groups = "drop"); te <- left_join(te, cm, by = c("bytes", "k"))
  tibble(err = abs(te$med / te$us - 1)) })) |> select(host, e) |> unnest(e) |> group_by(host) |> summarise(piso_interno = median(err), .groups = "drop")
por_host <- e_imp |> group_by(host) |> summarise(interna = median(err), .groups = "drop") |> left_join(piso_int, by = "host") |>
  left_join(ext |> group_by(host) |> summarise(externa = median(err), piso = median(err_piso), .groups = "drop"), by = "host")
write_csv(por_host, file.path(tab, "modelo-validacao-por-host.csv"))

# 4. cobertura do intervalo de predição de 95% da média de um job novo (mesma fórmula de modelo.R: robusto por job)
cob <- cfg |> mutate(c = map(g, function(g) { tr <- g[impar(g), ]; te <- g[!impar(g), ]; m <- ajusta(tr); V <- vcov_job(m, tr$job)
  X <- model.matrix(delete.response(terms(m)), te)[, !is.na(coef(m)), drop = FALSE]; b <- coef(m)[!is.na(coef(m))]
  fit <- drop(X %*% b); se <- sqrt(rowSums((X %*% V) * X)); q <- qt(.975, n_distinct(tr$job) - 1)
  s2 <- sum(weights(m) * residuals(m)^2) / m$df.residual; tibble(dentro = abs(te$us - fit) <= q * sqrt(se^2 + s2 * fit^2)) })) |>
  select(host, memoria, direcao, c) |> unnest(c) |> group_by(host, memoria, direcao) |> summarise(cobertura = mean(dentro), n = n(), .groups = "drop")

# 5. falta de ajuste por célula, nas duas campanhas (razão medido/previsto da média dos jobs)
pr <- cfg |> mutate(p = map(g, ~ .x |> mutate(prev = fitted(ajusta(.x))))) |> select(host, memoria, direcao, p) |> unnest(p) |>
  group_by(host, memoria, direcao, bytes, k) |> summarise(razao = mean(us) / mean(prev), .groups = "drop") |>
  left_join(ext |> group_by(host, memoria, direcao, bytes, k) |> summarise(razao_2810 = mean(us) / mean(prev), .groups = "drop"),
            by = c("host", "memoria", "direcao", "bytes", "k"))
write_csv(pr, file.path(tab, "modelo-validacao-celulas.csv"))
# falta de ajuste estável: a mesma célula fora de 2× nas duas campanhas; mudança entre campanhas: média da célula na
# campanha final contra a de 28/10 fora de 2× (não é o modelo: é o host que mudou)
anom <- pr |> filter((razao > 2 | razao < .5) & (razao_2810 > 2 | razao_2810 < .5)) |> arrange(desc(razao))
mud <- d |> group_by(host, memoria, direcao, bytes, k) |> summarise(fin = mean(us), .groups = "drop") |>
  inner_join(fe |> group_by(host, memoria, direcao, bytes, k) |> summarise(ant = mean(us), .groups = "drop"), by = c("host", "memoria", "direcao", "bytes", "k")) |>
  mutate(razao = fin / ant)
write_csv(mud, file.path(tab, "modelo-validacao-campanhas.csv"))
mud2 <- mud |> filter(razao > 2 | razao < .5)
mud_txt <- if (nrow(mud2)) mud2 |> group_by(host, memoria, direcao, bytes) |>
  summarise(ks = paste(k, collapse = ", "), rmin = min(razao), rmax = max(razao), .groups = "drop") |>
  mutate(t = sprintf("%s %s %s %s (K = %s; %s a %s vezes a média de 28/10)", nome(host), memoria, seta[direcao], tam(bytes), ks, virg(rmin), virg(rmax))) |>
  pull(t) |> paste(collapse = "; ") else "nenhuma"

# 6. coeficiente de variação entre jobs por célula (o que o peso 1/t² supõe constante)
cv <- d |> group_by(host, memoria, direcao, bytes, k) |> summarise(cv = sd(us) / mean(us), .groups = "drop")
cv_peq <- median(cv$cv[cv$memoria == "pinned" & cv$bytes <= 65536]); cv_gr <- median(cv$cv[cv$memoria == "pinned" & cv$bytes >= 2^24])
diag <- read_csv(file.path(tab, "modelo-final-diagnostico.csv"), show_col_types = FALSE)

# 8. independência entre jobs: resíduo relativo médio de cada job pela ordem de início
ini <- read_csv(file.path(dfin, "verificacao-celulas.csv.gz"), show_col_types = FALSE) |> distinct(host, indice, inicio)
ind <- cfg |> mutate(r = map(g, ~ tibble(indice = .x$indice, rel = .x$us / fitted(ajusta(.x)) - 1))) |> select(host, memoria, direcao, r) |> unnest(r) |>
  group_by(host, memoria, direcao, indice) |> summarise(r = mean(rel), .groups = "drop") |> left_join(ini, by = c("host", "indice")) |>
  group_by(host, memoria, direcao) |> arrange(inicio, .by_group = TRUE) |>
  summarise(J = n(), sp = cor(r, seq_along(r), method = "spearman"), lag1 = cor(head(r, -1), tail(r, -1)), .groups = "drop") |>
  mutate(tend = abs(sp) > qnorm(.995) / sqrt(J - 1), dep = abs(lag1) > 2.576 / sqrt(J))

# 9. leitura física
fis <- cfg |> mutate(m = map(g, ajusta), b = map(m, coef), c0 = map_dbl(b, ~ .x[["(Intercept)"]]), cp = map_dbl(b, ~ .x[["peq"]]),
                     beta = map_dbl(b, ~ 1e-3 / .x[["bytes"]]), beta_g = map_dbl(b, ~ 1e-3 / (.x[["bytes"]] + .x[["bytes:grande"]])),
                     lat = map_dbl(b, ~ .x[["(Intercept)"]] + .x[["peq"]] + .x[["k:cls61 KiB"]])) |> select(host, memoria, direcao, c0, cp, beta, beta_g, lat) |>
  left_join(select(hw, host, link_reference_GBps), by = "host") |> mutate(frac_enlace = beta / link_reference_GBps, frac_enlace_g = beta_g / link_reference_GBps)
write_csv(fis, file.path(tab, "modelo-validacao-fisica.csv"))
# alternativa rejeitada por critério físico: um c0 próprio em cada uma de 9 classes (o menor c0 entre classes e configurações)
c0_nove <- cfg |> mutate(v = map_dbl(g, function(g) { b <- coef(ajusta(g, us ~ cls9 + k:cls9 + bytes))
  min(b[["(Intercept)"]] + c(0, b[paste0("cls9", cl9[-1])]), na.rm = TRUE) })) |> pull(v) |> min()

# Figura V1 (material complementar): erro mediano de previsão por host, nos jobs retidos e na campanha de 28/10, com o piso
vf <- por_host |> pivot_longer(c(interna, externa, piso), names_to = "tipo", values_to = "erro") |>
  mutate(host = factor(nome(host), rev(nome(hw$host))),
         tipo = factor(tipo, c("interna", "externa", "piso"), c("jobs retidos da campanha final", "campanha de 28/10 (externa)", "piso: médias de célula → 28/10")))
pv <- ggplot(vf, aes(100 * erro, host, colour = tipo, shape = tipo)) + geom_point(size = 2.2) +
  scale_colour_manual(values = c("#C60000", "#1E1E1E", "grey60"), name = NULL) + scale_shape_manual(values = c(16, 17, 4), name = NULL) +
  scale_x_continuous(limits = c(0, NA), expand = expansion(mult = c(0, .05))) +
  labs(x = "erro relativo mediano de previsão (%)", y = NULL,
       caption = legenda("Modelo escolhido (α em 6 classes de pedaço, caminho de cópias pequenas e regime de banda; peso 1/t²). Hosts na ordem do enlace; Lunaris e Sirius são AMD (HIP).",
                         "Campanha final, jobs aprovados; campanha de 28/10, jobs aprovados.")) +
  tema_cmp223() + theme(legend.position = "top")
ggsave(file.path(fig, "V1-validacao-modelo-por-host.pdf"), pv, width = 7, height = 4.2)
ggsave(file.path(fig, "V1-validacao-modelo-por-host.png"), pv, width = 7, height = 4.2, dpi = 200)

# Lunaris (HIP), pinned CPU→GPU, uma chamada: o tempo das cópias de até 16 KiB contra o de 64 KiB
lu <- d |> filter(host == "lunaris", memoria == "pinned", direcao == "H2D", k == 1) |> group_by(bytes) |> summarise(t = mean(us), .groups = "drop")
r <- split(res, res$validacao)
lista_anom <- if (nrow(anom)) paste(sprintf("%s %s %s %s com K = %d (%s vezes o previsto; %s na campanha de 28/10)", nome(anom$host), anom$memoria,
  seta[anom$direcao], tam(anom$bytes), anom$k, virg(anom$razao), virg(anom$razao_2810)), collapse = "; ") else "nenhuma"
v <- tribble(~macro, ~valor,
  "nMVErroReverso", pct(r[["pares → ímpares"]]$erro_mediano), "nMVErroCinco", pct(r[["5 dobras de jobs"]]$erro_mediano),
  "nMVErroNvidia", pct(r[["ímpares → pares (a do relatório)"]]$erro_mediano_nvidia), "nMVErroAmd", pct(r[["ímpares → pares (a do relatório)"]]$erro_mediano_amd),
  "nMVErroExterno", pct(r[["externa: campanha final → campanha de 28/10"]]$erro_mediano),
  "nMVErroExternoNvidia", pct(r[["externa: campanha final → campanha de 28/10"]]$erro_mediano_nvidia),
  "nMVErroExternoAmd", pct(r[["externa: campanha final → campanha de 28/10"]]$erro_mediano_amd),
  "nMVPisoExterno", pct(r[["piso externo: média de cada célula da campanha final → 28/10"]]$erro_mediano),
  "nMVJobsExternos", as.character(n_distinct(ext$job)),
  "nMVErroPesoVar", pct(r[["5 dobras, peso 1/variância da célula"]]$erro_mediano),
  "nMVErroNoveCzero", pct(r[["5 dobras, c0 próprio em cada uma de 9 classes (sem leitura física)"]]$erro_mediano),
  "nMVErroNoveCzeroAmd", pct(r[["5 dobras, c0 próprio em cada uma de 9 classes (sem leitura física)"]]$erro_mediano_amd),
  "nMVErroAnterior", pct(r[["5 dobras, modelo anterior (6 classes, sem os termos de cópia pequena e de banda)"]]$erro_mediano),
  "nMVErroAnteriorAmd", pct(r[["5 dobras, modelo anterior (6 classes, sem os termos de cópia pequena e de banda)"]]$erro_mediano_amd),
  "nMVErroCincoAmd", pct(r[["5 dobras de jobs"]]$erro_mediano_amd), "nMVErroCincoNvidia", pct(r[["5 dobras de jobs"]]$erro_mediano_nvidia),
  "nMVPisoLunaris", pct(por_host$piso_interno[por_host$host == "lunaris"]), "nMVErroLunaris", pct(por_host$interna[por_host$host == "lunaris"]),
  "nMVCobertura", pct(sum(cob$cobertura * cob$n) / sum(cob$n)), "nMVCoberturaMin", pct(min(cob$cobertura)), "nMVCoberturaMax", pct(max(cob$cobertura)),
  "nMVCelulasDezPct", as.character(sum(abs(pr$razao - 1) > .1)), "nMVCelulas", formatC(nrow(pr), big.mark = ".", format = "d"),
  "nMVAnomalias", lista_anom, "nMVMudancaCampanhas", mud_txt, "nMVMudancaCelulas", as.character(nrow(mud2)),
  "nMVCvPequenas", pct(cv_peq, 2), "nMVCvGrandes", pct(cv_gr, 2), "nMVEscalaInclinada", as.character(sum(abs(diag$cor_absres_ajustado) > .3)),
  "nMVTendencia", as.character(sum(ind$tend)), "nMVDependencia", as.character(sum(ind$dep, na.rm = TRUE)),
  "nMVBetaEnlaceMin", pct(min(c(fis$frac_enlace, fis$frac_enlace_g)), 0), "nMVBetaEnlaceMax", pct(max(c(fis$frac_enlace, fis$frac_enlace_g)), 0),
  "nMVBetaAcimaEnlace", as.character(sum(fis$frac_enlace > 1) + sum(fis$frac_enlace_g > 1)),
  "nMVPeqNvidiaMinConf", { w <- fis |> filter(!host %in% amd) |> slice_min(cp, n = 1); paste(nome(w$host), w$memoria, seta[w$direcao]) },
  "nMVPeqNvidiaMediana", virg(median(fis$cp[!fis$host %in% amd])),
  "nMVPeqNvidiaMin", virg(min(fis$cp[!fis$host %in% amd])), "nMVPeqNvidiaMax", virg(max(fis$cp[!fis$host %in% amd])),
  "nMVPeqLunarisMin", virg(min(fis$cp[fis$host == "lunaris"])), "nMVPeqLunarisMax", virg(max(fis$cp[fis$host == "lunaris"])),
  "nMVPeqSiriusMin", virg(min(fis$cp[fis$host == "sirius"])), "nMVPeqSiriusMax", virg(max(fis$cp[fis$host == "sirius"])),
  "nMVCzeroSiriusMin", virg(min(fis$c0[fis$host == "sirius"])), "nMVCzeroSiriusMax", virg(max(fis$c0[fis$host == "sirius"])),
  "nMVNoveCzeroMin", virg(c0_nove, 0), "nMVRazaoPisoMin", virg(min(por_host$interna / por_host$piso_interno)),
  "nMVRazaoPisoMax", virg(max(por_host$interna / por_host$piso_interno)),
  "nMVRazaoPisoLunaris", virg(por_host$interna[por_host$host == "lunaris"] / por_host$piso_interno[por_host$host == "lunaris"]),
  "nMVCzeroNeg", as.character(sum(fis$c0 < 0)), "nMVCzeroMin", virg(min(fis$c0)),
  "nMVLunarisPequenaMin", virg(min(lu$t[lu$bytes <= 16384])), "nMVLunarisPequenaMax", virg(max(lu$t[lu$bytes <= 16384])), "nMVLunarisSessenta", virg(lu$t[lu$bytes == 65536]), "nMVLatMin", virg(min(fis$lat)), "nMVLatMax", virg(max(fis$lat)))
write_csv(v |> mutate(origem = "modelo-validacao-*.csv (entrega-e3/R/validacao_modelo.R)"), file.path(tab, "modelo-validacao-valores.csv"))
print(res, width = 200); print(por_host); print(anom); print(mud2); print(v, n = 40, width = 200)
cat("VALIDACAO_MODELO_OK\n")
