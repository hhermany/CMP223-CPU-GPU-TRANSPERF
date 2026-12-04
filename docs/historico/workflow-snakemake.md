# Gerenciamento de workflow: decisão sobre o Snakemake

## Procedimento seguido

Conforme o procedimento de decisão sugerido na auditoria do ChatGPT
(CMP223-FINAL-AUDIT-V11-CLAUDE.md, seção 3): verificar disponibilidade
reprodutível via Guix no PCAD → testar dentro de um job Slurm real → só
então declarar como dependência consolidada do projeto.

## O que foi verificado (2026-09-08)

1. **Disponibilidade no Guix do PCAD**: `guix search snakemake`, rodado
   dentro de uma alocação Slurm real (`srun --partition=poti
   --nodelist=poti2`), encontrou o pacote `snakemake`, versões 7.7.0 e
   6.15.5. **Não** está disponível no frontend do PCAD diretamente (`guix`
   não está no PATH do frontend, só nos nodes de computação) — consistente
   com o resto do projeto, que já trata o frontend como só para operações
   leves de Git/administração do Slurm (ver `reproducibility/README.md`).

2. **Smoke test dentro de um job real**: `srun --partition=poti
   --nodelist=poti2 --time=00:05:00 guix shell snakemake -- snakemake
   --version`, na mesma partição/node. Primeira tentativa falhou por uma
   falha de rede transitória baixando uma dependência opcional do pacote
   (`python-google-cloud-core`, suporte a armazenamento em nuvem que o
   projeto não usa) do servidor de substitutos do Guix — mensagem "EOF
   while reading response body" / "server is somewhat slow". Repetir o
   mesmo comando funcionou sem alteração nenhuma: **`snakemake --version`
   retornou `7.7.0`**, com o profile completo construído (48 grafts
   aplicados para `snakemake-7.7.0`) dentro da alocação Slurm real.

**Resultado: PASS.** O Snakemake está disponível de forma reprodutível
(via Guix, mesmo mecanismo já usado para o resto do ambiente do projeto) e
funciona dentro do ambiente real de execução do projeto (job Slurm no
PCAD).

## O que foi implementado

Um `Snakefile` mínimo, na raiz do repositório, com as regras:

- `preflight` — roda só o preflight (diagnóstico rápido).
- `piloto` — coleta um piloto novo (n=10) numa plataforma.
- `dimensionar_n` — projeta o N necessário a partir do piloto mais recente
  da plataforma (usa `scripts/dimensionar_n.py`, versão parametrizada de
  `historico/analisa_piloto_draco1.py`/`historico/analisa_piloto_hype5.py`, verificada
  reproduzindo exatamente os mesmos números desses dois scripts para as
  mesmas entradas).
- `campanha` — coleta a campanha de validação completa, com o N decidido
  (`workflow/config.yaml`, campo `n_p` por plataforma) — **decisão humana,
  não recalculada automaticamente**; a regra recusa rodar se `n_p` ainda
  não foi preenchido.
- `validar` — recalcula `analysis/resumo_estatistico.csv` e
  `analysis/maquinas.json` a partir de `analysis/analisar_campanhas.py`
  (script já existente, sem alteração de lógica).
- `relatorio` — grava o resumo já impresso no console pelo script acima em
  `analysis/relatorio_resumo.txt`.
- `all` (alvo padrão) — só `validar` + `relatorio`. **Não toca no
  cluster, não gasta hora de GPU, não decide sozinho coletar dado novo.**

Nenhuma regra reimplementa lógica já existente — todas chamam os mesmos
scripts (`scripts/coletar_campanha.py` via
`pcad/executar_campanha_pcad.py submit`, `scripts/dimensionar_n.py`,
`analysis/analisar_campanhas.py`) que o projeto já usava manualmente.

`campaigns/` continua imutável: nenhuma regra sobrescreve um diretório de
campanha existente — cada coleta nova gera seu próprio diretório com nome
único (job id + timestamp), exatamente como já acontecia antes. As regras
`piloto`/`campanha` usam um arquivo-sentinela (`.done`, ignorado pelo git)
como saída rastreada pelo Snakemake, porque o nome do diretório real só
existe depois que o job termina.

## Rebuild de um comando só

```bash
guix shell -m reproducibility/guix-manifest.scm
snakemake --cores 1
```

Reconstrói `analysis/resumo_estatistico.csv`, `analysis/maquinas.json` e
`analysis/relatorio_resumo.txt` a partir de todas as campanhas de validação
já coletadas — sem submeter nenhum job, sem tocar em `campaigns/`.

Coletar dado novo é sempre um alvo explícito, por exemplo:

```bash
snakemake --cores 1 campanha_beagle
```

## Fora do escopo desta rodada (não automatizado)

- **Gráficos** (ex.: `analysis/figuras/throughput_vs_tamanho.png`): não há
  script no repositório que gere essa figura hoje (foi produzida
  manualmente); o projeto usa só biblioteca padrão do Python em todo o
  resto do pipeline (`analysis/analisar_campanhas.py`), e adicionar uma
  biblioteca de gráficos (ex. matplotlib) ao ambiente Guix/reprodutível
  ainda não foi avaliado. `relatorio` gera um resumo em texto, não uma
  figura.
- **Submissão assíncrona real (`sbatch` sem `--wait`)**: as regras usam
  `sbatch --wait` (bloqueia até o job terminar) para o Snakemake conseguir
  saber quando o resultado ficou pronto, em vez do modelo assíncrono que
  `pcad/executar_campanha_pcad.py submit` usa por padrão. Isso é
  suficiente para os tempos de execução já observados no projeto (da
  ordem de minutos por campanha), mas não escala para uma fila muito
  concorrida — não é um problema neste momento.
- **`sirius`** (segunda máquina AMD, ainda sem teste próprio): não está em
  `workflow/config.yaml` ainda — adicionar uma entrada lá quando ela for
  testada é suficiente, nenhuma regra do Snakefile precisa mudar.
