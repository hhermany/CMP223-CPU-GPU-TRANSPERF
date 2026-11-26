suppressMessages({library(readr);library(dplyr);library(tidyr)})
mj <- read_csv("/home/claude/e3/entrega-e3/tabelas/medias-por-job.csv", show_col_types=FALSE) |> filter(!reprovado, memoria=="pinned") |>
  mutate(us = media_job, pedaco = bytes/k, cls = factor(pmin(pmax(round(log(pedaco/1024,4)),0),5)), ajuste = indice %% 2 == 1)
cat("unidade: exemplo", mj$us[1], "\n")
r <- mj |> group_by(host, direcao) |> group_modify(function(g, key){
  tr <- g |> filter(ajuste); te <- g |> filter(!ajuste)
  m0 <- lm(us ~ k + bytes, data=tr, weights=1/us^2)
  m1 <- lm(us ~ k:cls + bytes, data=tr, weights=1/us^2)
  e <- function(m) median(abs(predict(m, te)-te$us)/te$us)
  rmax <- function(m) max(abs(rstandard(m)))
  f2 <- function(m) mean(abs(rstandard(m))>2)
  av <- anova(m0,m1)
  tibble(erro0=100*e(m0), erro1=100*e(m1), res2_0=100*f2(m0), res2_1=100*f2(m1), resmax0=rmax(m0), resmax1=rmax(m1),
         AIC0=AIC(m0), AIC1=AIC(m1), F=av$F[2], p=av$`Pr(>F)`[2])
}) |> ungroup()
print(as.data.frame(r |> mutate(across(where(is.numeric), ~signif(.x,3)))))
