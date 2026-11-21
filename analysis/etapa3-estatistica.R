# Inferência entre jobs. Dentro de um job, condições diferentes podem formar blocos.
# Não parear jobs de hosts distintos por índice. Intervalos individuais t95%; Holm explícito.
ic_media <- function(x, conf=.95) {
  stopifnot(length(x)>=2L, all(is.finite(x)))
  n <- length(x); m <- mean(x); s <- sd(x); se <- s/sqrt(n)
  h <- qt(1-(1-conf)/2,n-1)*se
  data.frame(J=n,mean_ms=m,sd_job_ms=s,se_ms=se,lo_ms=m-h,hi_ms=m+h,
             cv_job=s/abs(m),median_job_ms=median(x),q10=unname(quantile(x,.1,type=7)),
             q25=unname(quantile(x,.25,type=7)),q75=unname(quantile(x,.75,type=7)),
             q90=unname(quantile(x,.9,type=7)),IQR_ms=IQR(x,type=7),SIQR_ms=IQR(x,type=7)/2)
}
ic_diferenca_pareada <- function(a,b) {
  stopifnot(length(a)==length(b),length(a)>=2,all(is.finite(a)),all(is.finite(b)))
  delta <- b-a; n <- length(delta); m <- mean(delta); se <- sd(delta)/sqrt(n)
  h <- qt(.975,n-1)*se
  pv <- if(se==0) if(m==0) 1 else 0 else 2*pt(-abs(m/se),n-1)
  data.frame(J=n,diff_ms=m,lo_ms=m-h,hi_ms=m+h,p=pv,
             sd_A=sd(a),sd_B=sd(b),sd_diff=sd(delta),
             covariance=if(n>1) cov(a,b) else NA_real_)
}
ic_diferenca_welch <- function(a,b) {
  stopifnot(length(a)>=2,length(b)>=2,all(is.finite(a)),all(is.finite(b)))
  m <- mean(b)-mean(a); va <- var(a)/length(a); vb <- var(b)/length(b); se <- sqrt(va+vb)
  df <- if(se==0) Inf else (va+vb)^2/(va^2/(length(a)-1)+vb^2/(length(b)-1))
  h <- if(se==0) 0 else qt(.975,df)*se
  pv <- if(se==0) if(m==0) 1 else 0 else 2*pt(-abs(m/se),df)
  data.frame(J_A=length(a),J_B=length(b),diff_ms=m,lo_ms=m-h,hi_ms=m+h,p=pv,df=df)
}
lag1_descritivo <- function(x) {
  if(length(x)<3 || sd(x)==0) return(NA_real_)
  as.numeric(cor(head(x,-1),tail(x,-1)))
}
assimetria_descritiva <- function(x) {
  m <- mean(x); s <- sd(x)
  if(length(x)<3 || s==0) return(0)
  mean((x-m)^3)/s^3
}
