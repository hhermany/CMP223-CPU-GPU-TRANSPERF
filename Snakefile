"""Entrada corrente: contrato e reexecução; nenhum benchmark implícito.
O DAG antigo está preservado em workflow/historico/Snakefile-etapa1.txt.
"""
from datetime import datetime, timezone

rule all:
    shell:
        "python3 scripts/verificar_estado_projeto.py"

rule reproduzir:
    params:
        destino=lambda w: ".work/replay-" + datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    shell:
        "python3 scripts/reproduzir_candidata_etapa2.py --out {params.destino:q}"
