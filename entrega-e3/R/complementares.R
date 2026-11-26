# Números do material complementar que vêm da campanha de 28/10 e das campanhas complementares de 01 a 03/11,
# expressos por DIFERENÇA (regra do trabalho: comparação por diferença, nunca por razão). Antes, o texto do material
# complementar tinha esses números digitados e em razão (auditoria de 26/11).
# Entradas (manuscript/etapa3-formal): medias-por-job/medias-por-job-formal.csv, distribuicao/caudas-repeticoes.csv,
#   distribuicao/inflacao-media.csv, replicacao/replicacao-{condicoes,resumo}.csv, validacao-cruzada/xval-vs-formal.csv
# Saída: <tabelas>/complementares-valores.csv (macro, valor, origem), lida por numeros.R.
# Uso: Rscript entrega-e3/R/complementares.R <manuscript/etapa3-formal> <tabelas>
invisible(Sys.setlocale("LC_CTYPE", "C.UTF-8"))
suppressMessages({library(readr); library(dplyr)})
a <- commandArgs(trailingOnly = TRUE); M <- a[1]; tab <- a[2]
rd <- function(f) read_csv(file.path(M, f), show_col_types = FALSE)
virg <- function(x, d = 1) { v <- formatC(abs(x), format = "f", digits = d, decimal.mark = ",", big.mark = ".")
  ifelse(x < 0 & v != formatC(0, format = "f", digits = d, decimal.mark = ","), paste0("$-$", v), v) }   # sinal de menos tipográfico
pct <- function(x, d = 1) virg(100 * x, d)
tam <- function(b) ifelse(b >= 2^20, paste0(b / 2^20, "~MiB"), paste0(b / 2^10, "~KiB"))
nome <- c(beagle = "Beagle", draco3 = "Draco3", blaise = "Blaise", cidia = "Cidia", hype5 = "Hype5", saude = "Saude",
          grace2 = "Grace2", lunaris = "Lunaris", poti2 = "Poti2", sirius = "Sirius", tupi4 = "Tupi4")
amd <- c("lunaris", "sirius")
V <- list(); O <- list(); put <- function(k, v, de) { V[[k]] <<- v; O[[k]] <<- de }

# 1. Picos isolados: maior excesso de uma repetição sobre a mediana do seu job (max − mediana), em tempo
m <- rd("medias-por-job/medias-por-job-formal.csv")
pk <- m |> mutate(ex = max_ms - median_ms) |> slice_max(ex, n = 1, with_ties = FALSE)
put("nPicoMaxMs", virg(pk$ex, 2), "medias-por-job-formal.csv")
put("nPicoMaxHost", nome[[pk$node]], "medias-por-job-formal.csv")
put("nPicoMaxCond", paste0(pk$memory, " ", pk$direction, ", ", tam(pk$bytes), ", K = ", pk$k), "medias-por-job-formal.csv")
put("nPicoMaxMedianaMs", virg(pk$median_ms, 1), "medias-por-job-formal.csv")
ca <- rd("distribuicao/caudas-repeticoes.csv")
put("nCaudaMin", pct(min(ca$frac_r_maior_1_5), 2), "caudas-repeticoes.csv"); put("nCaudaMax", pct(max(ca$frac_r_maior_1_5), 2), "caudas-repeticoes.csv")
inf <- rd("distribuicao/inflacao-media.csv")
put("nInflacaoMediana", pct(median(inf$media_sobre_mediana) - 1), "inflacao-media.csv")
put("nInflacaoMax", pct(max(inf$media_sobre_mediana) - 1, 0), "inflacao-media.csv")

# 2. Job lento do Lunaris (833832): pageable D2H, diferença para a mediana dos outros jobs, pelo tamanho de cada cópia
lu <- m |> filter(node == "lunaris", memory == "pageable", direction == "D2H")
ref <- lu |> filter(job != 833832) |> group_by(bytes, k) |> summarise(med = median(mean_ms), mx = max(mean_ms), .groups = "drop")
an <- lu |> filter(job == 833832) |> inner_join(ref, by = c("bytes", "k")) |> mutate(c = bytes / k, dif = mean_ms - med, acima = mean_ms > mx)
put("nLuOutrosJobs", length(unique(lu$job)) - 1, "medias-por-job-formal.csv")
ac <- an |> filter(acima)
put("nLuCopiaMin", tam(min(ac$c)), "medias-por-job-formal.csv"); put("nLuCopiaMax", tam(max(ac$c)), "medias-por-job-formal.csv")
put("nLuAcimaCond", nrow(ac), "medias-por-job-formal.csv")
for (cc in c(262144, 65536, 16384)) {
  x <- ac |> filter(c == cc); s <- c(`262144` = "DuzentosKiB", `65536` = "SessentaKiB", `16384` = "DezesseisKiB")[[as.character(cc)]]
  put(paste0("nLu", s, "Min"), virg(min(x$dif), 2), "medias-por-job-formal.csv")
  put(paste0("nLu", s, "Max"), virg(max(x$dif), 2), "medias-por-job-formal.csv")
}
stopifnot(!any(an$acima[an$c >= 2^20]))   # o texto afirma: nenhuma condição com cópias de 1 MiB ou mais

