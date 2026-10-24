;; Ambiente de análise offline; não modifica o toolchain CUDA/HIP nativo.
;; Resolver com o canal fixado do projeto, dentro de uma alocação Slurm.
(specifications->manifest
 '("r" "r-ggplot2" "r-dplyr" "r-readr" "r-tidyr"
   "r-knitr" "r-rmarkdown" "pandoc" "coreutils" "tar" "gzip"))
