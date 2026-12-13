# Modelo linear de custo t = c0 + α·K + B/β, revisto com as Aulas 23, 24 e 25 (Jain, caps. 14 e 15).
# Regras em docs/regras/graficos-e-estatistica.md, seção "Regressão e modelo linear".
#  - unidade: média de cada job aprovado em cada condição (B, K), por host × memória × direção;
#  - ajuste por mínimos quadrados ponderados, peso 1/t² (erro relativo constante; remédio da heterocedasticidade);
#  - ajuste nos jobs de índice ímpar, erro de previsão nos de índice par (validação fora do ajuste);
#  - IC95% dos coeficientes com erro-padrão robusto agrupado por job (as condições de um job são dependentes; R-022),
#    R² e R² ajustado (só como descrição: R² não valida o modelo);
#  - diagnóstico dos resíduos padronizados: × tamanho (linearidade), Q-Q (normalidade), escala-locação (variância),
#    × ordem de execução do job (independência);
#  - host como fator categórico: interação (k + bytes) × host contra o aditivo, teste de Wald robusto por job e AIC;
#  - memória pageable: um regime contra dois regimes de tamanho (corte escolhido por AIC nos jobs de ajuste), Wald robusto;
#  - exemplo de uso: IC da média (robusto por job) contra intervalo de predição da média de um novo job (R-025: as
#    linhas são médias de job, então o intervalo prevê a média de 30 cópias de um job novo, não uma cópia isolada).
# Uso: Rscript entrega-e3/R/modelo.R <dir-verificacao> <hardware.csv> <tabelas> <figuras>
invisible(Sys.setlocale("LC_CTYPE", "C.UTF-8"))
suppressMessages({library(readr); library(dplyr); library(tidyr); library(ggplot2)})
aqui <- dirname(sub("--file=", "", grep("--file=", commandArgs(FALSE), value = TRUE)))
source(file.path(aqui, "tema.R")); source(file.path(aqui, "inferencia_job.R"))   # IC e testes robustos por job (R-022)
a <- commandArgs(trailingOnly = TRUE); ver <- a[1]; ordem <- read_csv(a[2], show_col_types = FALSE)$host; tab <- a[3]; fig <- a[4]
ok <- read_csv(file.path(ver, "verificacao-jobs.csv"), show_col_types = FALSE) |> filter(!reprovado) |> select(host, indice)
mj <- read_csv(file.path(ver, "verificacao-amostras.csv.gz"), show_col_types = FALSE) |>
  semi_join(ok, by = c("host", "indice")) |>
  group_by(host, indice, memoria, direcao, bytes, k) |> summarise(us = mean(ms) * 1000, .groups = "drop") |>
  mutate(ajuste = indice %% 2 == 1)
ajusta <- function(d) lm(us ~ k + bytes, data = d, weights = 1 / us^2)
# IC da média com erro-padrão robusto por job; intervalo de predição da MÉDIA DE UM JOB NOVO (R-025): variância do
# ajuste + variância residual das médias de job com o peso do ponto (1/t²), t de G − 1 graus de liberdade.
faixas_job <- function(f, job, nd) {
  X <- model.matrix(delete.response(terms(f)), nd)[, !is.na(coef(f)), drop = FALSE]; b <- coef(f)[!is.na(coef(f))]
  V <- vcov_job(f, job); fit <- drop(X %*% b); se <- sqrt(rowSums((X %*% V) * X)); G <- length(unique(job)); q <- qt(.975, G - 1)
  s2 <- sum(weights(f) * residuals(f)^2) / f$df.residual; sp <- sqrt(se^2 + s2 * fit^2)
  data.frame(fit = fit, ic_inf = fit - q * se, ic_sup = fit + q * se, ip_inf = fit - q * sp, ip_sup = fit + q * sp)
}

