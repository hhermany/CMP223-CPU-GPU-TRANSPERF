# Executar somente sobre campanha validada por validar_campanha.py.
library(readr)
library(dplyr)
library(ggplot2)
args <- commandArgs(trailingOnly = TRUE)
stopifnot(length(args) == 2)
campaign <- normalizePath(args[1], mustWork = TRUE)
out <- args[2]
dir.create(out, recursive = TRUE, showWarnings = FALSE)
d <- read_csv(file.path(campaign, "transfer.csv"), show_col_types = FALSE)
stopifnot(nrow(d) > 0, all(is.finite(d$GBps)), all(d$GBps > 0),
          all(is.finite(d$elapsed_ms)), all(d$elapsed_ms > 0))
d <- d |> mutate(condition = interaction(bytes, direction, host_memory, k, drop = TRUE))
s <- d |> group_by(bytes, direction, host_memory, k) |>
  summarise(n = n(), mean_GBps = mean(GBps), sd_GBps = sd(GBps),
            median_GBps = median(GBps), IQR_GBps = IQR(GBps),
            mean_elapsed_ms = mean(elapsed_ms), median_elapsed_ms = median(elapsed_ms),
            measured_window_GBps = sum(bytes)/(sum(elapsed_ms)*1e6), .groups = "drop")
stopifnot(all(s$n >= 2))
s <- s |> mutate(halfwidth = qt(.975, n - 1) * sd_GBps / sqrt(n),
                 relative_halfwidth = halfwidth / mean_GBps,
                 # Projeção preliminar: requer revisão de dependência temporal.
                 n_projection = pmax(2, ceiling((qt(.975, n - 1) *
                                      sd_GBps / (.05 * mean_GBps))^2 * 1.2)))
write_csv(s, file.path(out, "summary.csv"))
write_csv(d |> select(repetition, condition_order, bytes, direction, host_memory, k,
                     elapsed_ms, GBps), file.path(out, "figure-data.csv"))
palette <- c('#0072B2','#D55E00','#009E73','#CC79A7')
ticks <- sort(unique(d$bytes))
byte_labels <- function(x) vapply(x,function(v){
  unit<-if(v>=2^20)'MiB' else 'KiB'; divisor<-if(v>=2^20)2^20 else 2^10
  paste(format(v/divisor,trim=TRUE,scientific=FALSE,digits=6),unit)
},character(1))
axis_bytes <- function() scale_x_log10(breaks=ticks,labels=byte_labels,
  minor_breaks=2*ticks[2*ticks<max(ticks)],expand=expansion(mult=c(.02,.04)))
figure_caption <- paste0('Campanha: ',basename(campaign),' | completion-sync-v2 | 1 job; n=',
  paste(sort(unique(s$n)),collapse=','),' por condição.\nMédia de B/T; IC95% t intrajob condicionado à independência; não é IC entre jobs.')
figure_theme <- function() theme_bw(base_size=10) + theme(legend.position='bottom',
  panel.grid.minor=element_line(colour='grey94'),panel.grid.major=element_line(colour='grey88'),
  axis.text.x=element_text(angle=40,hjust=1),plot.caption=element_text(hjust=0,size=7))
p <- ggplot(s, aes(bytes, mean_GBps, colour = factor(k), shape=factor(k), group = factor(k))) +
  geom_line(linewidth=.45,alpha=.8) +
  geom_errorbar(aes(ymin = mean_GBps - halfwidth, ymax = mean_GBps + halfwidth), width = 0.08, orientation = "x",alpha=.65) +
  geom_point(size=1.8) + scale_colour_manual(values=palette) + scale_shape_manual(values=c(16,17,15,18)) +
  axis_bytes() + facet_grid(direction ~ host_memory) + figure_theme() +
  labs(x = "Total B por operação (escala log10)", y = "Banda efetiva até conclusão (GB/s)",
       colour = "Número de chamadas K",shape="Número de chamadas K", caption = figure_caption)
ggsave(file.path(out, "bandwidth.pdf"), p, width = 10, height = 6)
ggsave(file.path(out, "bandwidth.png"), p, width = 10, height = 6,dpi=150)
latency <- ggplot(s,aes(bytes,median_elapsed_ms,colour=factor(k),shape=factor(k),group=factor(k))) +
  geom_line(linewidth=.45) + geom_point(size=1.8) + axis_bytes() + scale_y_log10() +
  scale_colour_manual(values=palette) + scale_shape_manual(values=c(16,17,15,18)) +
  facet_grid(direction~host_memory) + figure_theme() +
  labs(x='Total B por operação (escala log10)',y='Mediana da latência até conclusão (ms; log10)',
       colour='Número de chamadas K',shape='Número de chamadas K',
       caption=paste('Campanha:',basename(campaign),'| completion-sync-v2; mesma medição B,T da banda, sem evidência independente.'))
ggsave(file.path(out,'latency.pdf'),latency,width=10,height=6)
ggsave(file.path(out,'latency.png'),latency,width=10,height=6,dpi=150)
# Histogramas por condição, sem misturar fatores. Páginas pequenas para legibilidade.
pdf(file.path(out, "histograms.pdf"), width = 10, height = 7)
for (b in sort(unique(d$bytes))) {
  print(ggplot(filter(d, bytes == b), aes(GBps)) +
          geom_histogram(bins = 8) + facet_wrap(vars(direction, host_memory, k), scales = "free", ncol = 4) +
          theme_bw() + theme(axis.text.x = element_text(angle = 45, hjust = 1, size = 7)) + labs(title = paste("Total B =", b, "bytes"),
                           x = "Banda efetiva (GB/s)", y = "Contagem",
                           caption=paste('Campanha:',basename(campaign),'| Diagnóstico: escalas livres; 8 classes, examinar sensibilidade e ECDF.')))
}
dev.off()
pdf(file.path(out, "sequence.pdf"), width = 10, height = 7)
for (b in sort(unique(d$bytes))) {
  print(ggplot(filter(d, bytes == b), aes(repetition, GBps, colour = host_memory)) +
          geom_line() + geom_point() + facet_wrap(vars(direction, k), scales = "free_y", ncol = 4) +
          theme_bw() + labs(title = paste("Ordem temporal por condição; B =", b),
                           x = "Repetição", y = "Banda efetiva (GB/s)",
                           colour='Memória do host',caption=paste('Campanha:',basename(campaign),'| Escalas livres: comparar padrões, não alturas entre painéis.')))
}
dev.off()
pdf(file.path(out,'ecdf.pdf'),width=10,height=7)
for(b in sort(unique(d$bytes)))print(ggplot(filter(d,bytes==b),aes(elapsed_ms,colour=host_memory,linetype=host_memory)) +
  stat_ecdf() + facet_wrap(vars(direction,k),scales='free_x',ncol=4) + theme_bw() +
  scale_colour_manual(values=palette[1:2]) +
  labs(title=paste('Distribuição acumulada; B =',b,'bytes'),x='Latência (ms)',y='Fração acumulada',
       colour='Memória do host',linetype='Memória do host',caption=paste('Campanha:',basename(campaign),'| ECDF dispensa classes de histograma; escalas X livres.')))
dev.off()
capture.output(sessionInfo(), file = file.path(out, "R-session.txt"))
writeLines(c(paste("campaign", campaign), paste("csv_md5", tools::md5sum(file.path(campaign, "transfer.csv"))),
             "Não decidir N automaticamente: conferir sequência, histogramas e dependência."),
           file.path(out, "provenance.txt"))
