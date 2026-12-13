# Todos os números citados no texto do relatório, gerados a partir das tabelas do pipeline (nenhum digitado à mão).
# Saída: tabelas/numeros.tex (um \newcommand por número, usado em report/sections/*.tex) e tabelas/numeros.csv
# (o mesmo, legível, com a tabela de origem de cada número).
# Motivo: feedback do professor (24/11) sobre afirmações sem respaldo; regra "todo número sai do construir.sbatch".
# Uso: Rscript entrega-e3/R/numeros.R <tabelas> <hardware.csv> [campanha]
invisible(Sys.setlocale("LC_CTYPE", "C.UTF-8"))
suppressMessages({library(readr); library(dplyr); library(tidyr)})
a <- commandArgs(trailingOnly = TRUE); tab <- a[1]; hw <- read_csv(a[2], show_col_types = FALSE)
campanha <- if (length(a) >= 3) a[3] else "campanha"
rd <- function(f) read_csv(file.path(tab, f), show_col_types = FALSE)
rk <- rd("ranking-host-condicao.csv"); dec <- rd("decisoes-ranking.csv"); lid <- rd("lideres.csv")
rob <- rd("robustez-resumo.csv"); loo <- rd("robustez-loo.csv"); rl <- rd("robustez-lider.csv")
falhas <- rd("precisao-falhas.csv"); prec <- rd("precisao-por-host.csv"); disp <- rd("dispersao-por-host.csv")
cm <- rd("configuracao-media-resumo.csv"); ctr <- rd("contrastes-resumo.csv"); aq <- rd("aquecimento-sensibilidade.csv")

nome <- c(beagle = "Beagle", draco3 = "Draco3", blaise = "Blaise", cidia = "Cidia", hype5 = "Hype5", saude = "Saude",
          grace2 = "Grace2", lunaris = "Lunaris", poti2 = "Poti2", sirius = "Sirius", tupi4 = "Tupi4")
virg <- function(x, d = 1) formatC(x, format = "f", digits = d, decimal.mark = ",", big.mark = ".")
int <- function(x) formatC(x, format = "d", big.mark = ".", decimal.mark = ",")
pct <- function(x, d = 1) virg(100 * x, d)
tam <- function(b) ifelse(b >= 2^20, paste0(b / 2^20, "~MiB"), paste0(b / 2^10, "~KiB"))
N <- list(); orig <- list()
put <- function(k, v, de) { N[[k]] <<- v; orig[[k]] <<- de }

# Recorte central: pinned, H2D, K = 1
rc <- rk |> filter(memoria == "pinned", direcao == "H2D", k == 1)
lider_b <- rc |> filter(rank == 1) |> arrange(bytes)
for (b in c(1024, 4096, 2^20, 2^28)) {
  l <- lider_b |> filter(bytes == b); s <- rc |> filter(bytes == b, rank == 2)
  sfx <- c(`1024` = "UmKiB", `4096` = "QuatroKiB", `1048576` = "UmMiB", `268435456` = "DuzentosMiB")[as.character(b)]
  put(paste0("nLider", sfx), nome[l$host], "ranking-host-condicao.csv")
  put(paste0("nTempoLider", sfx), if (b >= 2^24) virg(l$media / 1000, 2) else virg(l$media, 2), "ranking-host-condicao.csv")
  put(paste0("nSemiLider", sfx), if (b >= 2^24) virg(l$semi_ic / 1000, 2) else virg(l$semi_ic, 2), "ranking-host-condicao.csv")
  put(paste0("nSegundo", sfx), nome[s$host], "ranking-host-condicao.csv")
}
put("nVazaoLiderDuzentosMiB", virg(2^28 / (lider_b$media[lider_b$bytes == 2^28] * 1e-6) / 1e9, 1), "ranking-host-condicao.csv")
# Faixas de tamanho em que cada host lidera (recorte central), em ordem de tamanho: "Poti2 de 1~KiB a 1~MiB; ..."
fx <- lider_b |> mutate(g = cumsum(host != lag(host, default = first(host)))) |> group_by(g, host) |>
  summarise(de = min(bytes), ate = max(bytes), .groups = "drop") |>
  mutate(txt = ifelse(de == ate, paste0(nome[host], " em ", tam(de)), paste0(nome[host], " de ", tam(de), " a ", tam(ate))))
put("nFaixasLider", paste(fx$txt, collapse = "; "), "ranking-host-condicao.csv")
# As mesmas faixas nas outras combinações de memória e direção (K = 1), para o texto que acompanha a F10 (pinned e
# pageable) e a tabela do 1º grupo por tamanho (03/12).
faixas <- function(m, dd) {
  rk |> filter(memoria == m, direcao == dd, k == 1, rank == 1) |> arrange(bytes) |>
    mutate(g = cumsum(host != lag(host, default = first(host)))) |> group_by(g, host) |>
    summarise(de = min(bytes), ate = max(bytes), .groups = "drop") |>
    mutate(txt = ifelse(de == ate, paste0(nome[host], " em ", tam(de)), paste0(nome[host], " de ", tam(de), " a ", tam(ate)))) |>
    pull(txt) |> paste(collapse = "; ")
}
put("nFaixasLiderPag", faixas("pageable", "H2D"), "ranking-host-condicao.csv")
put("nFaixasLiderPinDtoH", faixas("pinned", "D2H"), "ranking-host-condicao.csv")
put("nFaixasLiderPagDtoH", faixas("pageable", "D2H"), "ranking-host-condicao.csv")
# Vantagem do líder sobre o 2º nos tamanhos pequenos (≤ 1 MiB) do recorte central, em µs
v <- lider_b |> filter(bytes <= 2^20)
put("nVantagemPequenosMin", virg(min(v$dif_prox), 2), "ranking-host-condicao.csv")
put("nVantagemPequenosMax", virg(max(v$dif_prox), 2), "ranking-host-condicao.csv")
# Tabela 7 (autor, 13/12): células com K = 1 em que o 2º colocado não difere do 1º (Welch + Holm), tamanho dessas
# diferenças, e quantas vezes o Tupi4 teve média menor que o Poti2 (os dois alternam a posição).
k1 <- rk |> filter(k == 1)
emp <- k1 |> filter(primeiro_grupo, rank > 1) |>
  inner_join(k1 |> filter(rank == 1) |> select(memoria, bytes, direcao, media_lider = media), by = c("memoria", "bytes", "direcao"))
put("nEmpateCelulas", int(nrow(distinct(emp, memoria, bytes, direcao))), "ranking-host-condicao.csv")
put("nEmpateDifMin", virg(min(emp$dif_lider), 3), "ranking-host-condicao.csv")
put("nEmpateDifMax", virg(max(emp$dif_lider), 2), "ranking-host-condicao.csv")
put("nEmpatePctMin", pct(min(emp$dif_lider / emp$media_lider)), "ranking-host-condicao.csv")
put("nEmpatePctMax", pct(max(emp$dif_lider / emp$media_lider)), "ranking-host-condicao.csv")
put("nEmpatePMin", virg(min(emp$p_lider_holm), 2), "ranking-host-condicao.csv")
tp <- k1 |> filter(host %in% c("poti2", "tupi4")) |> select(memoria, bytes, direcao, host, media) |> pivot_wider(names_from = host, values_from = media)
put("nTupiMenorKUm", int(sum(tp$tupi4 < tp$poti2)), "ranking-host-condicao.csv")
put("nCondKUm", int(nrow(tp)), "ranking-host-condicao.csv")
amd <- rc |> filter(bytes == 1024, host %in% c("lunaris", "sirius"))
put("nTempoAMDUmKiBMin", virg(min(amd$media), 1), "ranking-host-condicao.csv")
put("nTempoAMDUmKiBMax", virg(max(amd$media), 1), "ranking-host-condicao.csv")