# 1. Coeficientes, IC, R² e erro de previsão nos jobs retidos
coefs <- mj |> group_by(host, memoria, direcao) |> group_modify(function(g, key) {
  tr <- g |> filter(ajuste); f <- ajusta(tr); s <- summary(f)
  ci <- ic_job(f, tr$indice); ci <- as.matrix(ci[, c("inf", "sup")]) |> `rownames<-`(ci$termo)
  te <- g |> filter(!ajuste); er <- abs(predict(f, te) - te$us) / te$us
  tibble(n_ajuste = sum(g$ajuste), n_retidos = nrow(te),
         c0_us = coef(f)[["(Intercept)"]], c0_inf = ci["(Intercept)", 1], c0_sup = ci["(Intercept)", 2],
         alfa_us = coef(f)[["k"]], alfa_inf = ci["k", 1], alfa_sup = ci["k", 2],
         beta_GBs = 1e-3 / coef(f)[["bytes"]], beta_inf = 1e-3 / ci["bytes", 2], beta_sup = 1e-3 / ci["bytes", 1],
         r2 = s$r.squared, r2_aj = s$adj.r.squared,
         erro_rel_mediano_retidos = median(er), erro_rel_p90_retidos = quantile(er, .9))
}) |> ungroup()
write_csv(coefs, file.path(tab, "modelo-coeficientes.csv"))
virg <- function(x, d = 1) formatC(x, format = "f", digits = d, decimal.mark = ",")
tb <- coefs |> filter(memoria == "pinned") |> select(host, direcao, alfa_us, alfa_inf, alfa_sup, beta_GBs, erro_rel_mediano_retidos) |>
  pivot_wider(names_from = direcao, values_from = c(alfa_us, alfa_inf, alfa_sup, beta_GBs, erro_rel_mediano_retidos)) |>
  mutate(host = factor(host, ordem)) |> arrange(host)
linhas <- with(tb, sprintf("%s & %s [%s; %s] & %s & %s\\%% & %s [%s; %s] & %s & %s\\%% \\\\", host,
  virg(alfa_us_H2D), virg(alfa_inf_H2D), virg(alfa_sup_H2D), virg(beta_GBs_H2D), virg(100 * erro_rel_mediano_retidos_H2D),
  virg(alfa_us_D2H), virg(alfa_inf_D2H), virg(alfa_sup_D2H), virg(beta_GBs_D2H), virg(100 * erro_rel_mediano_retidos_D2H)))
writeLines(c("% Gerado por entrega-e3/R/modelo.R (memória pinned; ajuste nos jobs ímpares, erro nos pares; jobs aprovados).",
  "\\begin{tabular}{lrrrrrr}", "\\toprule",
  " & \\multicolumn{3}{c}{CPU$\\rightarrow$GPU (H2D)} & \\multicolumn{3}{c}{GPU$\\rightarrow$CPU (D2H)} \\\\",
  "Host & $\\alpha$ ($\\mu$s, IC95\\%) & $\\beta$ (GB/s) & Erro & $\\alpha$ ($\\mu$s, IC95\\%) & $\\beta$ (GB/s) & Erro \\\\ \\midrule",
  linhas, "\\bottomrule", "\\end{tabular}"), file.path(tab, "modelo.tex"))

# 2. Diagnóstico dos resíduos padronizados (pinned, H2D; os demais casos ficam na tabela de resumo)
dg <- mj |> filter(ajuste) |> group_by(host, memoria, direcao) |> group_modify(function(g, key) {
  f <- ajusta(g); tibble(g, ajustado = fitted(f), res = rstandard(f), cook = cooks.distance(f), n_aj = nrow(g))
}) |> ungroup()
resd <- dg |> group_by(host, memoria, direcao) |>
  summarise(frac_res_acima_2 = mean(abs(res) > 2), frac_res_acima_3 = mean(abs(res) > 3),
            cor_res_ordem = cor(res, indice, method = "spearman"),
            cor_absres_ajustado = cor(abs(res), ajustado, method = "spearman"),
            cook_max = max(cook), frac_cook_acima_4n = mean(cook > 4 / n_aj), .groups = "drop")   # pontos influentes (Aula 24)
write_csv(resd, file.path(tab, "modelo-diagnostico.csv"))
# Teste 3 da investigação dos resíduos (26/11): numa mesma condição, os resíduos dos jobs têm o mesmo sinal?
# Erro de medida espalharia os sinais; um comportamento do sistema que o modelo não descreve dá o mesmo sinal a todos.
sinal <- dg |> group_by(host, memoria, direcao, bytes, k) |>
  summarise(n = n(), media = mean(res), conc = mean(sign(res) == sign(mean(res))), .groups = "drop")
