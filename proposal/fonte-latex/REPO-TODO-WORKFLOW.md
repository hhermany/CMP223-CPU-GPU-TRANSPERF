# Workflow e proveniência - estado final

A pendência de workflow identificada nas revisões anteriores foi concluída no repositório real.

- Snakemake 7.7.0 foi validado via Guix dentro de uma alocação Slurm real no PCAD.
- O `Snakefile` mínimo orquestra os scripts já existentes sem reimplementar lógica.
- O alvo padrão reconstrói a análise a partir das campanhas preservadas e não submete jobs de GPU.
- Slurm continua responsável pela alocação de recursos; Guix pela camada de ferramentas de usuário; Git/manifests/checksums pela proveniência.

Este arquivo é apenas informativo para manter o pacote LaTeX sincronizado com o estado auditado do repositório.
