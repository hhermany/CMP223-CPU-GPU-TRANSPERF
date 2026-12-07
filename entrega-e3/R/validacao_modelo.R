# Validação adicional do modelo escolhido (verificação de 05/12/2026; Aulas 24 e 25; Jain, caps. 14 e 15).
#
# modelo_v5.R escolhe o modelo (protocolo v5) e o testa nos jobs pares. Aqui se confere, com o modelo escolhido
# (primeira chamada e chamadas seguintes por classe de pedaço, banda em 5 trechos, com as restrições físicas; peso
# 1/variância entre jobs da célula; por host × memória × direção; o v4 fica como comparação):
#  1. outras divisões: a inversa (pares → ímpares) e 5 dobras de jobs inteiros sorteadas dentro do host;
#  2. validação externa: ajuste em todos os jobs aprovados da campanha final e previsão das médias de job da campanha
#     de 28/10 (outro mês, mesmos 11 hosts e 160 condições). O baseline de célula é a média (ou a mediana) de cada
#     célula da campanha final usada como previsão: ruído entre jobs mais a mudança real dos hosts entre campanhas.
#     Baseline, não piso (achado R-033): mede a previsibilidade entre jobs, mas não é um limite matemático — a mediana
#     da célula erra menos que a média, e outro estimador poderia errar menos que os dois;
#  3. erro por fabricante (NVIDIA, CUDA; AMD, HIP) e por host;
#  4. cobertura do intervalo de predição de 95% da média de um job novo nos jobs retidos (Aula 24, slide 20);
#  5. falta de ajuste: células (B, K) em que a média dos jobs se afasta da previsão, nas duas campanhas;
#  6. a hipótese do peso: o peso 1/t² (o da primeira versão) supõe desvio relativo constante; mede-se o coeficiente de
#     variação entre jobs de cada célula; o modelo usa peso 1/variância da célula (o remédio da Aula 25 quando a
#     variância é medida), e o 1/t² fica como comparação;
#  7. classes mais finas: um α por tamanho de pedaço distinto (13 valores, de 16 B a 256 MiB);
#  8. independência entre jobs no tempo: resíduo médio de cada job contra a ordem de início (Spearman e lag 1);
#  9. leitura física: β, β2 e β3 contra a capacidade de referência do enlace, os interceptos de cada caminho e o custo
#     de uma cópia de uma chamada sem bytes, c0 + c_p + α(até 1 KiB);
# 10. baseline de célula nos jobs pares: média, mediana e média aparada de cada célula nos ímpares, e a razão entre o
#     erro do modelo e o baseline pela mediana, por configuração.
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
cl7 <- c("1 KiB", "4 KiB", "16 KiB", "64 KiB", "256 KiB", "1 MiB", "4 MiB ou mais")
# Modelo escolhido (modelo_final.R): custo da primeira chamada em cada caminho (pequeno, médio, grande), α por classe de
# pedaço (7 classes) e banda linear por partes no tamanho total (3 trechos), com os limites que a seleção escolheu;
# peso = 1/variância da célula
FO <- us ~ peq + pg + k:cls7 + bytes + h1 + h2
lim <- read_csv(file.path(tab, "modelo-final-limites-escolhidos.csv"), show_col_types = FALSE)
amd <- hw$host[grepl("HIP", hw$runtime)]
nome <- function(h) paste0(toupper(substr(h, 1, 1)), substring(h, 2))
tam <- function(b) ifelse(b >= 2^20, paste0(b / 2^20, "~MiB"), paste0(b / 1024, "~KiB"))
seta <- c(H2D = "CPU$\\rightarrow$GPU", D2H = "GPU$\\rightarrow$CPU")
prep <- function(x) x |> mutate(ped = bytes / k, lp = round(log(ped / 1024, 4)),
                                cls6 = factor(cl6[pmin(pmax(lp, 0), 5) + 1], cl6), cls9 = factor(cl9[pmin(pmax(lp, 0), 8) + 1], cl9), cls13 = factor(lp),
                                cls7 = factor(cl7[pmin(pmax(lp, 0), 6) + 1], cl7),
                                peq = as.numeric(ped <= lim$lim_peq_bytes), pg = as.numeric(ped >= lim$lim_grande_bytes),
                                h1 = pmax(bytes - lim$lim_banda1_bytes, 0), h2 = pmax(bytes - lim$lim_banda2_bytes, 0),
                                job = paste(host, indice))