write_csv(sinal, file.path(tab, "modelo-residuo-sinal-por-condicao.csv"))
tamanhos <- c("1 KiB", "4 KiB", "16 KiB", "64 KiB", "256 KiB", "1 MiB", "4 MiB", "16 MiB", "64 MiB", "256 MiB")
pd <- dg |> filter(memoria == "pinned", direcao == "H2D") |>
  mutate(host = factor(host, ordem), tam = factor(tamanhos[log(bytes / 1024, 4) + 1], tamanhos), K = factor(k))
leg <- function(...) legenda(..., "Resíduo padronizado do ajuste ponderado (peso 1/t²) nos jobs de índice ímpar; pinned, CPU→GPU; jobs aprovados.", largura = 120)
p1 <- ggplot(pd, aes(tam, res, colour = K)) + geom_hline(yintercept = c(-2, 2), colour = "grey60", linetype = 2) + geom_hline(yintercept = 0, colour = "grey30") +
  geom_jitter(width = .15, height = 0, size = .5, alpha = .5) + facet_todos_x(~host, ncol = 4, labeller = ROTULO_HOST) +
  scale_colour_manual(values = c("1" = "grey60", COR_K)) + guides(colour = guide_legend(override.aes = list(size = 2, alpha = 1))) +
  labs(x = "tamanho do buffer (categoria)", y = "resíduo padronizado", colour = "K",
       caption = leg("Linearidade: sem padrão em U ao longo do tamanho; a linha tracejada marca ±2.")) + tema_cmp223(9) +
  theme(axis.text.x = element_text(angle = 90, vjust = .5, hjust = 1))
p2 <- ggplot(pd, aes(sample = res)) + stat_qq(size = .5, alpha = .5) + stat_qq_line(colour = "#C60000") + facet_wrap(~host, ncol = 4) +
  labs(x = "quantil teórico da normal", y = "quantil do resíduo padronizado",
       caption = leg("Normalidade: pontos sobre a reta; curva nas pontas = caudas pesadas.")) + tema_cmp223(9)
p3 <- ggplot(pd, aes(indice, res)) + geom_hline(yintercept = 0, colour = "grey30") + geom_point(size = .5, alpha = .4) +
  facet_wrap(~host, ncol = 4, scales = "free_x") + scale_x_continuous(limits = c(0, NA)) +
  labs(x = "ordem de execução (índice do job)", y = "resíduo padronizado",
       caption = leg("Independência: sem ondas nem tendência ao longo da campanha.")) + tema_cmp223(9)
p4 <- ggplot(pd, aes(ajustado / 1000, sqrt(abs(res)))) + geom_point(size = .5, alpha = .4) + facet_wrap(~host, ncol = 4, scales = "free_x") +
  scale_x_continuous(limits = c(0, NA)) + scale_y_continuous(limits = c(0, NA)) +
  labs(x = "tempo ajustado (ms)", y = "√|resíduo padronizado|",
       caption = leg("Escala-locação: faixa de altura constante = variância relativa constante, o que o peso 1/t² pretende.")) + tema_cmp223(9)
for (x in list(list(p1, "M1-residuo-por-tamanho"), list(p2, "M2-residuo-qq"), list(p3, "M3-residuo-por-ordem"), list(p4, "M4-escala-locacao"))) {
  ggsave(file.path(fig, paste0(x[[2]], ".pdf")), x[[1]], width = 10, height = 7, device = cairo_pdf)
  ggsave(file.path(fig, paste0(x[[2]], ".png")), x[[1]], width = 10, height = 7, dpi = 150)
}

# 3. Host como fator: interação (k + bytes) × host contra o modelo aditivo (Aula 25)
inter <- mj |> filter(ajuste) |> mutate(host = factor(host)) |> group_by(memoria, direcao) |> group_modify(function(g, key) {
  m_ad <- lm(us ~ k + bytes + host, data = g, weights = 1 / us^2)
  m_in <- lm(us ~ (k + bytes) * host, data = g, weights = 1 / us^2)
  extra <- setdiff(names(coef(m_in))[!is.na(coef(m_in))], names(coef(m_ad)))
  w <- wald_job(m_in, paste(g$host, g$indice), restricao_zero(m_in, extra))   # cluster = job (host + índice)
  tibble(F = w[["F"]], gl_num = w[["gl_num"]], gl_den = w[["gl_den"]], p = w[["p"]],
         AIC_aditivo = AIC(m_ad), AIC_interacao = AIC(m_in), r2aj_aditivo = summary(m_ad)$adj.r.squared, r2aj_interacao = summary(m_in)$adj.r.squared)
}) |> ungroup()
write_csv(inter, file.path(tab, "modelo-interacao-host.csv"))

