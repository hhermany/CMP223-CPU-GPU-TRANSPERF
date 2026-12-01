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
# Heterocedasticidade (slide 22): nos modelos físicos, mínimos quadrados ponderados com peso 1/t² (erro relativo
# constante), que mantém α e β em µs e GB/s; no estatístico, o log. Validação: ajuste nos jobs de índice ímpar, erro
# relativo de previsão nos de índice par. Um modelo por configuração com purrr::map (anotação da aula de 30/11).
# A "tabela completa" (uma média por célula, 1.760 parâmetros) entra só como referência: não é um modelo, é a lista das
# médias. LOESS não é usado (slide 28: explora a forma, não conclui).
# Uso: Rscript entrega-e3/R/modelo_final.R <tabelas> <hardware-ordem.csv> <figuras>
invisible(Sys.setlocale("LC_CTYPE", "C.UTF-8"))
suppressMessages({library(readr); library(dplyr); library(tidyr); library(purrr); library(ggplot2)})
source(file.path(dirname(sub("--file=", "", grep("--file=", commandArgs(FALSE), value = TRUE))), "tema.R"))
a <- commandArgs(trailingOnly = TRUE); tab <- a[1]; ordem <- read_csv(a[2], show_col_types = FALSE)$host; fig <- a[3]
virg <- function(x, d = 1) formatC(x, format = "f", digits = d, decimal.mark = ",", big.mark = ".")
fmtn <- function(x) formatC(x, format = "d", big.mark = ".", decimal.mark = ",")
estrelas <- function(p) ifelse(p < .001, "***", ifelse(p < .01, "**", ifelse(p < .05, "*", ifelse(p < .1, ".", ""))))
tamanhos <- c("1 KiB", "4 KiB", "16 KiB", "64 KiB", "256 KiB", "1 MiB", "4 MiB", "16 MiB", "64 MiB", "256 MiB")
classes6 <- c("1 KiB", "4 KiB", "16 KiB", "64 KiB", "256 KiB", "1 MiB ou mais")

d <- read_csv(file.path(tab, "medias-por-job.csv"), show_col_types = FALSE) |> filter(!reprovado) |>
  transmute(host, indice, memoria, direcao, bytes, k, us = media_job, ajuste = indice %% 2 == 1,
            Bf = factor(bytes), Kf = factor(k), ped = bytes / k,
            cls6 = factor(classes6[pmin(pmax(round(log(ped / 1024, 4)), 0), 5) + 1], classes6),
            cls3 = cut(ped, c(0, 16384, 262144, Inf), labels = c("até 16 KiB", "64 a 256 KiB", "1 MiB ou mais")),
            cls2 = factor(ifelse(ped >= 65536, "64 KiB ou mais", "até 16 KiB"), c("até 16 KiB", "64 KiB ou mais")),
            grande = bytes >= 64 * 2^20)
tr <- filter(d, ajuste); te <- filter(d, !ajuste)
erro <- function(prev, obs) abs(prev - obs) / obs

# 1. Modelo estatístico: tabela de alocação de variação (ANOVA) com todos os jobs aprovados
anv <- anova(lm(log(us) ~ host * memoria * direcao * Bf * Kf, data = d))
tabela_anova <- tibble(termo = trimws(rownames(anv)), gl = anv$Df, soma_quad = anv$`Sum Sq`, F = anv$`F value`, p = anv$`Pr(>F)`) |>
  mutate(frac = soma_quad / sum(soma_quad), signif = ifelse(is.na(p), "", estrelas(p))) |> arrange(desc(frac))
write_csv(tabela_anova, file.path(tab, "modelo-final-anova.csv"))