# Todas as 160 condições
lid <- lid |> arrange(desc(condicoes_em_1o))
put("nLideresLista", paste0(nome[lid$host], " em ", lid$condicoes_em_1o, collapse = ", "), "lideres.csv")
nunca <- setdiff(hw$host, lid$host)
put("nNuncaLideram", length(nunca), "lideres.csv"); put("nNuncaLideramLista", paste(nome[nunca], collapse = ", "), "lideres.csv")
put("nLiderDistinguivel", dec$lider_distinguivel_do_segundo, "decisoes-ranking.csv")
put("nLiderNaoDistinguivel", dec$condicoes - dec$lider_distinguivel_do_segundo, "decisoes-ranking.csv")
put("nLiderIgualMediaMediana", dec$lider_igual_media_mediana, "decisoes-ranking.csv")
put("nPosicoesIguaisMediaMediana", int(dec$posicoes_iguais_media_mediana), "decisoes-ranking.csv")
put("nLiderIgualAprovadosTodos", dec$lider_igual_aprovados_todos, "decisoes-ranking.csv")
put("nPosicoesIguaisAprovadosTodos", int(dec$posicoes_iguais_aprovados_todos), "decisoes-ranking.csv")
put("nMetaAtingida", int(dec$meta_5pct_atingida), "decisoes-ranking.csv")
put("nMetaFalhas", int(dec$host_condicao - dec$meta_5pct_atingida), "decisoes-ranking.csv")
put("nAssimetricas", int(sum(rk$assimetria > 1, na.rm = TRUE)), "ranking-host-condicao.csv")
put("nAssimetriaPositiva", int(sum(rk$assimetria > 0, na.rm = TRUE)), "ranking-host-condicao.csv")   # forma: cauda à direita (05c, 13/12)
put("nMediaAcimaMediana", int(sum(rk$media > rk$mediana_bruta, na.rm = TRUE)), "ranking-host-condicao.csv")   # média das médias de job acima da mediana das medidas

# Robustez (robustez.R)
mx <- loo |> slice_max(mudanca_max_rel, n = 1, with_ties = FALSE)
put("nLooMax", pct(mx$mudanca_max_rel), "robustez-loo.csv")
put("nLooMaxHost", nome[mx$host], "robustez-loo.csv")
put("nLooMaxCond", paste(mx$memoria, mx$direcao, tam(mx$bytes)), "robustez-loo.csv")
put("nLooMaxJob", mx$job_mais_influente, "robustez-loo.csv")
put("nLooMediana", pct(median(loo$mudanca_max_rel), 2), "robustez-loo.csv")
if ("lider_estavel_um_job" %in% names(rl)) {
  put("nLiderEstavelUmJob", sum(rl$lider_estavel_um_job), "robustez-lider.csv")
  put("nLiderSensivelUmJob", sum(!rl$lider_estavel_um_job), "robustez-lider.csv")
}
if ("lider_estavel_um_job" %in% names(rl)) {
  pr <- rl |> filter(!lider_estavel_um_job) |> mutate(par = paste(nome[lider], "e", nome[segundo])) |> count(par, sort = TRUE)
  put("nLiderSensivelPares", if (nrow(pr)) paste0(pr$n, " entre ", pr$par, collapse = ", ") else "nenhuma", "robustez-lider.csv")
}
lagh <- read_csv(file.path(tab, "robustez-lag-por-host.csv"), show_col_types = FALSE) |> filter(dependentes >= 5) |>
  arrange(desc(dependentes))
put("nLagHostsExcesso", if (nrow(lagh)) paste0(nome[lagh$host], " (", lagh$dependentes, ")", collapse = ", ") else "nenhum host", "robustez-lag-por-host.csv")
fh <- falhas |> count(host, sort = TRUE)
put("nFalhasPorHost", if (nrow(fh)) paste0(nome[fh$host], " (", fh$n, ")", collapse = ", ") else "nenhum", "precisao-falhas.csv")
if ("lider_robusto_combinado" %in% names(rl)) put("nLiderSinalizadoCombinado", sum(!rl$lider_robusto_combinado), "robustez-lider.csv")
put("nLagDependentes", rob$lag_dependentes, "robustez-resumo.csv")
put("nLagEsperado", round(rob$lag_esperado_1pct), "robustez-resumo.csv")
put("nFalhasPrecisao", nrow(falhas), "precisao-falhas.csv")
put("nFalhasPrecisaoPior", pct(max(falhas$precisao_rel)), "precisao-falhas.csv")
put("nFalhasPrecisaoLider", sum(falhas$rank == 1), "precisao-falhas.csv")

# Dispersão (dispersao.R)
put("nCovMedidasMin", pct(min(disp$cov_medidas_mediano)), "dispersao-por-host.csv")
put("nCovMedidasMax", pct(max(disp$cov_medidas_mediano)), "dispersao-por-host.csv")
put("nCovJobsMin", pct(min(disp$cov_jobs_mediano)), "dispersao-por-host.csv")
put("nCovJobsMax", pct(max(disp$cov_jobs_mediano)), "dispersao-por-host.csv")

# Configuração média (configuracao_media.R)
put("nConfMediaSemHost", cm$sem_host_a_10pct_da_media, "configuracao-media-resumo.csv")
put("nConfMediaHostsMedianos", cm$hosts_diferentes_como_mediano, "configuracao-media-resumo.csv")

# Contrastes no mesmo job (contrastes.R)
for (i in seq_len(nrow(ctr))) {
  s <- c(`D2H - H2D` = "Direcao", `K - 1` = "Granularidade", `pageable - pinned` = "Memoria")[ctr$contraste[i]]
  if (is.na(s)) next
  put(paste0("nContraste", s, "Positivo"), int(ctr$positivo[i]), "contrastes-resumo.csv")
  put(paste0("nContraste", s, "Negativo"), int(ctr$negativo[i]), "contrastes-resumo.csv")
  put(paste0("nContraste", s, "NaoDetectada"), int(ctr$`nao detectada`[i]), "contrastes-resumo.csv")
  put(paste0("nContraste", s, "Total"), int(ctr$positivo[i] + ctr$negativo[i] + ctr$`nao detectada`[i]), "contrastes-resumo.csv")
}

