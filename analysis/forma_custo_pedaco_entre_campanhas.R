# O perfil do custo por chamada pelo tamanho do pedaço se repete entre campanhas independentes?
# Se sim, os resíduos com forma do modelo de 3 parâmetros vêm de um comportamento do sistema, e não de erro de medida.
# Uso: Rscript analysis/forma_custo_pedaco_entre_campanhas.R <contraste-granularidade campanha A> <idem campanha B> <saída.csv>
# A: campanha de 28/10 (commit 4c4246f/9469387); B: campanha 3. Pinned; acréscimo por chamada = [t(K) - t(1)]/(K - 1).
suppressMessages({library(readr);library(dplyr);library(tidyr)})
f <- function(p, nome) read_csv(p, show_col_types=FALSE) |> filter(memoria=="pinned") |>
  mutate(pedaco=bytes/k, pc=dif_us/(k-1), se=(ic_sup-ic_inf)/2/1.96/(k-1)) |> select(host,direcao,bytes,k,pedaco,pc,se) |> rename_with(~paste0(.x,"_",nome), c(pc,se))
arg <- commandArgs(trailingOnly=TRUE); a <- f(arg[1],"c1"); b <- f(arg[2],"c3")
m <- inner_join(a,b,by=c("host","direcao","bytes","k","pedaco")) |> mutate(dif=pc_c3-pc_c1, z=dif/sqrt(se_c1^2+se_c3^2))
# forma: correlação entre campanhas do perfil por pedaço (centrado no valor de pedaço pequeno), por host e direção
r <- m |> group_by(host,direcao) |> mutate(rel_c1 = pc_c1 - mean(pc_c1[pedaco<=1024]), rel_c3 = pc_c3 - mean(pc_c3[pedaco<=1024])) |>
  summarise(n=n(), cor_forma=cor(rel_c1,rel_c3), dif_mediana_us=median(dif), dif_abs_max=max(abs(dif)),
            sobe_c1 = mean(pc_c1[pedaco>=262144]) - mean(pc_c1[pedaco<=1024]), sobe_c3 = mean(pc_c3[pedaco>=262144]) - mean(pc_c3[pedaco<=1024]), .groups="drop")
print(as.data.frame(r |> mutate(across(where(is.numeric), ~round(.x,2)))))
cat("correlação global dos acréscimos por chamada entre campanhas:", round(cor(m$pc_c1,m$pc_c3),4), "\n")
write_csv(r, arg[3]); cat("FORMA_OK\n")
