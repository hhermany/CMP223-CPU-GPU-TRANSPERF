# CMP223 Etapa 1 - fonte V11 FINAL (ACM Primary Article Template 2.14)

Fonte modular da proposta. O arquivo principal é `main.tex`; texto em `sections/`, tabelas em `tables/`, figura em `figures/` e bibliografia em `references.bib`.

## Compilação

No Overleaf, defina `main.tex` como documento principal. O projeto usa `acmsmall` do Primary Article Template 2.14 e BibTeX/`ACM-Reference-Format`.

## Estado V11 FINAL

A V11 FINAL está sincronizada com a auditoria do repositório real: Slurm aloca recursos e solicita exclusividade nos jobs da campanha principal; Guix preserva manifesto/canais e ferramentas de usuário, enquanto CUDA/ROCm e o toolchain de GPU permanecem dependências nativas do nó; Snakemake 7.7.0 foi validado no PCAD e adotado para orquestrar o workflow. A proposta não apresenta resultados da campanha principal; execuções já realizadas são tratadas como preflight, piloto ou campanha de validação.

Revisão final adicional: inclui caracterização do subsistema de memória das GPUs e razão de utilização PCIe como indicador contextual.