# 4. Pageable: um regime contra dois (corte em B escolhido por AIC nos jobs de ajuste), teste F entre aninhados
cortes <- 4^(1:8) * 1024
reg <- mj |> filter(ajuste, memoria == "pageable") |> group_by(host, direcao) |> group_modify(function(g, key) {
  m1 <- ajusta(g)
  cand <- lapply(cortes, function(cc) { g$grande <- g$bytes >= cc; list(cc = cc, m = lm(us ~ (k + bytes) * grande, data = g, weights = 1 / us^2)) })
  best <- cand[[which.min(sapply(cand, function(x) AIC(x$m)))]]
  extra <- setdiff(names(coef(best$m))[!is.na(coef(best$m))], names(coef(m1)))
  w <- wald_job(best$m, g$indice, restricao_zero(best$m, extra))
  tibble(corte_bytes = best$cc, AIC_um = AIC(m1), AIC_dois = AIC(best$m), F = w[["F"]], p = w[["p"]])
}) |> ungroup()
write_csv(reg, file.path(tab, "modelo-regimes-pageable.csv"))

# 5. Uso: IC da média contra intervalo de predição (Aula 24), pinned H2D K = 1, num tamanho dentro da faixa (64 KiB)
uso <- mj |> filter(memoria == "pinned", direcao == "H2D") |> group_by(host) |> group_modify(function(g, key) {
  f <- ajusta(g); nd <- data.frame(k = 1, bytes = 65536); b <- faixas_job(f, g$indice, nd)
  med <- mean(g$us[g$bytes == 65536 & g$k == 1])
  tibble(previsto_us = b$fit, ic_inf = b$ic_inf, ic_sup = b$ic_sup, ip_inf = b$ip_inf, ip_sup = b$ip_sup, medido_media_us = med)
}) |> ungroup()
write_csv(uso, file.path(tab, "modelo-predicao-64KiB.csv"))
# 5b. Figura do modelo em uso (Aula 24, slide 20; anotação de 25/11: "bom modelo para as medições dos 11 hosts"):
#     pontos = média de cada job aprovado; linha = modelo ajustado; faixa escura = IC95% da média (robusto por job);
#     faixa clara = intervalo de predição de 95% da média de um job novo (30 cópias), não de uma cópia isolada (R-025). Só dentro da faixa medida. Pinned, CPU→GPU, um painel por host.
#     M5: tempo × B com K = 1, de 1 MiB a 256 MiB (regime do enlace: inclinação = 1/β), eixos a partir de zero.
#     M6: tempo × K com B = 1 KiB (regime das chamadas: inclinação = α), eixos a partir de zero.
banda <- function(dados, grade, xvar, escala) {
  dados |> group_by(host) |> group_modify(function(g, key) {
    # modelo corrigido (seção 7): custo por chamada por classe de tamanho do pedaço
    g <- g |> mutate(cls = factor(pmin(pmax(round(log(bytes / k / 1024, 4)), 0), 5), levels = 0:5))
    f <- lm(us ~ k:cls + bytes, data = g, weights = 1 / us^2)
    nd <- grade |> mutate(cls = factor(pmin(pmax(round(log(bytes / k / 1024, 4)), 0), 5), levels = 0:5))
    b <- faixas_job(f, g$indice, nd)
    tibble(nd, fit = b$fit, ic_inf = b$ic_inf, ic_sup = b$ic_sup, ip_inf = b$ip_inf, ip_sup = b$ip_sup)
  }) |> ungroup() |> mutate(across(c(fit, ic_inf, ic_sup, ip_inf, ip_sup), ~ .x / escala), host = factor(host, ordem))
}
ph <- mj |> filter(memoria == "pinned", direcao == "H2D")
legm <- function(...) legenda(..., "Pinned, CPU→GPU, jobs aprovados; modelo corrigido (custo por chamada por classe de tamanho do pedaço), ajuste ponderado (peso 1/t²) com todos os jobs. Ponto = média de um job (30 cópias); linha = modelo; faixa escura = IC95% da média, com erro-padrão robusto por job; faixa clara = intervalo de predição de 95% para a média de um job novo, não para uma cópia isolada. Só dentro da faixa medida.", largura = 120)
g5 <- banda(ph, data.frame(k = 1, bytes = seq(2^20, 2^28, length.out = 60)), "bytes", 1000) |> mutate(MiB = bytes / 2^20)
p5 <- ggplot(g5, aes(MiB)) +
  geom_ribbon(aes(ymin = pmax(ip_inf, 0), ymax = ip_sup), fill = "#F4B6B6") + geom_ribbon(aes(ymin = pmax(ic_inf, 0), ymax = ic_sup), fill = "#C60000", alpha = .5) +
  geom_line(aes(y = fit), colour = "#7A0000", linewidth = .4) +
  geom_point(data = ph |> filter(k == 1, bytes >= 2^20) |> mutate(host = factor(host, ordem), MiB = bytes / 2^20), aes(MiB, us / 1000), size = .5, alpha = .5) +
  facet_wrap(~host, ncol = 4, scales = "free_y") + scale_x_continuous(limits = c(0, NA)) + scale_y_continuous(limits = c(0, NA)) +
  labs(x = "tamanho do buffer B (MiB)", y = "tempo da cópia (ms)", caption = legm("K = 1, B de 1 a 256 MiB: a inclinação é 1/β.")) + tema_cmp223(9)