# Seção 5: vazão, memória, granularidade e direção (ficha.R, contrastes.R), jobs aprovados
fi <- rd("ficha-hosts.csv")
amd <- c("lunaris", "sirius")
mn <- fi |> slice_min(vazao_256MiB_GBs, n = 1); mxv <- fi |> slice_max(vazao_256MiB_GBs, n = 1)
put("nVazaoMin", virg(mn$vazao_256MiB_GBs, 1), "ficha-hosts.csv"); put("nVazaoMinHost", nome[mn$host], "ficha-hosts.csv")
put("nVazaoMax", virg(mxv$vazao_256MiB_GBs, 1), "ficha-hosts.csv"); put("nVazaoMaxHost", nome[mxv$host], "ficha-hosts.csv")
put("nAlfaMin", virg(min(fi$alfa_us_por_chamada), 1), "ficha-hosts.csv"); put("nAlfaMax", virg(max(fi$alfa_us_por_chamada), 1), "ficha-hosts.csv")
put("nNVIDIA", sum(!fi$host %in% amd), "ficha-hosts.csv")
cmem <- rd("contraste-memoria.csv")
peq <- cmem |> filter(!host %in% amd, direcao == "H2D", k == 1, bytes <= 16384)
put("nPageableVencePequenos", sum(peq$sinal == "negativo"), "contraste-memoria.csv"); put("nPageablePequenosTotal", nrow(peq), "contraste-memoria.csv")
put("nPageableVenceMin", virg(min(-peq$dif_us[peq$sinal == "negativo"]), 2), "contraste-memoria.csv")
put("nPageableVenceMax", virg(max(-peq$dif_us[peq$sinal == "negativo"]), 2), "contraste-memoria.csv")
ex <- peq |> filter(sinal != "negativo")
put("nPageablePequenosExcecoes", if (nrow(ex)) paste0(nome[ex$host], " em ", tam(ex$bytes), " (", gsub("nao detectada", "diferença não detectada", ex$sinal), ")", collapse = "; ") else "nenhuma", "contraste-memoria.csv")
# Draco3 nas cópias pequenas da CPU para a GPU (autor, 13/12: "Draco3 tem uma diferença muito grande em cópias pequenas")
d64 <- cmem |> filter(direcao == "H2D", k == 1, bytes == 65536) |> arrange(desc(dif_us))
put("nPagDracoSessentaQuatro", virg(d64$dif_us[d64$host == "draco3"], 0), "contraste-memoria.csv")
put("nPagSegundoSessentaQuatro", virg(d64$dif_us[2], 1), "contraste-memoria.csv"); put("nPagSegundoSessentaQuatroHost", nome[d64$host[2]], "contraste-memoria.csv")
put("nPagDracoDuzentosKiB", virg(cmem$dif_us[cmem$host == "draco3" & cmem$direcao == "H2D" & cmem$k == 1 & cmem$bytes == 262144], 0), "contraste-memoria.csv")
put("nPinnedNuncaPerdeAMD", sum(cmem$host %in% amd & cmem$sinal == "negativo") == 0, "contraste-memoria.csv")
for (d in c("H2D", "D2H")) {
  g <- cmem |> filter(bytes == 2^28, k == 1, direcao == d)
  a1 <- g |> slice_min(dif_us, n = 1); a2 <- g |> slice_max(dif_us, n = 1)
  dn <- c(H2D = "HtwoD", D2H = "DtwoH")[d]
  put(paste0("nGanhoPinned", dn, "Min"), virg(a1$dif_us / 1000, 2), "contraste-memoria.csv"); put(paste0("nGanhoPinned", dn, "MinHost"), nome[a1$host], "contraste-memoria.csv")
  put(paste0("nGanhoPinned", dn, "Max"), virg(a2$dif_us / 1000, 1), "contraste-memoria.csv"); put(paste0("nGanhoPinned", dn, "MaxHost"), nome[a2$host], "contraste-memoria.csv")
}
cg <- rd("contraste-granularidade.csv") |> filter(memoria == "pinned", direcao == "H2D", k == 64)
g1 <- cg |> filter(bytes == 1024); gmn <- g1 |> slice_min(dif_us, n = 1); gmx <- g1 |> slice_max(dif_us, n = 1)
put("nFracUmKiBMin", virg(gmn$dif_us, 0), "contraste-granularidade.csv"); put("nFracUmKiBMinHost", nome[gmn$host], "contraste-granularidade.csv")
put("nFracUmKiBMax", virg(gmx$dif_us / 1000, 2), "contraste-granularidade.csv"); put("nFracUmKiBMaxHost", nome[gmx$host], "contraste-granularidade.csv")
put("nFracPorChamadaMin", virg(min(g1$dif_us) / 63, 1), "contraste-granularidade.csv"); put("nFracPorChamadaMax", virg(max(g1$dif_us) / 63, 1), "contraste-granularidade.csv")
g2 <- cg |> filter(bytes == 2^28)
put("nFracGrandeMin", virg(min(g2$dif_us) / 1000, 2), "contraste-granularidade.csv"); put("nFracGrandeMax", virg(max(g2$dif_us) / 1000, 2), "contraste-granularidade.csv")
cgall <- rd("contraste-granularidade.csv")
put("nFracMaisRapido", sum(cgall$sinal == "negativo"), "contraste-granularidade.csv"); put("nFracNaoDetectada", sum(cgall$sinal == "nao detectada"), "contraste-granularidade.csv")
cd <- rd("contraste-direcao.csv") |> filter(bytes == 2^28, k == 1)
pin <- cd |> filter(memoria == "pinned", !host %in% c(amd, "grace2"))
put("nDirPinnedDtwoHMaisRapido", sum(pin$sinal == "negativo"), "contraste-direcao.csv"); put("nDirPinnedNVIDIAxSeis", nrow(pin), "contraste-direcao.csv")
put("nDirPinnedMin", virg(min(-pin$dif_us) / 1000, 1), "contraste-direcao.csv"); put("nDirPinnedMax", virg(max(-pin$dif_us) / 1000, 1), "contraste-direcao.csv")
put("nDirPinnedMaxHost", nome[pin$host[which.max(-pin$dif_us)]], "contraste-direcao.csv")
pag <- cd |> filter(memoria == "pageable") |> arrange(desc(dif_us))
put("nDirPageableLista", paste0(nome[pag$host], " (", ifelse(pag$dif_us > 0, "+", "$-$"), virg(abs(pag$dif_us) / 1000, 1), "~ms)", collapse = ", "), "contraste-direcao.csv")

# Afinidade NUMA (analysis/numa_diferencas.py, campanha de 02/11): CPU 0 contra CPU do nó da GPU
if (file.exists(file.path(tab, "numa-diferencas-destaques.csv"))) {
  nu <- rd("numa-diferencas-destaques.csv")
  for (h in nu$host) {
    r <- nu |> filter(host == h); H <- gsub("[0-9]", "", nome[h]); H <- paste0(H, c(cidia = "", draco3 = "Tres", grace2 = "Dois", hype5 = "Cinco")[h])
    put(paste0("nNumaPinnedRel", H), pct(r$pinned_ge4MiB_dif_rel_mediana), "numa-diferencas-destaques.csv")
    put(paste0("nNumaPagLocal", H), virg(r$pageable_D2H_256MiB_local_ms, 1), "numa-diferencas-destaques.csv")
    put(paste0("nNumaPagCpuZero", H), virg(r$pageable_D2H_256MiB_cpu0_ms, 1), "numa-diferencas-destaques.csv")
    put(paste0("nNumaPagDif", H), virg(r$pageable_D2H_256MiB_dif_ms, 1), "numa-diferencas-destaques.csv")
  }
}
# Mesmo enlace Gen3 x16, throughput diferente (ficha.R)
vz <- setNames(fi$vazao_256MiB_GBs, fi$host)
put("nVazaoCidia", virg(vz[["cidia"]], 1), "ficha-hosts.csv"); put("nVazaoSaude", virg(vz[["saude"]], 1), "ficha-hosts.csv")
put("nVazaoSaudeMenosCidia", virg(vz[["saude"]] - vz[["cidia"]], 1), "ficha-hosts.csv")
put("nMetaAtingidaPct", pct(dec$meta_5pct_atingida / dec$host_condicao), "decisoes-ranking.csv")

