(specifications->manifest
  '(
    "bash"
    "coreutils"
    "findutils"
    "gawk"
    "git"
    "grep"
    "sed"
    "tar"
    "gzip"
    "jq"
    "python"
    "which"
    ;; Orquestração do pipeline (Snakefile na raiz do repositório).
    ;; Testado em 2026-09-08: disponível via Guix no PCAD e roda de fato
    ;; dentro de uma alocação Slurm real -- ver docs/workflow-snakemake.md.
    "snakemake"))