ajusta <- function(g, fo = FO, w = NULL) { g$.w <- if (is.null(w)) 1 / ave(g$us, g$bytes, g$k, FUN = sd)^2 else w; lm(fo, data = g, weights = .w) }
d <- read_csv(file.path(tab, "medias-por-job.csv"), show_col_types = FALSE) |> filter(!reprovado) |> mutate(us = media_job) |> prep()
cfg <- d |> nest(g = -c(host, memoria, direcao))
# O modelo escolhido pelo protocolo v5 (modelo_v5.R): ajuste com as restrições físicas pelas funções comuns
# (modelo_comum.R, num ambiente próprio para não misturar com as colunas daqui); o v4 (FO, lm) fica como comparação
cm <- new.env(); sys.source(file.path(aqui, "modelo_comum.R"), envir = cm)
esc <- readRDS(file.path(tab, "modelo-v5-escolhido.rds")); mdE <- cm$md_de(esc$cE)
ajusta_esc <- function(treino, teste) cm$preve(mdE, TRUE, treino, teste) |> mutate(job = paste(host, indice))

# 1 e 3. divisões alternativas e erro por fabricante
val <- function(treino, fo = FO, peso = "var") cfg |> mutate(e = map(g, function(g) {
  tr <- g[treino(g), ]; te <- g[!treino(g), ]
  w <- if (peso == "rel") 1 / tr$us^2 else NULL   # "rel": o peso anterior, 1/t²
  m <- ajusta(tr, fo, w); tibble(job = te$job, bytes = te$bytes, k = te$k, err = abs(suppressWarnings(predict(m, te)) / te$us - 1)) })) |>
  select(-g) |> unnest(e)
impar <- function(g) g$indice %% 2 == 1
dob <- d |> distinct(host, job) |> group_by(host) |> mutate(dobra = sample(rep(1:5, length.out = n()))) |> ungroup()
cfg <- cfg |> mutate(g = map(g, ~ left_join(.x, select(dob, job, dobra), by = "job")))
cinco <- function(fo = FO, peso = "var") bind_rows(lapply(1:5, function(f) val(function(g) g$dobra != f, fo, peso)))
e_imp <- ajusta_esc(cm$fin, cm$pares)
dob_cm <- cm$fin_todos |> mutate(job = paste(host, indice)) |> left_join(select(dob, job, dobra), by = "job")
divisoes <- list(`ímpares → pares (a do relatório)` = e_imp, `pares → ímpares` = ajusta_esc(cm$pares, cm$fin),
                 `5 dobras de jobs` = bind_rows(lapply(1:5, function(f) ajusta_esc(filter(dob_cm, dobra != f), filter(dob_cm, dobra == f)))),
                 `5 dobras, v4 (peso 1/variância)` = cinco(), `5 dobras, v4 com peso 1/t²` = cinco(peso = "rel"),
                 `5 dobras, modelo anterior (6 classes, peso 1/t²)` = cinco(us ~ k:cls6 + bytes, peso = "rel"),
                 `5 dobras, c0 próprio em cada uma de 9 classes (sem leitura física)` = cinco(us ~ cls9 + k:cls9 + bytes))
res <- imap_dfr(divisoes, ~ tibble(validacao = .y, linhas = nrow(.x), erro_mediano = median(.x$err), erro_p90 = unname(quantile(.x$err, .9)),
                                    erro_mediano_nvidia = median(.x$err[!.x$host %in% amd]), erro_mediano_amd = median(.x$err[.x$host %in% amd])))

