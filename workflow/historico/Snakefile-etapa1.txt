"""Snakefile -- DAG minimo do pipeline de campanhas GPURAM (CMP223).

Testado (2026-09-08): Guix do PCAD disponibiliza `snakemake` (pacote
"snakemake", versão 7.7.0) e ele roda de fato dentro de uma alocação Slurm
real (`guix shell snakemake -- snakemake --version` retornou "7.7.0" num
job real na partição `poti`, node `poti2`). Ver
`docs/workflow-snakemake.md` para o registro completo dessa decisão.

ESCOPO DELIBERADO -- leia antes de rodar qualquer coisa
--------------------------------------------------------------------------
Este Snakefile NÃO substitui nem reimplementa nenhuma lógica já existente e
já verificada (`scripts/coletar_campanha.py`, `analysis/analisar_campanhas.py`,
os preflights). Ele só ORQUESTRA essas peças, exatamente como já eram
chamadas manualmente.

`campaigns/` é tratado como dado IMUTÁVEL: nenhuma regra aqui jamais
sobrescreve um diretório de campanha existente -- cada campanha nova gera
seu próprio diretório com nome único (job id + timestamp), exatamente como
`scripts/coletar_campanha.py` já faz hoje. As regras que efetivamente
coletam dado novo em hardware real (`piloto_*`, `campanha_*`) usam um
arquivo "sentinela" (`.done`) como saída rastreada pelo Snakemake, em vez de
tentar prever o nome exato do diretório de campanha que vai ser criado --
isso é necessário porque esse nome só existe depois que o job já rodou.

O ALVO PADRÃO (`snakemake` ou `snakemake all`) É SEGURO: ele só reconstrói
`analysis/resumo_estatistico.csv`, `analysis/maquinas.json` e
`analysis/relatorio_resumo.txt` a partir do que já existe em `campaigns/`
-- não toca no cluster, não gasta hora de GPU, não decide sozinho quando
coletar dado novo. Esse é o "rebuild de um comando só" documentado no
audit do ChatGPT (seção 3). Coletar dado novo (piloto ou campanha de
validação numa plataforma) é sempre uma ação explícita, decidida por
quem roda (`snakemake campanha_beagle`, por exemplo) -- nunca automática.
"""

from pathlib import Path

configfile: "workflow/config.yaml"

MACHINES = config["machines"]
SIZES = " ".join(str(s) for s in config["sizes"])
SEED = config["seed"]
WARMUP = config["warmup"]
PILOTO_REPS = config["piloto_repetitions"]
# Fatores M e K do desenho B x M x D x K (docs/desenho-experimental.md) --
# valores provisórios em workflow/config.yaml, ver comentário lá.
MEMORY_MODES = " ".join(config["memory_modes"])
K_LEVELS = " ".join(str(k) for k in config["k_levels"])


def _machine_param(wildcards, key):
    return MACHINES[wildcards.machine][key]


rule all:
    """Alvo padrão e seguro: reconstrói a análise a partir das campanhas já
    existentes em campaigns/. Não roda nada no cluster."""
    input:
        "analysis/resumo_estatistico.csv",
        "analysis/maquinas.json",
        "analysis/relatorio_resumo.txt",


rule preflight:
    """Roda só o preflight (NVIDIA ou ROCm, conforme configurado) numa
    plataforma, sem compilar nem coletar nada -- diagnóstico rápido antes de
    gastar uma alocação maior com piloto/campanha. Sempre re-executado
    (não fica "em dia" -- é um diagnóstico pontual, não um artefato)."""
    output:
        temp("preflight/preflight_{machine}.log"),
    params:
        partition=lambda w: _machine_param(w, "partition"),
        nodelist=lambda w: _machine_param(w, "nodelist"),
        script=lambda w: (
            "scripts/gpu_transfer_preflight_nvidia.sh"
            if _machine_param(w, "accelerator") == "cuda"
            else "scripts/gpu_transfer_preflight_rocm.sh"
        ),
    shell:
        "mkdir -p preflight && "
        "srun --partition={params.partition} --nodelist={params.nodelist} "
        "--time=00:05:00 {params.script} > {output} 2>&1"


rule piloto:
    """Coleta um piloto (n=10) numa plataforma, via o gerador já existente
    (`pcad/executar_campanha_pcad.py submit`) + `sbatch --wait` (síncrono,
    para o Snakemake saber quando terminou). Gera um novo diretório em
    campaigns/ com nome próprio (job id + timestamp) -- nunca sobrescreve
    um piloto anterior da mesma máquina."""
    output:
        touch("campaigns/.piloto_{machine}.done"),
    params:
        partition=lambda w: _machine_param(w, "partition"),
        nodelist=lambda w: _machine_param(w, "nodelist"),
        label=lambda w: f"piloto-{w.machine}-snakemake",
        repetitions=PILOTO_REPS,
        warmup=WARMUP,
        seed=SEED,
        sizes=SIZES,
        memory_modes=MEMORY_MODES,
        k_levels=K_LEVELS,
    shell:
        "python3 pcad/executar_campanha_pcad.py submit "
        "--partition {params.partition} --nodelist {params.nodelist} "
        "--label {params.label} "
        "--repetitions {params.repetitions} --warmup {params.warmup} --seed {params.seed} "
        "--memory-modes {params.memory_modes} --k-levels {params.k_levels} "
        "--sizes {params.sizes} --time 00:20:00 --dry-run && "
        "sbatch --wait jobs/pcad_transfer_{params.label}.slurm"


