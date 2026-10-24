a <- commandArgs(TRUE); stopifnot(length(a)==2)
index <- read.csv(a[1],stringsAsFactors=FALSE); out <- a[2]
index$campaign <- file.path(dirname(normalizePath(a[1])),index$campaign)
dir.create(out,recursive=TRUE,showWarnings=FALSE)
stopifnot(nrow(index)==16,all(table(index$node,index$traced)==4))
measurements <- do.call(rbind,lapply(seq_len(nrow(index)),function(i) {
 z<-read.csv(file.path(index$campaign[i],'transfer.csv')); z$node<-index$node[i]; z$pair<-index$pair[i]; z$traced<-index$traced[i]; z$run<-index$run[i]; z
}))
write.csv(measurements,file.path(out,'measurements.csv'),row.names=FALSE)
keys<-c('node','pair','bytes','host_memory','direction','k','traced')
jobs<-aggregate(elapsed_ms~node+pair+bytes+host_memory+direction+k+traced,measurements,median)
names(jobs)[ncol(jobs)]<-'median_ms'
on<-jobs[jobs$traced,]; off<-jobs[!jobs$traced,]
paired<-merge(on,off,by=keys[1:6],suffixes=c('_on','_off'))
stopifnot(nrow(paired)==256)
paired$log_ratio<-log(paired$median_ms_on/paired$median_ms_off)
paired$overhead_percent<-100*expm1(paired$log_ratio)
write.csv(paired,file.path(out,'paired-effects.csv'),row.names=FALSE)
groups<-split(paired,interaction(paired$node,paired$bytes,paired$host_memory,paired$direction,paired$k,drop=TRUE))
effects<-do.call(rbind,lapply(groups,function(z) {
 x<-z$log_ratio; n<-length(x); stopifnot(n==4)
 hw<-qt(.975,n-1)*sd(x)/sqrt(n)
 cbind(z[1,keys[c(1,3:6)]],pairs=n,effect_pct=100*expm1(mean(x)),low_pct=100*expm1(mean(x)-hw),high_pct=100*expm1(mean(x)+hw))
}))
write.csv(effects,file.path(out,'trace-effects.csv'),row.names=FALSE)
pdf(file.path(out,'trace-effects.pdf'),width=11,height=8)
for(node in unique(effects$node)) for(b in unique(effects$bytes)) {
 par(mfrow=c(2,2),mar=c(4,4,3,1))
 for(m in c('pageable','pinned')) for(direction in c('H2D','D2H')) {
  z<-effects[effects$node==node & effects$bytes==b & effects$host_memory==m & effects$direction==direction,]; z<-z[order(z$k),]
  plot(z$k,z$effect_pct,log='x',type='b',ylim=range(c(0,z$low_pct,z$high_pct)),xlab='K (log)',ylab='Variação de latência (%)',main=paste(node,b,m,direction))
  abline(h=0,lty=2,col='grey'); arrows(z$k,z$low_pct,z$k,z$high_pct,angle=90,code=3,length=.03)
 }
}
dev.off()
# Cada job é uma unidade de réplica; não tratar 60 linhas como 60 jobs.
u<-measurements[!measurements$traced,]
jobmeans<-aggregate(GBps~node+pair+bytes+host_memory+direction+k,u,mean)
g<-split(jobmeans,interaction(jobmeans$node,jobmeans$bytes,jobmeans$host_memory,jobmeans$direction,jobmeans$k,drop=TRUE))
nreview<-do.call(rbind,lapply(g,function(z) {
 hw<-qt(.975,3)*sd(z$GBps)/sqrt(4)
 cbind(z[1,c('node','bytes','host_memory','direction','k')],jobs=4,mean_GBps=mean(z$GBps),relative_halfwidth=hw/mean(z$GBps),projected_jobs=max(4,ceiling(1.2*(qt(.975,3)*sd(z$GBps)/(.05*mean(z$GBps)))^2)))
}))
write.csv(nreview,file.path(out,'between-job-precision.csv'),row.names=FALSE)
capture.output(sessionInfo(),file=file.path(out,'R-session.txt'))
lines<-c('# Revisão do rastreamento e de N','',
 'Protocolo v2: sincronização anterior excluída da janela; K cópias e espera final incluídas. Métrica: latência observada no host até conclusão, incluindo overhead da espera.',
 'Quatro pares por plataforma, 30 repetições por condição/job, warmup 5, B=1024 e 1048576, M=pageable/pinned, D=H2D/D2H, K=1/4/16/64. Mesma seed dentro do par; ordem off/on sorteada por par com seed registrada.',
 'Efeito: razão de medianas dentro de cada par; média no log e IC t exploratório com quatro pares. Poucos pares: incerteza e dependência de estado da máquina limitam inferência. Não misturar trace com campanha principal.',
 'Não inferir causalidade entre fabricantes. Repetições dentro de job não substituem replicações entre jobs. Projeções de jobs usam estimativa instável com apenas quatro jobs; não fixam N formal.',
 'Trace agregado em buffer pré-alocado: descarga de todos os eventos depois da bateria; sem I/O de trace entre condições; perda da granularidade por subcópia explicitada.',
 'Decisão: rejeitar N=10 universal e não usar pilotos antigos para banda de transferência completa. Fazer piloto ampliado no desenho completo e revisar variação entre jobs antes de congelar N formal. Não usar parada opcional para atingir significância.','')
for(node in unique(effects$node)) {
 e<-effects[effects$node==node,]; n<-nreview[nreview$node==node,]
 lines<-c(lines,sprintf('%s: efeito do trace de %.2f%% a %.2f%%; %d/%d condições com IC acima de zero; precisão entre jobs: %d/%d condições excedem 5%%.',node,min(e$effect_pct),max(e$effect_pct),sum(e$low_pct>0),nrow(e),sum(n$relative_halfwidth>.05),nrow(n)))
}
writeLines(lines,file.path(out,'REVISAO.md')); cat(paste(lines,collapse='\n'),'\n')