g6 <- banda(ph, data.frame(k = seq(1, 64, length.out = 64), bytes = 1024), "k", 1)
p6 <- ggplot(g6, aes(k)) +
  geom_ribbon(aes(ymin = pmax(ip_inf, 0), ymax = ip_sup), fill = "#F4B6B6") + geom_ribbon(aes(ymin = pmax(ic_inf, 0), ymax = ic_sup), fill = "#C60000", alpha = .5) +
  geom_line(aes(y = fit), colour = "#7A0000", linewidth = .4) +
  geom_point(data = ph |> filter(bytes == 1024) |> mutate(host = factor(host, ordem)), aes(k, us), size = .5, alpha = .5) +
  facet_wrap(~host, ncol = 4, scales = "free_y") + scale_x_continuous(limits = c(0, NA), breaks = c(1, 4, 16, 64)) + scale_y_continuous(limits = c(0, NA)) +
  labs(x = "número de chamadas K", y = "tempo da cópia (µs)", caption = legm("B = 1 KiB, K de 1 a 64: a inclinação é α, o custo de cada chamada.")) + tema_cmp223(9)
for (x in list(list(p5, "M5-modelo-predicao-tamanho"), list(p6, "M6-modelo-predicao-chamadas"))) {
  ggsave(file.path(fig, paste0(x[[2]], ".pdf")), x[[1]], width = 10, height = 7, device = cairo_pdf)
  ggsave(file.path(fig, paste0(x[[2]], ".png")), x[[1]], width = 10, height = 7, dpi = 150)
}

# 6. Alocação de variação (Jain, cap. 18; Aula 25): soma de quadrados de cada fator e interação no log do tempo,
#    modelo saturado com os 4 fatores como categóricos, por host, sobre as médias dos jobs aprovados
aloc <- mj |> mutate(B = factor(bytes), K = factor(k)) |> group_by(host) |> group_modify(function(g, key) {
  av <- anova(lm(log(us) ~ B * memoria * direcao * K, data = g)); ss <- setNames(av$`Sum Sq`, trimws(rownames(av))); tot <- sum(ss)
  md <- ss[grepl("memoria|direcao", names(ss))]
  tibble(frac_B = ss[["B"]] / tot, frac_K = ss[["K"]] / tot, frac_BK = ss[["B:K"]] / tot,
         frac_M = ss[["memoria"]] / tot, frac_D = ss[["direcao"]] / tot, frac_max_termo_M_ou_D = max(md) / tot,
         frac_MD_todos = sum(md) / tot, frac_residuo = ss[["Residuals"]] / tot)
}) |> ungroup()
write_csv(aloc, file.path(tab, "modelo-alocacao-variacao.csv"))
# Figura da alocação (material complementar): barras empilhadas por host, a partir de zero, na ordem do enlace
ga <- aloc |> transmute(host, `B` = frac_B, `K` = frac_K, `B × K` = frac_BK, `termos com M ou D` = frac_MD_todos,
                        `resíduo (inclui jobs)` = frac_residuo) |>
  tidyr::pivot_longer(-host, names_to = "termo", values_to = "frac") |>
  mutate(host = factor(host, rev(ordem)), termo = factor(termo, c("B", "K", "B × K", "termos com M ou D", "resíduo (inclui jobs)")))