# 2. validação externa na campanha de 28/10
fj <- read_csv(file.path(dant, "verificacao-jobs.csv"), show_col_types = FALSE) |> select(host, indice, reprovado)
fe <- read_csv(file.path(dant, "verificacao-celulas.csv.gz"), show_col_types = FALSE) |>
  transmute(host, indice, memoria, bytes, direcao, k, us = 1000 * media) |>      # verificacao-celulas está em ms
  left_join(fj, by = c("host", "indice")) |> filter(!reprovado) |> prep()
celf <- d |> group_by(host, memoria, direcao, bytes, k) |> summarise(med = mean(us), mdn = median(us), .groups = "drop")
ext <- ajusta_esc(cm$fin_todos, cm$ant) |> left_join(celf, by = c("host", "memoria", "direcao", "bytes", "k")) |>
  transmute(host, memoria, direcao, job, bytes, k, us, prev, err, err_base = abs(med / us - 1), err_base_mediana = abs(mdn / us - 1))
stopifnot(nrow(ext) == nrow(fe))
res <- bind_rows(res, tibble(validacao = "externa: campanha final → campanha de 28/10", linhas = nrow(ext), erro_mediano = median(ext$err),
  erro_p90 = unname(quantile(ext$err, .9)), erro_mediano_nvidia = median(ext$err[!ext$host %in% amd]), erro_mediano_amd = median(ext$err[ext$host %in% amd])),
  tibble(validacao = "baseline externo: média de cada célula da campanha final → 28/10", linhas = nrow(ext), erro_mediano = median(ext$err_base),
  erro_p90 = unname(quantile(ext$err_base, .9)), erro_mediano_nvidia = median(ext$err_base[!ext$host %in% amd]), erro_mediano_amd = median(ext$err_base[ext$host %in% amd])),
  tibble(validacao = "baseline externo: mediana de cada célula da campanha final → 28/10", linhas = nrow(ext), erro_mediano = median(ext$err_base_mediana),
  erro_p90 = unname(quantile(ext$err_base_mediana, .9)), erro_mediano_nvidia = median(ext$err_base_mediana[!ext$host %in% amd]),
  erro_mediano_amd = median(ext$err_base_mediana[ext$host %in% amd])))
write_csv(res, file.path(tab, "modelo-validacao-resumo.csv"))
# Baseline de célula nos jobs pares: média, mediana e média aparada (10% de cada lado) de cada célula nos ímpares
base_teste <- cfg |> mutate(e = map(g, function(g) { tr <- g[impar(g), ]; te <- g[!impar(g), ]
  cm <- tr |> group_by(bytes, k) |> summarise(med = mean(us), mdn = median(us), apa = mean(us, trim = 0.1), .groups = "drop")
  te <- left_join(te, cm, by = c("bytes", "k"))
  tibble(err_media = abs(te$med / te$us - 1), err_mediana = abs(te$mdn / te$us - 1), err_aparada = abs(te$apa / te$us - 1)) })) |>
  select(host, memoria, direcao, e) |> unnest(e)
por_host <- e_imp |> group_by(host) |> summarise(interna = median(err), .groups = "drop") |>
  left_join(base_teste |> group_by(host) |> summarise(base_media_interno = median(err_media), base_mediana_interno = median(err_mediana), .groups = "drop"), by = "host") |>
  left_join(ext |> group_by(host) |> summarise(externa = median(err), base_externo = median(err_base), base_externo_mediana = median(err_base_mediana),
                                               .groups = "drop"), by = "host")
write_csv(por_host, file.path(tab, "modelo-validacao-por-host.csv"))

# 4. cobertura do intervalo de predição de 95% da média de um job novo (mesma fórmula de modelo.R: robusto por job)
#    (calculada em cm$preve: CR1 por job nas colunas que não estão no limite, mais a variância entre jobs da célula)
cob <- e_imp |> group_by(host, memoria, direcao) |> summarise(cobertura = mean(dentro), n = n(), .groups = "drop")