# Reinício dos nós (analysis/vazao_por_reinicio.py e entrega-e3/R/reinicio.R, 13/12): vazão pinned de 256 MiB por época
# de boot de cada host, nas campanhas com o mesmo benchmark; hosts em que ela mudou com o reinício e perfil por tamanho.
if (file.exists(file.path(tab, "reinicio-mudancas.csv"))) {
  rm_ <- rd("reinicio-mudancas.csv"); rt_ <- rd("reinicio-tamanhos.csv"); rj_ <- rd("vazao-por-job-reinicio.csv.gz")
  lst <- function(x) sub(", ([^,]*)$", " e \\1", paste(x, collapse = ", "))
  mud_ <- rm_ |> filter(abs(dif_rel) > .05, dif_inf * dif_sup > 0)
  mh_ <- mud_ |> filter(direcao == "H2D") |> arrange(boot); md_ <- mud_ |> filter(direcao == "D2H")
  put("nReinHosts", lst(nome[sort(unique(mud_$host))]), "reinicio-mudancas.csv")
  put("nReinAntes", virg(mean(mh_$antes), 1), "reinicio-mudancas.csv"); put("nReinDepois", virg(mean(mh_$depois), 1), "reinicio-mudancas.csv")
  put("nReinPerda", virg(-mean(mh_$dif), 1), "reinicio-mudancas.csv"); put("nReinPerdaPct", virg(-100 * mean(mh_$dif_rel), 0), "reinicio-mudancas.csv")
  put("nReinDtwoHAntes", virg(mean(md_$antes), 1), "reinicio-mudancas.csv")
  put("nReinDtwoHDepoisMin", virg(min(md_$depois), 1), "reinicio-mudancas.csv"); put("nReinDtwoHDepoisMax", virg(max(md_$depois), 1), "reinicio-mudancas.csv")
  for (h in mh_$host) put(paste0("nReinBoot", c(tupi4 = "TupiQuatro", poti2 = "PotiDois")[[h]]), format(as.POSIXct(mh_$boot[mh_$host == h], tz = "UTC"), "%d/%m"), "reinicio-mudancas.csv")
  out_ <- rm_ |> filter(abs(dif_rel) <= .05)
  put("nReinOutros", lst(nome[sort(setdiff(unique(out_$host), mud_$host))]), "reinicio-mudancas.csv")
  put("nReinOutrosMaxPct", virg(100 * max(abs(out_$dif_rel)), 2), "reinicio-mudancas.csv")
  pt_ <- rt_ |> filter(memoria == "pinned")
  put("nReinPeqMax", virg(max(abs(pt_$dif_us[pt_$bytes <= 2^18])), 1), "reinicio-tamanhos.csv")
  put("nReinUmMiBMin", virg(min(pt_$dif_us[pt_$bytes == 2^20]), 0), "reinicio-tamanhos.csv")
  put("nReinUmMiBMax", virg(max(pt_$dif_us[pt_$bytes == 2^20]), 0), "reinicio-tamanhos.csv")
  put("nReinGrandeMin", virg(min(pt_$dif_us[pt_$bytes == 2^28]) / 1000, 1), "reinicio-tamanhos.csv")
  put("nReinGrandeMax", virg(max(pt_$dif_us[pt_$bytes == 2^28]) / 1000, 1), "reinicio-tamanhos.csv")
  put("nReinJobs", int(n_distinct(paste(rj_$campanha, rj_$host, rj_$job))), "vazao-por-job-reinicio.csv.gz")
  put("nReinCampanhas", int(n_distinct(rj_$campanha)), "vazao-por-job-reinicio.csv.gz")
  put("nReinInicio", format(min(as.POSIXct(rj_$utc, tz = "UTC")), "%d/%m"), "vazao-por-job-reinicio.csv.gz")
  put("nReinFim", format(max(as.POSIXct(rj_$utc, tz = "UTC")), "%d/%m"), "vazao-por-job-reinicio.csv.gz")
  put("nReinEstaveis", int(n_distinct(rj_$host) - n_distinct(mud_$host)), "reinicio-mudancas.csv")
  sm_ <- out_ |> filter(host %in% mud_$host, direcao == "H2D")
  if (nrow(sm_)) put("nReinBootSemMudanca", paste(format(as.POSIXct(sm_$boot, tz = "UTC"), "%d/%m"), collapse = " e "), "reinicio-mudancas.csv")
}

# Memória da GPU medida, lida do nvidia-smi -q de cada job (analysis/memoria_gpu.py; autor, 13/12: "a que tem mais
# memória fez diferença?"). Nas AMD o rocm-smi dos jobs não registrou a capacidade: sem macro, o texto diz "não registrada".
if (file.exists(file.path(tab, "memoria-gpu.csv"))) {
  mg_ <- rd("memoria-gpu.csv") |> filter(!is.na(memoria_gpu_mib))
  hm_ <- c(beagle = "Beagle", draco3 = "DracoTres", blaise = "Blaise", cidia = "Cidia", hype5 = "HypeCinco", saude = "Saude",
           grace2 = "GraceDois", lunaris = "Lunaris", poti2 = "PotiDois", sirius = "Sirius", tupi4 = "TupiQuatro")
  for (i in seq_len(nrow(mg_))) put(paste0("nMemGpu", hm_[[mg_$host[i]]]), virg(mg_$memoria_gpu_mib[i] / 1024, 0), "memoria-gpu.csv")
  put("nMemGpuHosts", int(nrow(mg_)), "memoria-gpu.csv")
}

