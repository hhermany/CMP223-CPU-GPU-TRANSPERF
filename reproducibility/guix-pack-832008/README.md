# Ambiente do R da Etapa 3: pack Guix (job 832008)

Todo o R da Etapa 3 (verificação, tabelas, figuras, modelo, caderno RMarkdown) roda dentro deste pack Guix, por
`workflow/rscript-guix.sbatch` e pela função `R()` de `entrega-e3/construir.sbatch`. O pack em si tem 502 MB
(`analysis-runtime.tar.gz`) e não cabe no limite de 16 MB do Moodle. Esta pasta traz tudo o que o define e o refaz.

| Arquivo | O que é |
|---|---|
| `bootstrap-channels.scm` | Canal do Guix fixado no commit `230aa373f315f247852ee07dff34146e9b480aec` (com a introdução assinada). |
| `analysis-manifest.scm` | Manifesto: R, r-ggplot2, r-dplyr, r-readr, r-tidyr, r-knitr, r-rmarkdown, pandoc, coreutils, tar, gzip. |
| `analysis-pack-path.txt` | Caminho do pack no store do Guix. O hash no nome identifica as entradas exatas. |
| `analysis-runtime.tar.gz.sha256` | SHA-256 do pack original (`80c1f349…c46`). |
| `environment.json` | Descritor usado pelos scripts: arquivo, SHA-256, pasta extraída (job 832008), arquitetura x86_64. |
| `profile-manifest-interno.scm` | Manifesto interno do perfil extraído (todas as dependências, com versões). |
| `R-sessionInfo-no-pack.txt` | `sessionInfo()` rodado dentro do ambiente: R 4.5.2, dplyr 1.1.4, ggplot2 4.0.1, readr 2.1.6, tidyr 1.3.1, knitr 1.50, rmarkdown 2.30 (`GUIX_R_PASS`). |
| `bootstrap-guix-isolado.sh` | Primeiro passo: Guix isolado num namespace de usuário (o PCAD não dá root). |
| `construir-pack-guix.sh` | Script que construiu o pack: valida o R no ambiente e roda `guix pack -RR -m analysis-manifest.scm -S /bin=bin`. |
| `status-da-construcao.txt` | Estado gravado ao fim da construção. |
| `reconstruir-pack.sbatch` | Refaz o pack com `guix time-machine` no mesmo commit e compara o caminho no store e o SHA-256. |

**Linha do tempo:** pack construído nos jobs Slurm 831966 e 831973 e pronto em 17/10/2026; extraído no job 832008;
usado em todos os builds da Etapa 3 (o commit e o job de cada build estão no log de cada um).

**Como refazer:** `sbatch reconstruir-pack.sbatch` numa máquina com Guix. O mesmo commit do canal e o mesmo
manifesto devem dar o mesmo caminho no store (`PACK_MESMO_CAMINHO_OK`), que identifica as entradas do ambiente.

**Onde está o binário:** no PCAD (conta hhermany, caminho e SHA-256 em `environment.json`) e no depósito de dados
do relatório (Zenodo, DOI 10.5281/zenodo.24807797, publicado em 04/12/2026), junto com os dados brutos.
