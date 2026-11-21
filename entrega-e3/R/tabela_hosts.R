# Tabelas do ambiente para o relatório e os slides (anotação da aula de 18/11: "tabela comparando hw, lanes,
# gerações, fatores controlados e observados, em ordem crescente do pior hw para o melhor").
# T1: os 11 hosts, do pior para o melhor enlace PCIe (mesma ordem de todos os gráficos).
# T2: fatores controlados, observados e não controlados (iguais para todos os hosts).
# Uso: Rscript entrega-e3/R/tabela_hosts.R <hardware.csv> <saida-tabelas>   (depois de sumarios.R)
suppressMessages({library(readr); library(dplyr)})
a <- commandArgs(trailingOnly = TRUE); hw <- read_csv(a[1], show_col_types = FALSE); out <- a[2]
rk <- read_csv(file.path(out, "ranking-host-condicao.csv"), show_col_types = FALSE)
prec <- read_csv(file.path(out, "precisao-por-host.csv"), show_col_types = FALSE)
lid <- rk |> filter(rank == 1) |> count(host, name = "mais_rapido")
t1 <- hw |> transmute(host, gpu, cpu = sprintf("%s (%d$\\times$%d)", cpu, sockets, nucleos_por_socket), runtime,
                      pcie = sprintf("Gen%d $\\times$%d", gen, lanes), banda_ref = format(round(link_reference_GBps, 1), decimal.mark = ",", nsmall = 1)) |>
  left_join(prec |> select(host, J_aprovados), by = "host") |>
  left_join(lid, by = "host") |> mutate(mais_rapido = coalesce(mais_rapido, 0L))
write_csv(t1, file.path(out, "tabela-hosts.csv"))
cab <- c("Host", "GPU", "CPU (soquetes$\\times$núcleos)", "Runtime", "PCIe negociado",
         "Banda ref. (GB/s)", "Jobs (J)", "1º lugar em (de 160)")
lin <- apply(t1, 1, function(l) paste(trimws(l), collapse = " & "))
writeLines(c("% Gerado por entrega-e3/R/tabela_hosts.R. Ordem: do pior para o melhor enlace PCIe (a mesma dos gráficos).",
             "\\begin{tabular}{llllrrrr}", "\\toprule", paste(cab, collapse = " & "), "\\\\ \\midrule",
             paste0(lin, " \\\\"), "\\bottomrule", "\\end{tabular}"), file.path(out, "tabela-hosts.tex"))
# T2: texto dos fatores, fiel às colunas controlled/observed/not_controlled do CSV de hardware.
t2 <- tibble(
  tipo = c("Controlados (fixados pelo projeto)", "Observados (registrados, não controlados)", "Não controlados"),
  fatores = c("Tamanho total B, memória M (pinned/pageable), direção D, número de chamadas K; janela de medição; aquecimento; semente e ordem aleatória; política de CPU; nó exclusivo pedido ao Slurm",
              "CPU, GPU, barramento, runtime, kernel, topologia e enlace PCIe, lidos antes e depois de cada job (sem monitoramento contínuo)",
              "Driver, kernel, firmware, serviços do nó, frequência e temperatura durante cada cópia"))
write_csv(t2, file.path(out, "tabela-fatores.csv"))
writeLines(c("% Gerado por entrega-e3/R/tabela_hosts.R a partir das colunas controlled/observed/not_controlled.",
             "\\begin{tabular}{lp{0.65\\linewidth}}", "\\toprule", "Fatores & \\\\ \\midrule",
             paste0(t2$tipo, " & ", t2$fatores, " \\\\"), "\\bottomrule", "\\end{tabular}"), file.path(out, "tabela-fatores.tex"))
print(t1, width = 200)