# Modelo linear (modelo.R, Aulas 23 a 25)
if (file.exists(file.path(tab, "modelo-coeficientes.csv"))) {
  mc <- rd("modelo-coeficientes.csv"); nv <- mc |> filter(memoria == "pinned", !host %in% amd)
  am <- mc |> filter(memoria == "pinned", host %in% amd)
  put("nModAlfaMin", virg(min(mc$alfa_us[mc$memoria == "pinned"]), 1), "modelo-coeficientes.csv")
  put("nModAlfaMax", virg(max(mc$alfa_us[mc$memoria == "pinned"]), 1), "modelo-coeficientes.csv")
  put("nModBetaMin", virg(min(mc$beta_GBs[mc$memoria == "pinned"]), 1), "modelo-coeficientes.csv")
  put("nModBetaMax", virg(max(mc$beta_GBs[mc$memoria == "pinned"]), 1), "modelo-coeficientes.csv")
  for (d in c("H2D", "D2H")) {
    dn <- c(H2D = "HtwoD", D2H = "DtwoH")[d]; x <- nv |> filter(direcao == d)
    put(paste0("nModErroNVIDIA", dn, "Min"), pct(min(x$erro_rel_mediano_retidos)), "modelo-coeficientes.csv")
    put(paste0("nModErroNVIDIA", dn, "Max"), pct(max(x$erro_rel_mediano_retidos)), "modelo-coeficientes.csv")
  }
  put("nModErroAMDMin", pct(min(am$erro_rel_mediano_retidos)), "modelo-coeficientes.csv")
  put("nModErroAMDMax", pct(max(am$erro_rel_mediano_retidos)), "modelo-coeficientes.csv")
  put("nModErroNVIDIAMaxGeral", pct(max(nv$erro_rel_mediano_retidos)), "modelo-coeficientes.csv")
  put("nModAlfaICLarguraMax", pct(max((nv$alfa_sup - nv$alfa_inf) / 2 / nv$alfa_us)), "modelo-coeficientes.csv")
  al <- rd("modelo-alocacao-variacao.csv")
  for (v in c("B", "K", "BK")) { x <- al[[paste0("frac_", v)]]
    put(paste0("nAloc", v, "Min"), pct(min(x), 0), "modelo-alocacao-variacao.csv"); put(paste0("nAloc", v, "Max"), pct(max(x), 0), "modelo-alocacao-variacao.csv")
    put(paste0("nAloc", v, "Mediana"), pct(median(x), 0), "modelo-alocacao-variacao.csv") }
  put("nAlocMDMax", pct(max(al$frac_max_termo_M_ou_D)), "modelo-alocacao-variacao.csv")
  put("nAlocDMax", pct(max(al$frac_D)), "modelo-alocacao-variacao.csv")
  i2 <- rd("modelo-interacoes-dois-fatores.csv") |> group_by(termo) |> summarise(med = median(frac), .groups = "drop") |> arrange(desc(med)) |> head(3)
  nomes <- c(B = "B", K = "K", memoria = "M", direcao = "D")
  rot <- vapply(strsplit(i2$termo, ":"), function(x) paste(nomes[x], collapse = " $\\times$ "), "")
  put("nAlocInteracoesTop", paste0(rot, " (", pct(i2$med), "%)", collapse = ", "), "modelo-interacoes-dois-fatores.csv")
  if (file.exists(file.path(tab, "modelo-pedaco-comparacao.csv"))) {
    mp <- rd("modelo-pedaco-comparacao.csv"); amdh <- mp$host %in% amd
    put("nPedModMelhorAIC", sum(mp$AIC_pedaco < mp$AIC_3par), "modelo-pedaco-comparacao.csv"); put("nPedModTotal", nrow(mp), "modelo-pedaco-comparacao.csv")
    put("nPedModMelhorErro", sum(mp$erro_pedaco < mp$erro_3par), "modelo-pedaco-comparacao.csv")
    put("nPedModErroNVIDIAMax", pct(max(mp$erro_pedaco[!amdh])), "modelo-pedaco-comparacao.csv")
    put("nPedModErroAMDMin", pct(min(mp$erro_pedaco[amdh])), "modelo-pedaco-comparacao.csv"); put("nPedModErroAMDMax", pct(max(mp$erro_pedaco[amdh])), "modelo-pedaco-comparacao.csv")
    pior <- mp[mp$erro_pedaco > mp$erro_3par, ]
    put("nPedModPiorLista", if (nrow(pior)) paste0(nome[pior$host], " ", pior$direcao, collapse = ", ") else "nenhuma", "modelo-pedaco-comparacao.csv")
  }
  mi <- rd("modelo-interacao-host.csv")
  put("nModInteracaoFMin", virg(min(mi$F), 0), "modelo-interacao-host.csv")
  pm <- max(mi$p); put("nModInteracaoPMax", if (pm < 1e-6) "$< 10^{-6}$" else virg(pm, 3), "modelo-interacao-host.csv")
  put("nModInteracaoAICMenor", sum(mi$AIC_interacao < mi$AIC_aditivo), "modelo-interacao-host.csv")
  mr <- rd("modelo-regimes-pageable.csv")
  put("nModRegimesMelhor", sum(mr$p < 0.01 & mr$AIC_dois < mr$AIC_um), "modelo-regimes-pageable.csv")
  put("nModRegimesTotal", nrow(mr), "modelo-regimes-pageable.csv")
  dgn <- rd("modelo-diagnostico.csv") |> filter(memoria == "pinned", direcao == "H2D")
  put("nModResAcimaDoisMax", pct(max(dgn$frac_res_acima_2)), "modelo-diagnostico.csv")
  put("nModCorOrdemMaxAbs", virg(max(abs(dgn$cor_res_ordem)), 2), "modelo-diagnostico.csv")
  put("nModCookMax", virg(max(dgn$cook_max), 2), "modelo-diagnostico.csv")
  if (file.exists(file.path(tab, "modelo-residuo-sinal-por-condicao.csv"))) {
    sg <- rd("modelo-residuo-sinal-por-condicao.csv") |> filter(abs(media) >= 1)   # condições com resíduo médio de 1 desvio ou mais
    put("nResSinalCond", int(nrow(sg)), "modelo-residuo-sinal-por-condicao.csv")
    put("nResSinalConcMediana", pct(median(sg$conc), 0), "modelo-residuo-sinal-por-condicao.csv")
  }
}

# Custo por chamada pelo tamanho do pedaço (custo_por_pedaco.R; achado dos resíduos do modelo)
if (file.exists(file.path(tab, "custo-por-pedaco-faixas.csv"))) {
  fx <- rd("custo-por-pedaco-faixas.csv")
  for (f in c("NVIDIA", "AMD")) for (z in c("pequeno", "grande")) {
    x <- fx$us[fx$fam == f & fx$faixa == z]
    put(paste0("nPedaco", f, ifelse(z == "pequeno", "Pequeno", "Grande"), "Min"), virg(min(x)), "custo-por-pedaco-faixas.csv")
    put(paste0("nPedaco", f, ifelse(z == "pequeno", "Pequeno", "Grande"), "Max"), virg(max(x)), "custo-por-pedaco-faixas.csv")
  }
  sob <- fx |> filter(fam == "NVIDIA") |> group_by(host) |> summarise(d = us[faixa == "grande"] - us[faixa == "pequeno"], .groups = "drop")
  put("nPedacoNVIDIASobe", sum(sob$d > 0), "custo-por-pedaco-faixas.csv"); put("nPedacoNVIDIATotal", nrow(sob), "custo-por-pedaco-faixas.csv")
}

# Reprodutibilidade do custo por chamada entre campanhas (investigação dos resíduos, 26/11): campanha de 28/10 × atual
fa28 <- "manuscript/etapa3-campanha3/investigacao-residuos/contraste-granularidade-formal-20261028.csv"
if (file.exists(fa28)) {
  pcf <- function(x) x |> filter(memoria == "pinned") |> mutate(pc = dif_us / (k - 1)) |> select(host, direcao, bytes, k, pc)
  rr <- inner_join(pcf(read_csv(fa28, show_col_types = FALSE)), pcf(rd("contraste-granularidade.csv")), by = c("host", "direcao", "bytes", "k"))
  put("nPedReprodCor", virg(cor(rr$pc.x, rr$pc.y), 3), "contraste-granularidade.csv × campanha de 28/10")
  put("nPedReprodPares", int(nrow(rr)), "contraste-granularidade.csv × campanha de 28/10")
}

# Correção de Holm por família (contrastes.R dá J, diferença e meia-largura do IC t; o p sai do mesmo t)
holm <- function(f) { d <- rd(f); se <- d$semi / qt(.975, d$J - 1); p <- 2 * pt(-abs(d$dif_us / se), d$J - 1)
  d$sig <- p.adjust(p, "holm") < 0.05; d }
hm <- holm("contraste-memoria.csv"); hg <- holm("contraste-granularidade.csv")
put("nHolmMemTotal", int(nrow(hm)), "contraste-memoria.csv"); put("nHolmGranTotal", int(nrow(hg)), "contraste-granularidade.csv")
put("nHolmMemPageable", int(sum(hm$sig & hm$dif_us < 0)), "contraste-memoria.csv")
put("nHolmMemPinned", int(sum(hm$sig & hm$dif_us > 0)), "contraste-memoria.csv")
put("nHolmGranMaisLento", int(sum(hg$sig & hg$dif_us > 0)), "contraste-granularidade.csv")
h2 <- hm |> filter(!host %in% amd, direcao == "H2D", bytes <= 16384)
put("nHolmHdoisKUm", sum(h2$sig & h2$dif_us < 0 & h2$k == 1), "contraste-memoria.csv"); put("nHolmHdoisKUmTotal", sum(h2$k == 1), "contraste-memoria.csv")
put("nHolmHdoisKMais", sum(h2$sig & h2$dif_us < 0 & h2$k > 1), "contraste-memoria.csv"); put("nHolmHdoisKMaisTotal", sum(h2$k > 1), "contraste-memoria.csv")

