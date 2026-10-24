# Sensibilidade exploratória; não modifica dados, não elimina extremos, não escolhe N/J.
a<-commandArgs(TRUE);stopifnot(length(a)==2);base<-normalizePath(a[1],mustWork=TRUE);out<-a[2];stopifnot(!dir.exists(out));dir.create(out,recursive=TRUE)
idx<-read.csv(file.path(base,'campaign-index.csv'),stringsAsFactors=FALSE)
j<-read.csv(file.path(base,'analysis/job-condition-summary.csv'),stringsAsFactors=FALSE)
# Different summaries answer different questions. Retain both, including disagreements.
p<-j[j$host_memory=='pinned',];q<-j[j$host_memory=='pageable',]
r<-merge(p,q,by=c('node','job','block','bytes','direction','k'),suffixes=c('_pinned','_pageable'))
r$ratio_mean_ms<-r$mean_ms_pinned/r$mean_ms_pageable;r$ratio_median_ms<-r$median_ms_pinned/r$median_ms_pageable
r$direction_disagreement<-(r$ratio_mean_ms<1)!=(r$ratio_median_ms<1)
write.csv(r,file.path(out,'memory-summary-sensitivity.csv'),row.names=FALSE)
j$relative_rate_summary_difference<-j$mean_rate_GBps/j$window_rate_GBps-1
write.csv(j,file.path(out,'rate-summary-sensitivity.csv'),row.names=FALSE)
summary<-do.call(rbind,lapply(unique(j$node),function(node){
 z<-j[j$node==node,];v<-r[r$node==node,]
 data.frame(node=node,job_condition_cells=nrow(z),paired_memory_cells=nrow(v),
  mean_median_memory_direction_disagreements=sum(v$direction_disagreement),
  median_relative_rate_difference=median(z$relative_rate_summary_difference),
  maximum_relative_rate_difference=max(z$relative_rate_summary_difference))
}))
write.csv(summary,file.path(out,'sensitivity-summary.csv'),row.names=FALSE)
counts<-list()
for(node in c('poti2','lunaris')) {
 rows<-idx[idx$node==node,];target_B<-if(node=='poti2')65536 else 268435456;target_K<-if(node=='poti2')1 else 4
 png(file.path(out,paste0(node,'-histogram-sensitivity.png')),width=2400,height=1800,res=180)
 par(mfrow=c(nrow(rows),4),mar=c(4.1,4.1,3.4,1),oma=c(3,0,2,0),mgp=c(2.6,.7,0))
 methods<-list(FD='FD',Sturges='Sturges',Scott='Scott',aprox10=10)
 all<-lapply(seq_len(nrow(rows)),function(i){d<-read.csv(file.path(base,rows$campaign[i],'transfer.csv'));d[d$bytes==target_B&d$k==target_K&d$host_memory=='pageable'&d$direction=='D2H','elapsed_ms']})
 xr<-range(unlist(all))
 for(i in seq_len(nrow(rows)))for(method in names(methods)){
  x<-all[[i]];h<-hist(x,breaks=methods[[method]],plot=FALSE);v<-h$counts
  peaks<-if(length(v)>=3)sum(v[2:(length(v)-1)]>head(v,-2)&v[2:(length(v)-1)]>tail(v,-2))else 0
  counts[[length(counts)+1]]<-data.frame(node=node,job=rows$run[i],method=method,n=length(x),actual_bins=length(v),strict_internal_bin_peaks=peaks,mean_ms=mean(x),median_ms=median(x))
  plot(h,freq=TRUE,xlim=xr,col='#9ECAE1',border='white',main=paste('Job',i,method,';',length(v),'classes'),xlab='Latência até conclusão (ms)',ylab='Contagem')
  abline(v=mean(x),col='#D55E00',lwd=1.5);abline(v=median(x),col='#0072B2',lty=2,lwd=1.5)
 }
 mtext(paste(node,'pageable D2H; B=',target_B,'bytes; K=',target_K,'; N=30/job'),side=3,outer=TRUE,cex=.9)
 mtext('Laranja contínuo: média; azul tracejado: mediana. Picos de barras não são prova de modos populacionais. Escala Y pode variar.',side=1,outer=TRUE,line=.7,cex=.8)
 dev.off()
}
write.csv(do.call(rbind,counts),file.path(out,'histogram-bin-sensitivity.csv'),row.names=FALSE)
capture.output(sessionInfo(),file=file.path(out,'R-session.txt'))
lines<-c('# Sensibilidade dos pilotos','',
 'São os seis jobs anteriormente validados, não novas coletas. Sem remoção de extremos, normalização corretiva ou seleção de uma modalidade rápida.','',
 '| Nó | Células job/condição | Pares pinned/pageable | Discordâncias de direção média versus mediana | Diferença mediana entre resumos de taxa | Diferença máxima |',
 '|---|---:|---:|---:|---:|---:|')
for(i in seq_len(nrow(summary))){z<-summary[i,];lines<-c(lines,sprintf('| %s | %d | %d | %d | %.4f%% | %.4f%% |',z$node,z$job_condition_cells,z$paired_memory_cells,z$mean_median_memory_direction_disagreements,100*z$median_relative_rate_difference,100*z$maximum_relative_rate_difference))}
lines<-c(lines,'',
 'Diferença relativa de taxa = média(B/T)/(ΣB/ΣT)−1, dentro de cada job/condição. Não é viés de um estimador sobre o outro: são resumos distintos. Discordância de direção indica que a conclusão descritiva pinned/pageable depende do resumo; não é teste de significância ou efeito causal.',
 'Histogramas: FD, Sturges, Scott e cerca de dez classes (R pode ajustar limites). Picos internos estritos ignoram bordas/platôs e são somente diagnóstico de sensibilidade das barras; não estimam o número de modos da população. N=30 torna classes finas especialmente instáveis. Não selecionar a classe que favoreça uma hipótese.',
 'Condições ilustradas foram selecionadas após observar anomalias anteriores: exploração pós-seleção. Causas térmicas/NUMA/relógio continuam não demonstradas. Histogramas devem ser lidos junto de ECDF, sequências e controles.',
 'N/J e estimando formal permanecem pendentes. Comparações múltiplas e dependência impedem interpretar contagens como confirmação estatística.')
writeLines(lines,file.path(out,'SENSIBILIDADE.md'))