# 5. falta de ajuste por célula, nas duas campanhas (razão medido/previsto da média dos jobs)
dentro_amostra <- ajusta_esc(cm$fin_todos, cm$fin_todos)   # o ajuste com todos os jobs aprovados, previsto sobre eles mesmos
pr <- dentro_amostra |>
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
diag <- read_csv(file.path(tab, "modelo-v5-diagnostico.csv"), show_col_types = FALSE)

# 8. independência entre jobs: resíduo relativo médio de cada job pela ordem de início
ini <- read_csv(file.path(dfin, "verificacao-celulas.csv.gz"), show_col_types = FALSE) |> distinct(host, indice, inicio)
ind <- dentro_amostra |> transmute(host, memoria, direcao, indice, rel = us / prev - 1) |>
  group_by(host, memoria, direcao, indice) |> summarise(r = mean(rel), .groups = "drop") |> left_join(ini, by = c("host", "indice")) |>
  group_by(host, memoria, direcao) |> arrange(inicio, .by_group = TRUE) |>
  summarise(J = n(), sp = cor(r, seq_along(r), method = "spearman"), lag1 = cor(head(r, -1), tail(r, -1)), .groups = "drop") |>
  mutate(tend = abs(sp) > qnorm(.995) / sqrt(J - 1), dep = abs(lag1) > 2.576 / sqrt(J))

# 9. leitura física do v4 (comparação; a do escolhido está em modelo_v5.R, modelo-v5-coeficientes.csv)
fis <- cfg |> mutate(m = map(g, ajusta), b = map(m, coef), c0 = map_dbl(b, ~ .x[["(Intercept)"]]), cp = map_dbl(b, ~ .x[["peq"]]),
                     cg = map_dbl(b, ~ .x[["pg"]]), beta = map_dbl(b, ~ 1e-3 / .x[["bytes"]]), beta2 = map_dbl(b, ~ 1e-3 / (.x[["bytes"]] + .x[["h1"]])),
                     beta3 = map_dbl(b, ~ 1e-3 / (.x[["bytes"]] + .x[["h1"]] + .x[["h2"]])),
                     lat = map_dbl(b, ~ .x[["(Intercept)"]] + .x[["peq"]] + .x[["k:cls71 KiB"]])) |> select(host, memoria, direcao, c0, cp, cg, beta, beta2, beta3, lat) |>
  left_join(select(hw, host, link_reference_GBps), by = "host") |>
  mutate(frac_enlace = beta / link_reference_GBps, frac_enlace_2 = beta2 / link_reference_GBps, frac_enlace_3 = beta3 / link_reference_GBps)
fr <- c(fis$frac_enlace, fis$frac_enlace_2, fis$frac_enlace_3)
# Quanto sobra para o modelo (R-033): razão entre o erro do modelo e o baseline de célula pela mediana (o mais forte
# dos três), por configuração, nos mesmos jobs pares. O baseline tem 1.760 números por campanha; não é um limite.
razao_conf <- e_imp |> group_by(host, memoria, direcao) |> summarise(m = median(err), .groups = "drop") |>
  left_join(base_teste |> group_by(host, memoria, direcao) |> summarise(p = median(err_mediana), pm = median(err_media), .groups = "drop"),
            by = c("host", "memoria", "direcao")) |> mutate(r = m / p)
write_csv(razao_conf |> transmute(host, memoria, direcao, erro_modelo = m, baseline_mediana = p, baseline_media = pm, razao_mediana = r),
          file.path(tab, "modelo-validacao-baseline.csv"))
write_csv(fis, file.path(tab, "modelo-validacao-fisica.csv"))
# alternativa rejeitada por critério físico: um c0 próprio em cada uma de 9 classes (o menor c0 entre classes e configurações)
c0_nove <- cfg |> mutate(v = map_dbl(g, function(g) { b <- coef(ajusta(g, us ~ cls9 + k:cls9 + bytes))
  min(b[["(Intercept)"]] + c(0, b[paste0("cls9", cl9[-1])]), na.rm = TRUE) })) |> pull(v) |> min()

