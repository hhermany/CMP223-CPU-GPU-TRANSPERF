#!/usr/bin/env python3
"""Mapeia geracao/largura PCIe real de TODOS os GPUs visiveis no node onde
roda -- nao so um indice 0 escolhido pelo runtime.

Motivacao (2026-09-09): docs/historico/inventario-maquinas.md ate aqui so tinha 1
medicao real por MODELO de GPU (ex.: um unico node testado dentro de
`tupi`/`poti`/`grace`/`draco`/`hype`, presumindo que os demais nodes da
mesma particao, com o mesmo modelo de placa, tem o mesmo link PCIe). Este
script existe para VERIFICAR essa suposicao node a node, em vez de
presumi-la -- pode ser que um node tenha sido montado com a placa num slot
fisico diferente (x8 em vez de x16, por exemplo) mesmo com o mesmo modelo
de GPU dos irmaos de particao.

Reaproveita read_sysfs_pcie() de scripts/coletar_campanha.py -- a mesma
funcao ja usada (e ja validada em hardware real) pela campanha formal para
ler geracao/largura PCIe endereçando pelo bus_id real da placa, em vez do
indice ambiguo "0"/"1" do nvidia-smi/rocm-smi (bug documentado em
docs/historico/inventario-maquinas.md e no smoke test do lunaris).

Nao compila nem roda o benchmark -- so consulta o hardware ja instalado,
por isso e rapido (segundos) e nao precisa de exclusividade de verdade,
so alocar o node (o job wrapper historico/pcie_sweep.slurm ja pede --gres=gpu:1).

Uso: chamado por scripts/pcie_sweep.slurm, um node por vez, sempre com
--nodelist explicito (nunca deixando o Slurm escolher livremente dentro
da particao) -- ver a lista completa de nodes em
docs/historico/inventario-maquinas.md.
"""
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from coletar_campanha import read_sysfs_pcie  # noqa: E402


def run(cmd: list[str]) -> str:
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=15)
        return result.stdout
    except Exception:
        return ""


def command_exists(name: str) -> bool:
    # shutil.which() consulta o PATH do processo atual diretamente -- o
    # mesmo PATH que o job Slurm ja tem no momento em que este script roda.
    # Evita abrir um shell de login novo (bash -lc), que nao herda
    # necessariamente modulos/PATH carregados so na sessao interativa do
    # usuario (foi exatamente isso que causou "NENHUMA_GPU_DETECTADA" no
    # teste real em poti2, job 820284, 2026-09-09).
    return shutil.which(name) is not None


def normalize_bus_id(bus_id: str) -> str:
    """Normaliza o bus_id pro formato que o sysfs realmente usa
    (dominio de 4 digitos hex, ex. "0000:65:00.0").

    O nvidia-smi as vezes devolve o dominio com mais digitos do que isso
    (ex. "00000000:65:00.0") -- ja documentado em docs/historico/inventario-maquinas.md
    como causa real de falha ao ler PCIe via sysfs em hype5/draco1. Sem essa
    normalizacao, read_sysfs_pcie() nao acha o diretorio e volta
    "sysfs_path": "unavailable" (foi o que aconteceu no teste real em
    poti2, job 820285, 2026-09-09).
    """
    match = re.match(r"^([0-9a-fA-F]+):([0-9a-fA-F]{2}):([0-9a-fA-F]{2})\.([0-9a-fA-F])$", bus_id)
    if not match:
        return bus_id
    domain, bus, device, function = match.groups()
    domain = domain[-4:].rjust(4, "0")
    return f"{domain}:{bus}:{device}.{function}".lower()


def nvidia_gpus() -> list[dict]:
    out = run(["nvidia-smi", "--query-gpu=index,name,pci.bus_id", "--format=csv,noheader"])
    gpus = []
    for line in out.strip().splitlines():
        parts = [p.strip() for p in line.split(",")]
        if len(parts) == 3:
            gpus.append({"index": parts[0], "name": parts[1], "bus_id": normalize_bus_id(parts[2])})
    return gpus


def amd_gpus() -> list[dict]:
    # Mesma logica de fallback ja usada em scripts/gpu_transfer_preflight_rocm.sh:
    # rocm-smi primeiro, amd-smi como fallback (nomes de flag variam entre
    # versoes do ROCm). Aqui pegamos TODOS os matches, nao so o primeiro
    # (-m1), porque queremos todas as GPUs do node, nao so uma.
    bus_out = run(["rocm-smi", "--showbus"])
    tool = "rocm-smi"
    if not bus_out.strip():
        bus_out = run(["amd-smi", "list"])
        tool = "amd-smi"
    buses = re.findall(r"[0-9a-fA-F]{4}:[0-9a-fA-F]{2}:[0-9a-fA-F]{2}\.[0-9]", bus_out)

    if tool == "rocm-smi":
        names_out = run(["rocm-smi", "--showproductname"])
        names = re.findall(r"[Cc]ard [Ss]eries:\s*(.+)", names_out)
    else:
        names_out = run(["amd-smi", "list"])
        names = re.findall(r"ASIC:\s*(.+)", names_out)

    gpus = []
    for i, bus in enumerate(buses):
        name = names[i].strip() if i < len(names) else "unknown"
        gpus.append({"index": str(i), "name": name, "bus_id": normalize_bus_id(bus)})
    return gpus


def main() -> int:
    hostname = run(["hostname"]).strip()
    partition = os.environ.get("SLURM_JOB_PARTITION", "unknown")

    if command_exists("nvcc"):
        accelerator = "cuda"
        gpus = nvidia_gpus()
    elif command_exists("hipcc"):
        accelerator = "rocm"
        gpus = amd_gpus()
    else:
        accelerator = "none"
        gpus = []

    rows = []
    for gpu in gpus:
        pcie = read_sysfs_pcie(gpu["bus_id"])
        row = {
            "hostname": hostname,
            "partition": partition,
            "accelerator": accelerator,
            "gpu_index": gpu["index"],
            "gpu_name": gpu["name"],
            **pcie,
        }
        rows.append(row)
        print(
            "PCIE_SWEEP\t{hostname}\t{partition}\t{gpu_index}\t{gpu_name}\t"
            "{bus_id}\tgen_atual={gen_atual}\tlanes_atual={lanes_atual}\t"
            "gen_max={gen_max}\tlanes_max={lanes_max}".format(
                hostname=row["hostname"],
                partition=row["partition"],
                gpu_index=row["gpu_index"],
                gpu_name=row["gpu_name"],
                bus_id=row.get("bus_id", "unavailable"),
                gen_atual=row.get("current_link_speed", "unavailable"),
                lanes_atual=row.get("current_link_width", "unavailable"),
                gen_max=row.get("max_link_speed", "unavailable"),
                lanes_max=row.get("max_link_width", "unavailable"),
            )
        )

    if not rows:
        print(f"PCIE_SWEEP\t{hostname}\t{partition}\tNENHUMA_GPU_DETECTADA\taccelerator={accelerator}")

    out_dir = Path("historico/pcie_sweep_results")
    out_dir.mkdir(exist_ok=True)
    (out_dir / f"{hostname}.json").write_text(json.dumps(rows, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