rule dimensionar_n:
    """Projeta o N necessário a partir do piloto MAIS RECENTE já coletado
    para a máquina (não precisa ter sido coletado por este Snakefile --
    funciona igual para os pilotos já existentes antes desta rodada).
    A decisão final de N continua humana (ver workflow/config.yaml,
    campo n_p_formal_bmdk) -- este alvo só informa a projeção, não decide
    sozinho. O piloto usado como entrada precisa cobrir o desenho ATUAL
    (pageable e K>1 incluídos, não só pinned/K=1) para que a projeção valha
    para n_p_formal_bmdk -- ver nota em workflow/config.yaml."""
    input:
        "campaigns/.piloto_{machine}.done",
    output:
        "analysis/n_projetado_{machine}.json",
    shell:
        # pega o transfer.csv do piloto mais recente dessa maquina
        "CSV=$(ls -t campaigns/pcad-{wildcards.machine}-job*/transfer.csv "
        "campaigns/piloto-*{wildcards.machine}*/transfer.csv 2>/dev/null | head -n1) && "
        "python3 scripts/dimensionar_n.py --piloto-csv \"$CSV\" --output {output}"


rule campanha:
    """Coleta a campanha de validação completa (n_p_formal_bmdk decidido em
    workflow/config.yaml) numa plataforma. Recusa rodar se n_p_formal_bmdk
    não estiver decidido ainda (null) -- não inventa um N sozinho, e
    principalmente NÃO reaproveita o N histórico do desenho anterior
    (n_p_historico_bmk_pinned_only), que foi dimensionado sob C=20
    (pinned/K=1 só) e não é válido para o desenho atual B x M x D x K
    (C=160) sem um piloto novo que cubra pageable/K>1 -- ver nota em
    workflow/config.yaml e docs/metricas.md, "Notação: níveis, condições e
    repetições"."""
    output:
        touch("campaigns/.campanha_{machine}.done"),
    params:
        partition=lambda w: _machine_param(w, "partition"),
        nodelist=lambda w: _machine_param(w, "nodelist"),
        n_p_formal_bmdk=lambda w: _machine_param(w, "n_p_formal_bmdk"),
        label=lambda w: f"{w.machine}-snakemake",
        warmup=WARMUP,
        seed=SEED,
        sizes=SIZES,
        memory_modes=MEMORY_MODES,
        k_levels=K_LEVELS,
    shell:
        """
        if [ "{params.n_p_formal_bmdk}" = "None" ]; then
          echo "ERRO: n_p_formal_bmdk ainda nao decidido para {wildcards.machine} em workflow/config.yaml -- rode um piloto B x M x D x K (cobrindo pageable e K>1), depois 'snakemake dimensionar_n_{wildcards.machine}', e preencha n_p_formal_bmdk manualmente. NAO copie n_p_historico_bmk_pinned_only para ca: ele vale para outro desenho (C=20, so pinned/K=1)." >&2
          exit 1
        fi
        python3 pcad/executar_campanha_pcad.py submit \
          --partition {params.partition} --nodelist {params.nodelist} \
          --label {params.label} \
          --repetitions {params.n_p_formal_bmdk} --warmup {params.warmup} --seed {params.seed} \
          --memory-modes {params.memory_modes} --k-levels {params.k_levels} \
          --sizes {params.sizes} --time 00:30:00 --dry-run
        sbatch --wait jobs/pcad_transfer_{params.label}.slurm
        """


rule validar:
    """Recalcula analysis/resumo_estatistico.csv e analysis/maquinas.json a
    partir de TODAS as campanhas de validação já existentes em campaigns/
    (lista fixa em analysis/analisar_campanhas.py, FORMAL_CAMPAIGNS -- ver
    nota de escopo no topo daquele arquivo). Não precisa de alocação Slurm:
    só lê arquivos já coletados."""
    output:
        "analysis/resumo_estatistico.csv",
        "analysis/maquinas.json",
    shell:
        "python3 analysis/analisar_campanhas.py"


rule relatorio:
    """Gera um relatório-texto simples (o mesmo resumo já impresso no
    console por analisar_campanhas.py, salvo em arquivo) -- não depende de
    nenhuma biblioteca de gráficos (o projeto usa só biblioteca padrão do
    Python, ver analysis/analisar_campanhas.py). Gráficos (ex.:
    analysis/figuras/throughput_vs_tamanho.png) continuam um passo manual
    por enquanto -- não estão automatizados aqui (ver
    docs/workflow-snakemake.md, "Fora do escopo desta rodada")."""
    input:
        "analysis/resumo_estatistico.csv",
        "analysis/maquinas.json",
    output:
        "analysis/relatorio_resumo.txt",
    shell:
        "python3 analysis/analisar_campanhas.py > {output}"