# Tamanho de meia banda n1/2 = (c0 + alfa) * beta e granularidade K = 64 em 1 KiB (ficha.R: pinned, H2D)
fi <- rd("ficha-hosts.csv") |> mutate(nmeio = (c0_us + alfa_us_por_chamada) * beta_GBs * 1e3)
kb <- function(b) ifelse(b >= 2^20, paste0(virg(b / 2^20, 1), "~MiB"), paste0(virg(b / 2^10, 0), "~KiB"))
put("nNMeioMin", kb(min(fi$nmeio)), "ficha-hosts.csv"); put("nNMeioMinHost", nome[fi$host[which.min(fi$nmeio)]], "ficha-hosts.csv")
put("nNMeioMax", kb(max(fi$nmeio)), "ficha-hosts.csv"); put("nNMeioMaxHost", nome[fi$host[which.max(fi$nmeio)]], "ficha-hosts.csv")
us <- function(x) ifelse(x >= 1000, paste0(virg(x / 1000, 2), "~ms"), paste0(virg(x, 0), "~$\\mu$s"))
gk <- rd("contraste-granularidade.csv") |> filter(memoria == "pinned", direcao == "H2D", bytes == 1024, k == 64)
for (q in c("Min", "Max")) {
  h <- fi$host[if (q == "Min") which.min(fi$alfa_us_por_chamada) else which.max(fi$alfa_us_por_chamada)]
  put(paste0("nKSesQuatro", q, "Host"), nome[h], "ficha-hosts.csv")
  put(paste0("nKSesQuatro", q, "Prev"), us(63 * fi$alfa_us_por_chamada[fi$host == h]), "ficha-hosts.csv")
  put(paste0("nKSesQuatro", q, "Med"), us(gk$dif_us[gk$host == h]), "contraste-granularidade.csv")
}
# Mesmo chip ou mesma GPU em sistemas diferentes (ficha.R): GTX 1080 Ti (Beagle, Saude); AD102 (Tupi4 RTX 4090, Grace2 L40S)
for (h in c("beagle", "saude", "cidia")) put(paste0("nVazaoFicha", nome[[h]]), virg(fi$vazao_256MiB_GBs[fi$host == h]), "ficha-hosts.csv")
for (h in c("tupi4", "grace2", "lunaris", "sirius")) put(paste0("nLatUmKiB", gsub("[0-9]", "", nome[[h]]), c(tupi4 = "Quatro", grace2 = "Dois", lunaris = "", sirius = "")[[h]]),
                                                    virg(fi$lat_1KiB_us[fi$host == h]), "ficha-hosts.csv")
fa <- fi |> filter(host %in% amd)
put("nLatUmKiBAMDMin", virg(min(fa$lat_1KiB_us), 0), "ficha-hosts.csv"); put("nLatUmKiBAMDMax", virg(max(fa$lat_1KiB_us), 0), "ficha-hosts.csv")
put("nAlfaAMDMin", virg(min(fa$alfa_us_por_chamada), 0), "ficha-hosts.csv"); put("nAlfaAMDMax", virg(max(fa$alfa_us_por_chamada), 0), "ficha-hosts.csv")
# NUMA: Grace2, pageable H2D 256 MiB com CPU local (campanha de afinidade; numa_diferencas.py)
nd <- rd("numa-diferencas.csv") |> filter(host == "grace2", memoria == "pageable", direcao == "H2D", bytes == 268435456, k == 1)
put("nNumaPagLocalHtwoDGraceDois", virg(nd$media_local_ms), "numa-diferencas.csv")

# Configuração média em 1 KiB (pinned, H2D, K = 1)
cu <- rd("configuracao-media.csv") |> filter(memoria == "pinned", direcao == "H2D", k == 1, bytes == 1024)
put("nCfgUmKiBMedia", virg(cu$media_dos_hosts), "configuracao-media.csv")
put("nCfgUmKiBMin", virg(cu$min), "configuracao-media.csv"); put("nCfgUmKiBMinHost", nome[cu$min_host], "configuracao-media.csv")
put("nCfgUmKiBMax", virg(cu$max), "configuracao-media.csv"); put("nCfgUmKiBMaxHost", nome[cu$max_host], "configuracao-media.csv")

# Aquecimento: sensibilidade sem a 1ª repetição (aquecimento.R)
put("nAqPosicoesIguais", int(sum(aq$rank_30 == aq$rank_sem_rep1)), "aquecimento-sensibilidade.csv")
put("nAqDentroIC", int(sum(aq$dentro_do_ic)), "aquecimento-sensibilidade.csv")
da <- rd("decisao-aquecimento.csv")
put("nAqTaxaRepUm", pct(da$taxa_extremas_rep1), "decisao-aquecimento.csv")
put("nAqTaxaOutras", pct(da$taxa_extremas_rep2_30_mediana), "decisao-aquecimento.csv")
put("nAqLiderIgual", da$lider_igual, "decisao-aquecimento.csv")
put("nAqMudancaMax", pct(max(abs(aq$mudanca_rel))), "aquecimento-sensibilidade.csv")

# Verificação dos jobs (analysis/verificar_campanha.py): campanha atual e, se dada, a anterior, para comparar
verif <- function(d, pre) {
  if (is.na(d) || !file.exists(file.path(d, "verificacao-jobs.csv"))) return(invisible())
  jb <- read_csv(file.path(d, "verificacao-jobs.csv"), show_col_types = FALSE)
  put(paste0(pre, "Jobs"), int(nrow(jb)), "verificacao-jobs.csv"); put(paste0(pre, "Reprovados"), int(sum(jb$reprovado)), "verificacao-jobs.csv")
  put(paste0(pre, "TaxaRejeicao"), pct(mean(jb$reprovado)), "verificacao-jobs.csv")
  put(paste0(pre, "PorRUm"), int(sum(jb$R1)), "verificacao-jobs.csv"); put(paste0(pre, "PorRDois"), int(sum(jb$R2)), "verificacao-jobs.csv")
  ph <- jb |> group_by(host) |> summarise(jobs = n(), rep = sum(reprovado), .groups = "drop") |> arrange(desc(rep / jobs), desc(rep))
  put(paste0(pre, "PorHost"), paste0(nome[ph$host], " ", ph$rep, " de ", ph$jobs, collapse = ", "), "verificacao-jobs.csv")
  zero <- ph$host[ph$rep == 0]
  put(paste0(pre, "SemReprovacao"), if (length(zero)) paste(nome[zero], collapse = ", ") else "nenhum host", "verificacao-jobs.csv")
  put(paste0(pre, "FracTendencia"), pct(mean(jb$frac_tendencia)), "verificacao-jobs.csv")
  put(paste0(pre, "FracDependencia"), pct(mean(jb$frac_dependencia)), "verificacao-jobs.csv")
  dt <- as.Date(substr(as.character(jb$inicio), 1, 10))
  put(paste0(pre, "Inicio"), format(min(dt), "%d/%m/%Y"), "verificacao-jobs.csv"); put(paste0(pre, "Fim"), format(max(dt), "%d/%m/%Y"), "verificacao-jobs.csv")
  fa <- file.path(d, "verificacao-amostras.csv.gz")
  if (file.exists(fa)) {   # contagens da coleta inteira (todos os jobs, aprovados ou não)
    am <- read_csv(fa, col_select = c(host, indice, repeticao, k), show_col_types = FALSE)
    put(paste0(pre, "Medicoes"), int(nrow(am)), "verificacao-amostras.csv.gz")
    put(paste0(pre, "Repeticoes"), int(nrow(distinct(am, host, indice, repeticao))), "verificacao-amostras.csv.gz")
    put(paste0(pre, "RepPorJob"), max(am$repeticao), "verificacao-amostras.csv.gz")
    put(paste0(pre, "CopiasMilhoes"), virg(sum(as.numeric(am$k)) / 1e6, 0), "verificacao-amostras.csv.gz")
  }
}
verif(if (length(a) >= 4) a[4] else NA, "nVer")
verif(if (length(a) >= 5) a[5] else NA, "nVerAnt")

