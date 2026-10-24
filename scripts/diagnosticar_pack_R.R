print(R.version.string)
print(R.home())
print(.libPaths())
print(Sys.getenv(c('R_LIBS_SITE','GUIX_LOCPATH','LANG','LC_ALL')))
print(Sys.getlocale())
for(p in c('readr','dplyr','tidyr','ggplot2','knitr','rmarkdown')) {
  cat(p,': ')
  print(tryCatch(loadNamespace(p),error=function(e)conditionMessage(e)))
}