# Poda pela fração da variação, mantendo a hierarquia (todo termo de ordem menor contido num termo mantido)
fr_tr <- { a1 <- anova(lm(log(us) ~ host * memoria * direcao * Bf * Kf, data = tr)); setNames(a1$`Sum Sq` / sum(a1$`Sum Sq`), trimws(rownames(a1))) }
ordena <- function(t) paste(sort(strsplit(t, ":")[[1]]), collapse = ":")
podado <- function(lim) {
  manter <- setdiff(names(fr_tr)[fr_tr >= lim], "Residuals")
  contidos <- unique(unlist(lapply(manter, function(t) { f <- strsplit(t, ":")[[1]]
    unlist(lapply(seq_along(f), function(m) combn(f, m, function(z) paste(sort(z), collapse = ":"), simplify = FALSE))) })))
  names(fr_tr)[sapply(names(fr_tr), ordena) %in% contidos]
}
modelos_est <- list(`ANOVA podada em 1%` = podado(.01), `ANOVA podada em 0,1%` = podado(.001))
comp_est <- imap_dfr(modelos_est, function(termos, nm) {
  m <- lm(as.formula(paste("log(us) ~", paste(termos, collapse = " + "))), data = tr)
  e <- erro(exp(predict(m, te)), te$us)
  tibble(modelo = nm, familia = "estatístico (log t)", parametros = length(coef(m)), termos = paste(termos, collapse = " + "),
         erro_mediano = median(e), erro_p90 = quantile(e, .9), r2_aj = summary(m)$adj.r.squared)
})
celula <- tr |> group_by(host, memoria, direcao, bytes, k) |> summarise(prev = mean(us), .groups = "drop")
e_cel <- te |> inner_join(celula, by = c("host", "memoria", "direcao", "bytes", "k")) |> with(erro(prev, us))
comp_est <- bind_rows(comp_est, tibble(modelo = "tabela completa (média por célula)", familia = "referência, não é modelo",
  parametros = nrow(celula), termos = "uma média por host × condição", erro_mediano = median(e_cel), erro_p90 = quantile(e_cel, .9), r2_aj = NA))

# 2 e 3. Modelos físicos, um por host × memória × direção (purrr::map), ajuste nos ímpares, erro nos pares
formulas <- list(`físico, 3 parâmetros (Hockney)` = us ~ k + bytes, `físico, pedaço em 2 classes` = us ~ k:cls2 + bytes,
                 `físico, pedaço em 3 classes` = us ~ k:cls3 + bytes, `físico, pedaço em 6 classes` = us ~ k:cls6 + bytes,
                 `físico, pedaço em 6 classes e 2 regimes de banda` = us ~ k:cls6 + bytes * grande)
por_conf <- d |> nest(g = -c(host, memoria, direcao)) |>
  mutate(aj = map(g, function(g) map(formulas, function(fo) lm(fo, data = filter(g, ajuste), weights = 1 / us^2))),
         av = map2(g, aj, function(g, ms) { te <- filter(g, !ajuste)
           imap_dfr(ms, function(m, nm) { e <- erro(predict(m, te), te$us)
             tibble(modelo = nm, parametros = length(coef(m)), AIC = AIC(m), erro_mediano = median(e), erro_p90 = quantile(e, .9)) }) }),
         F_6_vs_3par = map_dbl(aj, function(ms) anova(ms[[1]], ms[[4]])$`Pr(>F)`[2]),
         F_6_vs_3cl = map_dbl(aj, function(ms) anova(ms[[3]], ms[[4]])$`Pr(>F)`[2]))
fis_conf <- por_conf |> select(host, memoria, direcao, av) |> unnest(av)
write_csv(fis_conf, file.path(tab, "modelo-final-por-configuracao.csv"))
comp_fis <- fis_conf |> group_by(modelo) |>
  summarise(familia = "físico (WLS, peso 1/t²)", parametros = sum(parametros), erro_p90 = median(erro_p90),
            vence_aic = NA_integer_, erro_mediano = median(erro_mediano), .groups = "drop")
# Menor AIC entre os modelos sem o segundo regime de banda; o regime de banda é julgado à parte (parcimônia pelo erro de previsão)
melhor_aic <- fis_conf |> filter(!grepl("regimes de banda", modelo)) |> group_by(host, memoria, direcao) |> slice_min(AIC, n = 1) |> ungroup() |> count(modelo, name = "vence_aic")
banda_aic <- fis_conf |> filter(grepl("6 classes", modelo)) |> select(host, memoria, direcao, modelo, AIC) |>
  pivot_wider(names_from = modelo, values_from = AIC)
banda_aic <- sum(banda_aic[["físico, pedaço em 6 classes e 2 regimes de banda"]] < banda_aic[["físico, pedaço em 6 classes"]])
comp_fis <- comp_fis |> select(-vence_aic) |> left_join(melhor_aic, by = "modelo") |> mutate(vence_aic = coalesce(vence_aic, 0L))
comparacao <- bind_rows(comp_fis, comp_est) |> arrange(parametros)
write_csv(comparacao, file.path(tab, "modelo-final-comparacao.csv"))

