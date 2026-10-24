a<-commandArgs(TRUE); stopifnot(length(a)==2)
idx<-read.csv(a[1],stringsAsFactors=FALSE); out<-a[2]
stopifnot(nrow(idx)==6,all(table(idx$node)==3))
dir.create(out,recursive=TRUE,showWarnings=FALSE)
d<-do.call(rbind,lapply(seq_len(nrow(idx)),function(i) {
 z<-read.csv(file.path(dirname(normalizePath(a[1])),idx$campaign[i],'transfer.csv'))
 z$node<-idx$node[i]; z$block<-idx$block[i]; z
}))
stopifnot(nrow(d)==28800)
write.csv(d,file.path(out,'measurements.csv'),row.names=FALSE)
j<-aggregate(GBps~node+block+bytes+host_memory+direction+k,d,mean)
write.csv(j,file.path(out,'job-means.csv'),row.names=FALSE)
groups<-split(j,interaction(j$node,j$bytes,j$host_memory,j$direction,j$k,drop=TRUE))
s<-do.call(rbind,lapply(groups,function(z) {
 stopifnot(nrow(z)==3)
 cv<-sd(z$GBps)/mean(z$GBps); n<-6L
 # Planning target 5%, variance inflation 20%; fixed before formal collection.
 while(qt(.975,n-1)*sqrt(1.2)*cv/sqrt(n)>.05 && n<10000L) n<-n+1L
 cbind(z[1,c('node','bytes','host_memory','direction','k')],jobs=3,
 mean_GBps=mean(z$GBps),cv=cv,relative_halfwidth=qt(.975,2)*cv/sqrt(3),planned_jobs=n)
}))
write.csv(s,file.path(out,'precision-and-design.csv'),row.names=FALSE)
within<-split(d,interaction(d$node,d$block,d$bytes,d$host_memory,d$direction,d$k,drop=TRUE))
temporal<-do.call(rbind,lapply(within,function(z) {
 z<-z[order(z$repetition),]; x<-z$elapsed_ms
 cbind(z[1,c('node','block','bytes','host_memory','direction','k')],
 lag1=if(sd(x)>0) cor(x[-length(x)],x[-1]) else NA_real_,
 late_early_ratio=median(tail(x,15))/median(head(x,15)))
}))
write.csv(temporal,file.path(out,'temporal-diagnostics.csv'),row.names=FALSE)
pdf(file.path(out,'histograms-and-sequence.pdf'),width=11,height=8)
for(node in unique(s$node)) for(m in c('pageable','pinned')) for(direction in c('H2D','D2H')) {
 z<-s[s$node==node & s$host_memory==m & s$direction==direction,]
 worst<-z[which.max(z$cv),]
 v<-d[d$node==node & d$host_memory==m & d$direction==direction & d$bytes==worst$bytes & d$k==worst$k,]
 par(mfrow=c(3,2),mar=c(4,4,3,1))
 for(b in 1:3) {
  w<-v[v$block==b,]; w<-w[order(w$repetition),]
  label<-paste(node,m,direction,'B',worst$bytes,'K',worst$k,'job',b)
  hist(w$elapsed_ms,breaks='FD',xlab='Latência até conclusão (ms)',main=label)
  plot(w$repetition,w$elapsed_ms,type='b',xlab='Repetição',ylab='Latência (ms)',main=label)
 }
}
dev.off()
pdf(file.path(out,'bandwidth-between-jobs.pdf'),width=11,height=8)
for(node in unique(s$node)) {
 par(mfrow=c(2,2),mar=c(4,4,3,1))
 for(m in c('pageable','pinned')) for(direction in c('H2D','D2H')) {
  z<-s[s$node==node & s$host_memory==m & s$direction==direction,]
  plot(range(z$bytes),range(c(0,z$mean_GBps)),log='x',type='n',xlab='Bytes (log)',ylab='GB/s efetivos até conclusão',main=paste(node,m,direction))
  for(i in seq_along(sort(unique(z$k)))) { k<-sort(unique(z$k))[i]; v<-z[z$k==k,]; v<-v[order(v$bytes),]; lines(v$bytes,v$mean_GBps,col=i,type='b',pch=i) }
  legend('topleft',legend=paste('K',sort(unique(z$k))),col=1:4,lty=1,pch=1:4,bty='n',cex=.8)
 }
}
dev.off()
capture.output(sessionInfo(),file=file.path(out,'R-session.txt'))
lines<-c('# Revisão do piloto ampliado e desenho formal','',
 'Protocolo completion-sync-v2: 160 condições, 30 repetições/condição, warmup 5; três jobs por nó, 28.800 observações. Campanhas sem trace. Jobs são unidades de réplica; 90 observações por condição não são 90 jobs.',
 'Planejamento: alvo exploratório de semilargura relativa de 5% para IC individual de média entre jobs. Estimativa de CV com três jobs, inflação de variância de 20%; menor J >= 6 usando quantil t de J-1. Não garante precisão nem independência. IC não simultâneos, sem afirmação causal entre fabricantes.',
 'Decisão de N dentro do job: fixar 30 repetições por condição, com cinco warmups, em cada job formal. Separar da decisão de J entre jobs. Não misturar pilotos e dados formais nem interromper por significância. Investigar sequência/autocorrelação antes da interpretação.', '')
for(node in unique(s$node)) {
 z<-s[s$node==node,]; J<-max(z$planned_jobs)
 t<-temporal[temporal$node==node,]
 lines<-c(lines,sprintf('%s: %d/160 condições excedem 5%% no piloto; CV máximo %.3f; planejamento J=%d jobs formais, N=30 dentro de cada job. Total previsto: %d observações.',node,sum(z$relative_halfwidth>.05),max(z$cv),J,J*160*30),
 sprintf('Diagnóstico %s: %d/480 séries com |lag1|>0,5; %d/480 com mudança de mediana maior que 10%% entre metades. Indicadores exploratórios, não testes ou causas identificadas; não remover valores automaticamente.',node,sum(abs(t$lag1)>.5,na.rm=TRUE),sum(abs(t$late_early_ratio-1)>.1)))
}
writeLines(lines,file.path(out,'REVISAO.md')); cat(paste(lines,collapse='\n'),'\n')