# 3. Replicação temporal (01 a 03/11): diferença relativa entre a média nova e a da campanha de 28/10, por condição
rr <- rd("replicacao/replicacao-resumo.csv"); rc <- rd("replicacao/replicacao-condicoes.csv") |> mutate(rel = (m_repl - m_formal) / m_formal)
r10 <- rr |> filter(estimando == "media", node != "poti2")
put("nReplCobMin", pct(min(r10$cobertura)), "replicacao-resumo.csv"); put("nReplCobMax", pct(max(r10$cobertura)), "replicacao-resumo.csv")
pp <- rr |> filter(estimando == "media", node == "poti2"); put("nReplCobPotiDois", pct(pp$cobertura), "replicacao-resumo.csv")
tm <- rr |> filter(estimando == "mediana", node == "tupi4"); put("nReplCobTupiQuatroMediana", pct(tm$cobertura, 0), "replicacao-resumo.csv")
c10 <- rc |> filter(estimando == "media", node != "poti2") |> group_by(node) |> summarise(med = median(rel), mn = min(rel), mx = max(rel))
put("nReplDifMedMin", pct(min(c10$med), 2), "replicacao-condicoes.csv"); put("nReplDifMedMax", pct(max(c10$med), 2), "replicacao-condicoes.csv")
put("nReplDifMin", pct(min(c10$mn)), "replicacao-condicoes.csv"); put("nReplDifMax", pct(max(c10$mx)), "replicacao-condicoes.csv")
cp <- rc |> filter(estimando == "media", node == "poti2")
put("nReplPotiDifMed", pct(median(cp$rel)), "replicacao-condicoes.csv")
put("nReplPotiDifMin", pct(min(cp$rel)), "replicacao-condicoes.csv"); put("nReplPotiDifMax", pct(max(cp$rel)), "replicacao-condicoes.csv")
put("nReplPotiMaisRapida", pct(mean(cp$rel < 0), 0), "replicacao-condicoes.csv")
ct <- rc |> filter(estimando == "mediana", node == "tupi4")
put("nReplTupiDifMin", pct(min(ct$rel)), "replicacao-condicoes.csv"); put("nReplTupiDifMax", pct(max(ct$rel)), "replicacao-condicoes.csv")

# 4. Validação cruzada (eventos da GPU contra o instrumento): diferença de throughput nos grandes e de tempo nos pequenos
x <- rd("validacao-cruzada/xval-vs-formal.csv") |>
  mutate(dif_gbps = gbps_xval - gbps_formal, dt_us = (bytes / gbps_formal - bytes / gbps_xval) / 1e3, amd = node %in% amd)
g <- x |> filter(bytes >= 4 * 2^20, memory == "pinned") |> group_by(node, direction, amd) |> summarise(med = median(dif_gbps), .groups = "drop")
for (v in c(FALSE, TRUE)) { s <- if (v) "AMD" else "NVIDIA"; y <- g |> filter(amd == v)
  put(paste0("nXval", s, "Min"), virg(min(y$med), 2), "xval-vs-formal.csv"); put(paste0("nXval", s, "Max"), virg(max(y$med), 2), "xval-vs-formal.csv")
  w <- y |> slice_max(abs(med), n = 1, with_ties = FALSE)
  put(paste0("nXval", s, "Pior"), paste0(nome[[w$node]], " em ", w$direction), "xval-vs-formal.csv") }
pg <- x |> filter(bytes >= 4 * 2^20, memory == "pageable")
put("nXvalPagMin", virg(min(pg$dif_gbps)), "xval-vs-formal.csv"); put("nXvalPagMax", virg(max(pg$dif_gbps)), "xval-vs-formal.csv")
sm <- x |> filter(bytes <= 16384) |> group_by(amd) |> summarise(mn = min(dt_us), md = median(dt_us), mx = max(dt_us))
put("nXvalPequenoNVIDIAMediana", virg(sm$md[!sm$amd]), "xval-vs-formal.csv")
put("nXvalPequenoAMDMin", virg(sm$mn[sm$amd]), "xval-vs-formal.csv"); put("nXvalPequenoAMDMax", virg(sm$mx[sm$amd]), "xval-vs-formal.csv")

stopifnot(!any(grepl("[^A-Za-z]", names(V))))
write_csv(tibble(macro = names(V), valor = unlist(lapply(V, as.character)), origem = paste0(unlist(O), " (", basename(M), ")")),
          file.path(tab, "complementares-valores.csv"))
cat("COMPLEMENTARES_OK\n")