# Coeficientes do modelo escolhido (pedaço em 6 classes), ajustado em todos os jobs aprovados, com IC95%
coefs <- d |> nest(g = -c(host, memoria, direcao)) |> mutate(cf = map(g, function(g) {
  m <- lm(us ~ k:cls6 + bytes, data = g, weights = 1 / us^2); ci <- suppressMessages(confint(m)); cf <- coef(m)
  al <- grep("^k:cls6", names(cf), value = TRUE)
  bind_rows(tibble(termo = "c0 (µs)", classe = NA, est = cf[["(Intercept)"]], inf = ci["(Intercept)", 1], sup = ci["(Intercept)", 2]),
            tibble(termo = "alfa (µs por chamada)", classe = sub("^k:cls6", "", al), est = cf[al], inf = ci[al, 1], sup = ci[al, 2]),
            tibble(termo = "beta (GB/s)", classe = NA, est = 1e-3 / cf[["bytes"]], inf = 1e-3 / ci["bytes", 2], sup = 1e-3 / ci["bytes", 1]))
})) |> select(-g) |> unnest(cf)
write_csv(coefs, file.path(tab, "modelo-final-coeficientes.csv"))

# Diagnóstico do modelo escolhido (Aula 24): resíduo padronizado × valor ajustado, por host (pinned, CPU→GPU)
diag <- d |> filter(memoria == "pinned", direcao == "H2D") |> nest(g = -host) |> mutate(r = map(g, function(g) {
  m <- lm(us ~ k:cls6 + bytes, data = g, weights = 1 / us^2); tibble(bytes = g$bytes, res = rstandard(m)) })) |>
  select(host, r) |> unnest(r) |> mutate(host = factor(host, ordem), tam = factor(tamanhos[log(bytes / 1024, 4) + 1], tamanhos))
pd <- ggplot(diag, aes(tam, res)) + geom_hline(yintercept = 0, colour = "#C60000") + geom_jitter(width = .2, height = 0, size = .4, alpha = .3) +
  facet_wrap(~host, ncol = 4) +
  labs(x = "tamanho da cópia B (categoria)", y = "resíduo padronizado",
       caption = legenda("Modelo escolhido (custo por chamada em 6 classes de pedaço), pinned, da CPU para a GPU, jobs aprovados; os 4 valores de K juntos. Resíduos em torno da linha do zero, sem tendência com o tamanho, indicam que o modelo captou a forma; o que sobra está discutido no texto.")) +
  tema_cmp223() + theme(axis.text.x = element_text(angle = 90, vjust = .5, hjust = 1))
ggsave(file.path(fig, "M8-modelo-final-residuos.pdf"), pd, width = 10, height = 6.5)
ggsave(file.path(fig, "M8-modelo-final-residuos.png"), pd, width = 10, height = 6.5, dpi = 150)

# Figura da escolha: erro de previsão nos jobs retidos por modelo, cada configuração como ponto
ord_m <- comparacao$modelo
pts <- bind_rows(fis_conf |> select(modelo, erro_mediano), comp_est |> select(modelo, erro_mediano)) |> mutate(modelo = factor(modelo, rev(ord_m)))
pe <- ggplot(pts, aes(100 * erro_mediano, modelo)) + geom_jitter(height = .15, width = 0, size = 1, alpha = .5, colour = "grey40") +
  geom_point(data = comparacao |> mutate(modelo = factor(modelo, rev(ord_m))), size = 3, colour = "#C60000") +
  geom_text(data = comparacao |> mutate(modelo = factor(modelo, rev(ord_m))),
            aes(label = paste0(virg(100 * erro_mediano), "% · ", fmtn(parametros), " parâmetros")), hjust = -0.15, vjust = -0.6, size = 3.2) +
  scale_x_continuous(limits = c(0, NA), expand = expansion(mult = c(0, .12))) +
  labs(x = "erro relativo mediano de previsão nos jobs que não entraram no ajuste (%)", y = NULL,
       caption = legenda("Ponto cinza = uma configuração host × memória × direção (modelos físicos); vermelho = mediana e total de parâmetros. Ajuste nos jobs ímpares, erro nos pares. A tabela completa é só a lista das médias (não é modelo). Eixo desde zero.")) +
  tema_cmp223()
ggsave(file.path(fig, "M9-escolha-do-modelo.pdf"), pe, width = 10, height = 5)
ggsave(file.path(fig, "M9-escolha-do-modelo.png"), pe, width = 10, height = 5, dpi = 150)