# Figura V1 (material complementar): erro mediano de previsão por host, nos jobs retidos e na campanha de 28/10, com o
# baseline de célula pela mediana (campanha final → 28/10)
vf <- por_host |> pivot_longer(c(interna, externa, base_externo_mediana), names_to = "tipo", values_to = "erro") |>
  mutate(host = factor(nome(host), rev(nome(hw$host))),
         tipo = factor(tipo, c("interna", "externa", "base_externo_mediana"),
                       c("jobs retidos da campanha final", "campanha de 28/10 (externa)", "baseline: mediana de célula → 28/10")))
pv <- ggplot(vf, aes(100 * erro, host, colour = tipo, shape = tipo)) + geom_point(size = 2.2) +
  scale_colour_manual(values = c("#C60000", "#1E1E1E", "grey60"), name = NULL) + scale_shape_manual(values = c(16, 17, 4), name = NULL) +
  scale_x_continuous(limits = c(0, NA), expand = expansion(mult = c(0, .05))) +
  labs(x = "erro relativo mediano de previsão (%)", y = NULL,
       caption = legenda("Modelo escolhido (primeira chamada e chamadas seguintes por classe de pedaço, banda em 5 trechos; com as restrições físicas; peso 1/variância da célula). Hosts na ordem do enlace; Lunaris e Sirius são AMD (HIP).",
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
  "nMVBaseExterno", pct(r[["baseline externo: média de cada célula da campanha final → 28/10"]]$erro_mediano),
  "nMVBaseExternoMediana", pct(r[["baseline externo: mediana de cada célula da campanha final → 28/10"]]$erro_mediano),
  "nMVJobsExternos", as.character(n_distinct(ext$job)),
  "nMVErroPesoRel", pct(r[["5 dobras, v4 com peso 1/t²"]]$erro_mediano), "nMVErroCincoVQuatro", pct(r[["5 dobras, v4 (peso 1/variância)"]]$erro_mediano),
  "nMVErroCincoVQuatroAmd", pct(r[["5 dobras, v4 (peso 1/variância)"]]$erro_mediano_amd),
  "nMVErroNoveCzero", pct(r[["5 dobras, c0 próprio em cada uma de 9 classes (sem leitura física)"]]$erro_mediano),
  "nMVErroNoveCzeroAmd", pct(r[["5 dobras, c0 próprio em cada uma de 9 classes (sem leitura física)"]]$erro_mediano_amd),
  "nMVErroAnterior", pct(r[["5 dobras, modelo anterior (6 classes, peso 1/t²)"]]$erro_mediano),
  "nMVErroAnteriorAmd", pct(r[["5 dobras, modelo anterior (6 classes, peso 1/t²)"]]$erro_mediano_amd),
  "nMVErroCincoAmd", pct(r[["5 dobras de jobs"]]$erro_mediano_amd), "nMVErroCincoNvidia", pct(r[["5 dobras de jobs"]]$erro_mediano_nvidia),
  "nMVBaseLunaris", pct(por_host$base_mediana_interno[por_host$host == "lunaris"]), "nMVErroLunaris", pct(por_host$interna[por_host$host == "lunaris"]),
  "nMVCobertura", pct(sum(cob$cobertura * cob$n) / sum(cob$n)), "nMVCoberturaMin", pct(min(cob$cobertura)), "nMVCoberturaMax", pct(max(cob$cobertura)),
  "nMVCelulasDezPct", as.character(sum(abs(pr$razao - 1) > .1)), "nMVCelulas", formatC(nrow(pr), big.mark = ".", format = "d"),
  "nMVAnomalias", lista_anom, "nMVMudancaCampanhas", mud_txt, "nMVMudancaCelulas", as.character(nrow(mud2)),
  "nMVCvPequenas", pct(cv_peq, 2), "nMVCvGrandes", pct(cv_gr, 2), "nMVEscalaInclinada", as.character(sum(abs(diag$cor_absres_ajustado) > .3)),
  "nMVTendencia", as.character(sum(ind$tend)), "nMVDependencia", as.character(sum(ind$dep, na.rm = TRUE)),
  "nMVBetaEnlaceMin", pct(min(fr), 0), "nMVBetaEnlaceMax", pct(max(fr), 0), "nMVBetaAcimaEnlace", as.character(sum(fr > 1)),
  "nMVGrandePageMin", virg(min((fis$c0 + fis$cg)[fis$memoria == "pageable"])), "nMVGrandePageMax", virg(max((fis$c0 + fis$cg)[fis$memoria == "pageable"])),
  "nMVGrandePageNeg", as.character(sum((fis$c0 + fis$cg)[fis$memoria == "pageable"] < 0)), "nMVConfPage", as.character(sum(fis$memoria == "pageable")),
  "nMVGrandePinMin", virg(min((fis$c0 + fis$cg)[fis$memoria == "pinned"])), "nMVGrandePinMax", virg(max((fis$c0 + fis$cg)[fis$memoria == "pinned"])),
  "nMVBaseMedia", pct(median(base_teste$err_media), 2), "nMVBaseMediana", pct(median(base_teste$err_mediana), 2),
  "nMVBaseAparada", pct(median(base_teste$err_aparada), 2),
  "nMVBaseMedianaNvidia", pct(median(base_teste$err_mediana[!base_teste$host %in% amd]), 2),
  "nMVBaseMedianaAmd", pct(median(base_teste$err_mediana[base_teste$host %in% amd]), 2),
  "nMVRazaoConfMediana", virg(median(razao_conf$r)), "nMVRazaoConfMax", virg(max(razao_conf$r)),
  "nMVRazaoConfPior", { w <- razao_conf |> slice_max(r, n = 1); paste(nome(w$host), w$memoria, seta[w$direcao]) },
  "nMVErroTeste", pct(median(e_imp$err), 2),
  # custo fixo de uma cópia em pedaços pequenos, c0 + c_p (separados, c0 e c_p se compensam)
  "nMVFixoAmdMin", virg(min((fis$c0 + fis$cp)[fis$host %in% amd])), "nMVFixoAmdMax", virg(max((fis$c0 + fis$cp)[fis$host %in% amd])),
  "nMVFixoNvidiaMin", virg(min((fis$c0 + fis$cp)[!fis$host %in% amd])), "nMVFixoNvidiaMax", virg(max((fis$c0 + fis$cp)[!fis$host %in% amd])),
  "nMVNoveCzeroMin", virg(c0_nove, 0), "nMVRazaoBaseMin", virg(min(por_host$interna / por_host$base_mediana_interno)),
  "nMVRazaoBaseMax", virg(max(por_host$interna / por_host$base_mediana_interno)),
  "nMVRazaoBaseLunaris", virg(por_host$interna[por_host$host == "lunaris"] / por_host$base_mediana_interno[por_host$host == "lunaris"]),
  "nMVCzeroNeg", as.character(sum(fis$c0 < 0)), "nMVCzeroMin", virg(min(fis$c0)),
  "nMVLunarisPequenaMin", virg(min(lu$t[lu$bytes <= 16384])), "nMVLunarisPequenaMax", virg(max(lu$t[lu$bytes <= 16384])), "nMVLunarisSessenta", virg(lu$t[lu$bytes == 65536]), "nMVLatMin", virg(min(fis$lat)), "nMVLatMax", virg(max(fis$lat)))
write_csv(v |> mutate(origem = "modelo-validacao-*.csv (entrega-e3/R/validacao_modelo.R)"), file.path(tab, "modelo-validacao-valores.csv"))
print(res, width = 200); print(por_host); print(anom); print(mud2); print(v, n = 40, width = 200)
cat("VALIDACAO_MODELO_OK\n")