# Material complementar (c1): números por host da campanha atual e tabela de precisão (antes, c1 tinha números
# digitados da campanha de 28/10; auditoria de 26/11)
hm <- c(beagle = "Beagle", draco3 = "DracoTres", blaise = "Blaise", cidia = "Cidia", hype5 = "HypeCinco", saude = "Saude",
        grace2 = "GraceDois", lunaris = "Lunaris", poti2 = "PotiDois", sirius = "Sirius", tupi4 = "TupiQuatro")
th <- read_csv(file.path(tab, "tabela-hosts.csv"), col_types = cols(.default = "c"))   # banda_ref "4,0": ler como texto
fc <- rd("ficha-hosts.csv") |> left_join(th |> select(host, gpu, pcie, banda_ref), by = "host") |>
  mutate(ref = as.numeric(sub(",", ".", trimws(banda_ref))), eta = vazao_256MiB_GBs / ref,
         cls = gsub("[^A-Za-z0-9]", "", pcie),
         nmeio = (c0_us + alfa_us_por_chamada) * beta_GBs * 1e3)
pag <- rk |> filter(memoria == "pageable", direcao == "H2D", k == 1, bytes == 2^28) |>
  transmute(host, vazao_pag = 2^28 / (media * 1e-6) / 1e9)
fc <- fc |> left_join(pag, by = "host")
for (i in seq_len(nrow(fc))) {
  h <- hm[[fc$host[i]]]
  put(paste0("nVazaoFicha", h), virg(fc$vazao_256MiB_GBs[i]), "ficha-hosts.csv")
  put(paste0("nVazaoPag", h), virg(fc$vazao_pag[i]), "ranking-host-condicao.csv")
  put(paste0("nLatUmKiB", h), virg(fc$lat_1KiB_us[i]), "ficha-hosts.csv")
  put(paste0("nEta", h), pct(fc$eta[i], 0), "ficha-hosts.csv + tabela-hosts.csv")
  put(paste0("nAlfa", h), virg(fc$alfa_us_por_chamada[i]), "ficha-hosts.csv")
}
cl <- c(Gen4times16 = "GenQuatroXDezesseis", Gen3times16 = "GenTresXDezesseis", Gen2times16 = "GenDoisXDezesseis", Gen2times8 = "GenDoisXOito")
for (k in names(cl)) {
  x <- fc |> filter(cls == k, host != "cidia")       # Cidia: caso à parte, discutido no texto
  put(paste0("nVazaoClasse", cl[[k]], "Min"), virg(min(x$vazao_256MiB_GBs)), "ficha-hosts.csv + tabela-hosts.csv")
  put(paste0("nVazaoClasse", cl[[k]], "Max"), virg(max(x$vazao_256MiB_GBs)), "ficha-hosts.csv + tabela-hosts.csv")
}
e24 <- fc |> filter(grepl("^Gen[24]", cls))
put("nEtaGenDoisQuatroMin", pct(min(e24$eta), 0), "ficha-hosts.csv + tabela-hosts.csv")
put("nEtaGenDoisQuatroMax", pct(max(e24$eta), 0), "ficha-hosts.csv + tabela-hosts.csv")
put("nEtaMin", pct(min(fc$eta), 0), "ficha-hosts.csv + tabela-hosts.csv"); put("nEtaMax", pct(max(fc$eta), 0), "ficha-hosts.csv + tabela-hosts.csv")
put("nPagSaudeMenosCidia", virg(fc$vazao_pag[fc$host == "saude"] - fc$vazao_pag[fc$host == "cidia"]), "ranking-host-condicao.csv")
put("nVazaoSiriusMenosLunaris", virg(fc$vazao_256MiB_GBs[fc$host == "sirius"] - fc$vazao_256MiB_GBs[fc$host == "lunaris"], 2), "ficha-hosts.csv")
put("nVazaoGraceDoisMenosTupiQuatro", virg(fc$vazao_256MiB_GBs[fc$host == "grace2"] - fc$vazao_256MiB_GBs[fc$host == "tupi4"]), "ficha-hosts.csv")
put("nLatGraceDoisMenosTupiQuatro", virg(fc$lat_1KiB_us[fc$host == "grace2"] - fc$lat_1KiB_us[fc$host == "tupi4"]), "ficha-hosts.csv")
put("nLatTupiQuatroMenosPotiDois", virg(fc$lat_1KiB_us[fc$host == "tupi4"] - fc$lat_1KiB_us[fc$host == "poti2"], 2), "ficha-hosts.csv")
put("nAlfaAMDMinC", virg(min(fc$alfa_us_por_chamada[fc$host %in% c("lunaris", "sirius")])), "ficha-hosts.csv")
put("nAlfaAMDMaxC", virg(max(fc$alfa_us_por_chamada[fc$host %in% c("lunaris", "sirius")])), "ficha-hosts.csv")
if (exists("al")) {
  put("nAlocResiduoMax", pct(max(al$frac_residuo), 3), "modelo-alocacao-variacao.csv")
  put("nAlocKLunaris", pct(al$frac_K[al$host == "lunaris"], 0), "modelo-alocacao-variacao.csv")
  put("nAlocKSirius", pct(al$frac_K[al$host == "sirius"], 0), "modelo-alocacao-variacao.csv")
  put("nAlocBKMinHost", nome[[al$host[which.min(al$frac_BK)]]], "modelo-alocacao-variacao.csv")
  put("nAlocBKMaxHost", nome[[al$host[which.max(al$frac_BK)]]], "modelo-alocacao-variacao.csv")
}
# Campanha de 28/10 e campanhas complementares (entrega-e3/R/complementares.R), por diferença
if (file.exists(file.path(tab, "complementares-valores.csv"))) {
  cv <- read_csv(file.path(tab, "complementares-valores.csv"), col_types = cols(.default = "c"))
  for (i in seq_len(nrow(cv))) put(cv$macro[i], cv$valor[i], cv$origem[i])
}
# O modelo do experimento (entrega-e3/R/modelo_final.R; Aula 25, 30/11)
if (file.exists(file.path(tab, "modelo-final-valores.csv"))) {
  mf <- read_csv(file.path(tab, "modelo-final-valores.csv"), col_types = cols(.default = "c"))
  for (i in seq_len(nrow(mf))) put(mf$macro[i], mf$valor[i], mf$origem[i])
}
# Projeto experimental da campanha final (entrega-e3/R/projeto.R) e relógio do benchmark (entrega-e3/R/relogio.R)
for (fv in c("projeto-valores.csv", "relogio-valores.csv", "sensibilidade-valores.csv", "modelo-validacao-valores.csv", "modelo-v5-valores.csv")) if (file.exists(file.path(tab, fv))) {
  pv <- read_csv(file.path(tab, fv), col_types = cols(.default = "c"))
  for (i in seq_len(nrow(pv))) put(pv$macro[i], pv$valor[i], pv$origem[i])
}
# Sementes repetidas entre hosts nas campanhas (scripts/sementes_repetidas.py; achado R-018)
if (file.exists(file.path(tab, "sementes-repetidas.csv"))) {
  sr <- rd("sementes-repetidas.csv"); sx <- function(cp, col) as.character(sr[[col]][sr$campanha == cp])
  put("nSemFormalRep", sx("formal-20261028", "sementes_repetidas"), "sementes-repetidas.csv")
  put("nSemFormalJobs", sx("formal-20261028", "jobs_envolvidos"), "sementes-repetidas.csv")
  put("nSemFormalDoisRep", sx("formal2-20261121", "sementes_repetidas"), "sementes-repetidas.csv")
  put("nSemFormalDoisJobs", sx("formal2-20261121", "jobs_envolvidos"), "sementes-repetidas.csv")
  put("nSemCampTresRep", sx(campanha, "sementes_repetidas"), "sementes-repetidas.csv")
}
# Teste do limiar do pedaço (plano workflow/limiar-pedaco-20261126.md; analysis/limiar_pedaco.R), se já analisado
fl <- "manuscript/etapa3-campanha3/limiar-pedaco-20261126/limiar-P1.csv"
if (file.exists(fl)) {
  l1 <- read_csv(fl, show_col_types = FALSE)
  ok <- l1 |> filter(P1)
  put("nLimiarPUmN", nrow(ok), "limiar-P1.csv"); put("nLimiarPUmTotal", nrow(l1), "limiar-P1.csv")
  put("nLimiarPUmLista", if (nrow(ok)) paste0(nome[ok$host], " (de ", ok$maior_de / 1024, " a ", ok$maior_para / 1024, "~KiB, ",
                                              virg(ok$maior_us, 2), "~$\\mu$s)", collapse = "; ") else "nenhum host", "limiar-P1.csv")
  no <- l1 |> filter(!P1)
  put("nLimiarPUmOutros", if (nrow(no)) paste0(nome[no$host], ifelse(no$dentro_16_32,
        paste0(" com o maior salto de ", no$maior_de / 1024, " a ", no$maior_para / 1024, "~KiB, sem diferença detectada"),
        paste0(" com o maior salto fora da faixa, de ", no$maior_de / 1024, " a ", no$maior_para / 1024, "~KiB")), collapse = "; ") else "", "limiar-P1.csv")
  f2 <- sub("P1", "P2", fl)
  if (file.exists(f2)) {
    l2 <- read_csv(f2, show_col_types = FALSE, col_types = cols(sdma = "c")) |> filter(J >= 5, direcao == "H2D")
    hs <- unique(l2$host); sv <- function(x) ifelse(x < 0, paste0("$-$", virg(-x)), virg(x))
    put("nLimiarPDoisLista", paste0(sapply(hs, function(h) { a <- l2 |> filter(host == h)
      a1 <- a[a$sdma == "1", ]; a0 <- a[a$sdma == "0", ]
      paste0(nome[[h]], ", CPU$\\rightarrow$GPU: de ", sv(a1$m), "~$\\mu$s com o motor ligado para ", sv(a0$m),
             "~$\\mu$s desligado, IC95% de ", sv(a0$inf), " a ", sv(a0$sup)) }), collapse = "; "), "limiar-P2.csv")
  }
}
# Dois picos (entrega-e3/R/picos.R; feedback da E2 sobre distribuições bimodais)
if (file.exists(file.path(tab, "picos-condicoes.csv"))) {
  pc <- rd("picos-condicoes.csv"); dp <- pc |> filter(dois_picos)
  cnt <- function(e) sum(dp$explicacao == e)
  put("nPicosTotal", nrow(dp), "picos-condicoes.csv"); put("nPicosCondicoes", nrow(pc), "picos-condicoes.csv")
  put("nPicosAnterior", cnt("condição anterior"), "picos-condicoes.csv")
  put("nPicosEntreJobs", cnt("entre jobs"), "picos-condicoes.csv")
  put("nPicosDeriva", cnt("deriva ao longo do job"), "picos-condicoes.csv")
  put("nPicosSem", cnt("dentro do job, sem associação detectada"), "picos-condicoes.csv")
  put("nPicosSemHypeCinco", sum(dp$explicacao == "dentro do job, sem associação detectada" & dp$host == "hype5"), "picos-condicoes.csv")
  put("nPicosPageable", sum(dp$memoria == "pageable"), "picos-condicoes.csv")
  ex <- rd("picos-exemplos.csv")
  e1 <- ex |> filter(exemplo == "P1")
  if (nrow(e1)) {
    put("nPicosExUmHost", nome[[e1$host]], "picos-exemplos.csv")
    put("nPicosExUmCond", paste0(ifelse(e1$bytes >= 2^20, paste0(e1$bytes / 2^20, "~MiB"), paste0(e1$bytes / 2^10, "~KiB")), ", ", e1$memoria, ", ",
                                   ifelse(e1$direcao == "H2D", "CPU$\\rightarrow$GPU", "GPU$\\rightarrow$CPU"), ", K = ", e1$k), "picos-exemplos.csv")
    put("nPicosExUmDif", virg(abs(e1$dif_anterior_grande_us)), "picos-exemplos.csv")
    put("nPicosExUmSinal", ifelse(e1$dif_anterior_grande_us < 0, "mais rápida", "mais lenta"), "picos-exemplos.csv")
    put("nPicosExUmMediana", virg(e1$mediana_us), "picos-exemplos.csv")
  }
  e2 <- ex |> filter(exemplo == "P2")
  if (nrow(e2)) { put("nPicosExDoisHost", nome[[e2$host]], "picos-exemplos.csv"); put("nPicosExDoisEntre", pct(e2$frac_entre_jobs, 0), "picos-exemplos.csv") }
}
# Tabela de precisão por host (campanha atual), na ordem do enlace
ordem <- intersect(hw$host, prec$host)
pt <- prec |> left_join(th |> select(host, gpu), by = "host") |> mutate(host = factor(host, ordem)) |> arrange(host)
tl <- c("% Gerado por entrega-e3/R/numeros.R a partir de precisao-por-host.csv. Não editar à mão.",
        "\\begin{tabular}{llrrr}", "\\toprule",
        "Host & GPU & J aprovados & Na meta (de 160) & Maior $h$ (\\%) \\\\", "\\midrule",
        sprintf("%s & %s & %d & %d & %s \\\\", nome[as.character(pt$host)], pt$gpu, pt$J_aprovados, pt$na_meta, virg(100 * pt$pior_precisao, 2)),
        "\\midrule", sprintf("Total & & %s & %s & \\\\", int(sum(pt$J_aprovados)), int(sum(pt$na_meta))), "\\bottomrule", "\\end{tabular}")
writeLines(tl, file.path(tab, "precisao-hosts.tex"))

# Base
put("nCampanha", gsub("_", "\\\\_", campanha), "argumento")
put("nJobsAprovados", int(sum(prec$J_aprovados)), "precisao-por-host.csv")
put("nJMin", min(prec$J_aprovados), "precisao-por-host.csv"); put("nJMax", max(prec$J_aprovados), "precisao-por-host.csv")

stopifnot(!any(grepl("[^A-Za-z]", names(N))))   # nome de macro LaTeX: só letras
esc <- function(x) gsub("%", "\\\\%", as.character(x))
linhas <- c("% Gerado por entrega-e3/R/numeros.R a partir de entrega-e3/tabelas/. Não editar à mão.",
            sprintf("\\providecommand{\\%s}{}\\renewcommand{\\%s}{%s}", names(N), names(N), vapply(N, esc, "")))
writeLines(linhas, file.path(tab, "numeros.tex"))
write_csv(tibble(macro = names(N), valor = unlist(lapply(N, as.character)), origem = unlist(orig)), file.path(tab, "numeros.csv"))
cat(sprintf("NUMEROS_OK %d macros\n", length(N)))