# Valores citados no texto (lidos por numeros.R)
fr <- setNames(tabela_anova$frac, tabela_anova$termo)
cm <- split(comparacao, comparacao$modelo)   # nomeado pelo próprio modelo
v <- tribble(~macro, ~valor,
  "nMFVarB", virg(100 * fr[["Bf"]]), "nMFVarK", virg(100 * fr[["Kf"]]), "nMFVarBK", virg(100 * fr[["Bf:Kf"]]),
  "nMFVarHost", virg(100 * fr[["host"]]), "nMFVarHostB", virg(100 * fr[["host:Bf"]]), "nMFVarMem", virg(100 * fr[["memoria"]]),
  "nMFVarDir", virg(100 * fr[["direcao"]], 3), "nMFVarRes", virg(100 * fr[["Residuals"]], 3),
  "nMFVarTres", virg(100 * (fr[["Bf"]] + fr[["Kf"]] + fr[["Bf:Kf"]])),
  "nMFTermosSig", as.character(sum(tabela_anova$p < .001, na.rm = TRUE)), "nMFTermos", as.character(sum(!is.na(tabela_anova$p))),
  "nMFErroHockney", virg(100 * cm[["físico, 3 parâmetros (Hockney)"]]$erro_mediano),
  "nMFErroDuas", virg(100 * cm[["físico, pedaço em 2 classes"]]$erro_mediano),
  "nMFErroTres", virg(100 * cm[["físico, pedaço em 3 classes"]]$erro_mediano),
  "nMFErroSeis", virg(100 * cm[["físico, pedaço em 6 classes"]]$erro_mediano),
  "nMFErroSeisBanda", virg(100 * cm[["físico, pedaço em 6 classes e 2 regimes de banda"]]$erro_mediano),
  "nMFErroSeisPnoventa", virg(100 * cm[["físico, pedaço em 6 classes"]]$erro_p90),
  "nMFErroAnovaUm", virg(100 * cm[["ANOVA podada em 1%"]]$erro_mediano),
  "nMFErroAnovaMil", virg(100 * cm[["ANOVA podada em 0,1%"]]$erro_mediano),
  "nMFErroTabela", virg(100 * cm[["tabela completa (média por célula)"]]$erro_mediano, 2),
  "nMFParHockney", fmtn(cm[["físico, 3 parâmetros (Hockney)"]]$parametros),
  "nMFParSeis", fmtn(cm[["físico, pedaço em 6 classes"]]$parametros),
  "nMFParAnovaUm", fmtn(cm[["ANOVA podada em 1%"]]$parametros),
  "nMFParAnovaMil", fmtn(cm[["ANOVA podada em 0,1%"]]$parametros),
  "nMFParTabela", fmtn(cm[["tabela completa (média por célula)"]]$parametros),
  "nMFVenceAIC", as.character(cm[["físico, pedaço em 6 classes"]]$vence_aic),
  "nMFConf", as.character(nrow(por_conf)),
  "nMFBandaAIC", as.character(banda_aic),
  "nMFFseis", as.character(sum(por_conf$F_6_vs_3cl < .001)),
  "nMFPiorConf", { w <- fis_conf |> filter(modelo == "físico, pedaço em 6 classes") |> slice_max(erro_mediano, n = 1)
                   paste0(tools::toTitleCase(w$host), " ", w$memoria, " ", ifelse(w$direcao == "H2D", "CPU$\\rightarrow$GPU", "GPU$\\rightarrow$CPU")) },
  "nMFPiorErro", virg(100 * max(fis_conf$erro_mediano[fis_conf$modelo == "físico, pedaço em 6 classes"])))
ex <- coefs |> filter(host == "poti2", memoria == "pinned", direcao == "H2D")
al <- ex |> filter(termo == "alfa (µs por chamada)")
v <- bind_rows(v, tribble(~macro, ~valor,
  "nMFExCzero", virg(ex$est[ex$termo == "c0 (µs)"], 2), "nMFExCzeroInf", virg(ex$inf[ex$termo == "c0 (µs)"], 2), "nMFExCzeroSup", virg(ex$sup[ex$termo == "c0 (µs)"], 2),
  "nMFExAlfaPeq", virg(al$est[al$classe == "1 KiB"], 2), "nMFExAlfaPeqInf", virg(al$inf[al$classe == "1 KiB"], 2), "nMFExAlfaPeqSup", virg(al$sup[al$classe == "1 KiB"], 2),
  "nMFExAlfaGr", virg(al$est[al$classe == "1 MiB ou mais"], 1), "nMFExAlfaGrInf", virg(al$inf[al$classe == "1 MiB ou mais"], 1), "nMFExAlfaGrSup", virg(al$sup[al$classe == "1 MiB ou mais"], 1),
  "nMFExBeta", virg(ex$est[ex$termo == "beta (GB/s)"], 1), "nMFExBetaInf", virg(ex$inf[ex$termo == "beta (GB/s)"], 1), "nMFExBetaSup", virg(ex$sup[ex$termo == "beta (GB/s)"], 1)))
write_csv(v |> mutate(origem = "modelo-final-*.csv (entrega-e3/R/modelo_final.R)"), file.path(tab, "modelo-final-valores.csv"))
print(comparacao |> select(modelo, parametros, erro_mediano, erro_p90, vence_aic))
cat("MODELO_FINAL_OK\n")