pa <- ggplot(ga, aes(100 * frac, host, fill = termo)) + geom_col(width = .7) +
  scale_fill_manual(values = c("B" = COR_AZUL, "K" = COR_LARANJA, "B × K" = COR_AZUL_CLARO,
                               "termos com M ou D" = COR_ROXO, "resíduo (inclui jobs)" = "grey80")) +   # paleta do relatório
  scale_x_continuous(limits = c(0, 100.5), expand = c(0, 0)) +
  labs(x = "% da variação de log(tempo) explicada por termo", y = NULL, fill = NULL,
       caption = legenda("Modelo saturado B × M × D × K (fatores categóricos) sobre o log das médias dos jobs aprovados, por host; sem termo de job, cuja variação fica no resíduo. B, K e B × K somam o resto; os termos com M ou D incluem as interações deles.", largura = 110)) +
  tema_cmp223(9) + theme(legend.position = "bottom")
ggsave(file.path(fig, "M7-alocacao-variacao.pdf"), pa, width = 8, height = 5, device = cairo_pdf)
ggsave(file.path(fig, "M7-alocacao-variacao.png"), pa, width = 8, height = 5, dpi = 150)
# Todas as interações de dois fatores (anotação de 23/11: dizer no relatório quais fatores "conversam entre si")
inter2 <- mj |> mutate(B = factor(bytes), K = factor(k)) |> group_by(host) |> group_modify(function(g, key) {
  av <- anova(lm(log(us) ~ B * memoria * direcao * K, data = g)); ss <- setNames(av$`Sum Sq`, trimws(rownames(av)))
  dois <- ss[lengths(regmatches(names(ss), gregexpr(":", names(ss)))) == 1]
  tibble(termo = names(dois), frac = dois / sum(ss))
}) |> ungroup()
write_csv(inter2, file.path(tab, "modelo-interacoes-dois-fatores.csv"))
# 7. Modelo corrigido: o custo de cada chamada depende do tamanho do pedaço c = B/K (achado dos resíduos, 26/11;
#    Aula 25: fator categórico com interação). Classes de c em potências de 4 KiB: <= 1 KiB, 4 KiB, ..., >= 1 MiB.
#    t = c0 + Σ α_classe · K + B/β. Comparado ao de 3 parâmetros por teste F (aninhados), AIC e erro nos jobs pares.
pc <- mj |> filter(memoria == "pinned") |>
  mutate(cls = factor(pmin(pmax(round(log(bytes / k / 1024, 4)), 0), 5))) |> group_by(host, direcao) |> group_modify(function(g, key) {
  tr <- g |> filter(ajuste); te <- g |> filter(!ajuste)
  m0 <- lm(us ~ k + bytes, data = tr, weights = 1 / us^2); m1 <- lm(us ~ k:cls + bytes, data = tr, weights = 1 / us^2)
  er <- function(m) median(abs(predict(m, te) - te$us) / te$us)
  ma <- lm(us ~ k:cls + bytes, data = g, weights = 1 / us^2)   # teste com todos os jobs: com só os ímpares, faltam jobs para a matriz robusta
  nk <- grep("^k:cls", names(coef(ma))[!is.na(coef(ma))], value = TRUE)
  w <- wald_job(ma, g$indice, restricao_iguais(ma, lapply(nk[-1], function(x) c(x, nk[1]))))   # α iguais = 3 parâmetros
  tibble(erro_3par = er(m0), erro_pedaco = er(m1), AIC_3par = AIC(m0), AIC_pedaco = AIC(m1), F = w[["F"]], p = w[["p"]],
         frac_res2_3par = mean(abs(rstandard(m0)) > 2), frac_res2_pedaco = mean(abs(rstandard(m1)) > 2))
}) |> ungroup()
write_csv(pc, file.path(tab, "modelo-pedaco-comparacao.csv"))
cat("MODELO_OK\n"); print(inter); print(coefs |> filter(memoria == "pinned") |> select(host, direcao, alfa_us, beta_GBs, erro_rel_mediano_retidos) , n = 30)
