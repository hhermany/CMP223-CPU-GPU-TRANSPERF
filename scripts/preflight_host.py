#!/usr/bin/env python3
"""Checagem e registro do host antes de medir (regras: docs/regras/coleta-e-controle.md).

Uso no workload: preflight(out, backend_do_plano, referencia) -> dict; se dict['ok'] for False, o job não mede.
Uso manual num host novo (dentro de um job Slurm no nó): python3 scripts/preflight_host.py --descrever
  imprime a entrada do host para workflow/hosts-referencia.json.

Só lê o sistema: nada de sudo, nada de mudar configuração. O que não puder ser lido fica registrado como tal.
"""
import json
import os
import re
import shutil
import socket
import subprocess
import sys
from pathlib import Path

VENDORS = {"0x10de": "nvidia", "0x1002": "amd"}
BACKEND = {"nvidia": "cuda", "amd": "hip"}
COMPILER = {"cuda": "nvcc", "hip": "hipcc"}
SECRET = re.compile(r"TOKEN|SECRET|PASS|KEY|CRED|AUTH", re.I)
INVENTORY = {
    "uname.txt": ["uname", "-a"],
    "lscpu.txt": ["lscpu"],
    "lstopo.txt": ["lstopo-no-graphics", "--of", "console"],
    "lspci.txt": ["lspci", "-nn"],
    "lspci-arvore.txt": ["lspci", "-tv"],
    "lsmem.txt": ["lsmem"],
    "lsmod.txt": ["lsmod"],
    "numactl.txt": ["numactl", "-H"],
    "free.txt": ["free", "-m"],
    "cmdline.txt": ["cat", "/proc/cmdline"],
    "nvidia-smi.txt": ["nvidia-smi", "-q"],
    "rocm-smi.txt": ["rocm-smi", "--showall"],
    "dmidecode.txt": ["dmidecode", "-t", "system"],
}


def read(path):
    try:
        return Path(path).read_text().strip()
    except OSError:
        return None


def gpus():
    """GPUs vistas pelo sistema (classe de vídeo 0x03xx de NVIDIA ou AMD), com o enlace PCIe máximo e atual."""
    found = []
    for dev in sorted(Path("/sys/bus/pci/devices").glob("*")):
        vendor, cls = read(dev / "vendor"), read(dev / "class") or ""
        if vendor in VENDORS and cls.startswith("0x03"):
            found.append({
                "bus_id": dev.name, "vendor": VENDORS[vendor], "device_id": read(dev / "device"),
                "numa_node": read(dev / "numa_node"),
                "max_link_speed": read(dev / "max_link_speed"), "max_link_width": read(dev / "max_link_width"),
                "current_link_speed": read(dev / "current_link_speed"),
                "current_link_width": read(dev / "current_link_width"),
            })
    return found


def node_jobs(node):
    """Jobs em execução no nó, de qualquer usuário (squeue). None se não for possível ler."""
    if not shutil.which("squeue"):
        return None
    r = subprocess.run(["squeue", "-h", "-w", node, "-t", "R", "-o", "%A"], capture_output=True, text=True)
    return None if r.returncode else [l for l in r.stdout.split() if l]


def describe():
    host = socket.gethostname().split(".")[0]
    g = gpus()
    return {"host": host, "gpus": [{k: x[k] for k in ("bus_id", "vendor", "device_id", "numa_node",
                                                      "max_link_speed", "max_link_width",
                                                      "current_link_width")} for x in g]}


def inventory(dest):
    dest.mkdir(parents=True, exist_ok=True)
    record = {}
    for name, cmd in INVENTORY.items():
        if not shutil.which(cmd[0]):
            record[name] = "ausente"
            continue
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
        (dest / name).write_text(r.stdout + ("\n# stderr\n" + r.stderr if r.stderr else ""))
        record[name] = "ok" if r.returncode == 0 else f"retorno {r.returncode}"
    env = {k: v for k, v in os.environ.items() if not SECRET.search(k)}
    (dest / "env.json").write_text(json.dumps(env, indent=2, sort_keys=True) + "\n")
    record["env.json"] = "ok (sem variáveis de credencial)"
    return record


def ldd(binary, dest):
    if shutil.which("ldd"):
        r = subprocess.run(["ldd", str(binary)], capture_output=True, text=True)
        (dest / "ldd-benchmark.txt").write_text(r.stdout + r.stderr)


def preflight(out, backend, reference=None):
    """Grava out/preflight.json e out/host-inventario/. ok=False impede a medição."""
    host = socket.gethostname().split(".")[0]
    det = gpus()
    vendors = sorted({g["vendor"] for g in det})
    checks = []

    def check(name, ok, detail):
        checks.append({"checagem": name, "ok": bool(ok), "detalhe": detail})

    check("gpu_presente", det, f"{len(det)} GPU(s) no sysfs: " + ", ".join(g["bus_id"] for g in det))
    check("fabricante_coerente_com_backend", len(vendors) == 1 and BACKEND.get(vendors[0]) == backend,
          f"fabricante(s) {vendors}, backend do plano {backend}")
    comp = shutil.which(COMPILER.get(backend, ""))
    check("compilador_presente", comp, f"{COMPILER.get(backend)} em {comp}")
    jobs = node_jobs(host)
    mine = os.environ.get("SLURM_JOB_ID")
    check("no_exclusivo", jobs is not None and set(jobs) == {mine},
          f"jobs em execução no nó: {jobs}")
    if reference is None:
        check("referencia_do_host", False, f"{host} não está em workflow/hosts-referencia.json; rodar --descrever")
    else:
        now = describe()["gpus"]
        exp = reference.get("gpus", [])
        key = lambda g: (g["bus_id"], g["vendor"], g["device_id"], g["max_link_speed"], g["max_link_width"])
        alvo = reference.get("gpu_medida", "")
        check("gpu_medida_presente", alvo.lower() in {g["bus_id"].lower() for g in now},
              f"GPU a medir {alvo}; presentes {[g['bus_id'] for g in now]}")
        largura = {g["bus_id"].lower(): g["current_link_width"] for g in now}.get(alvo.lower())
        esperada = {g["bus_id"].lower(): g.get("current_link_width") for g in exp}.get(alvo.lower())
        check("largura_negociada_igual", largura == esperada,
              f"GPU {alvo}: x{largura} agora, x{esperada} na referência (a velocidade atual cai em repouso e só é registrada)")
        check("hardware_igual_a_referencia", sorted(map(key, now)) == sorted(map(key, exp)),
              f"detectado {sorted(map(key, now))}; referência {sorted(map(key, exp))}")
    clock = read("/sys/devices/system/clocksource/clocksource0/current_clocksource")
    check("clocksource_legivel", clock, f"clocksource {clock}")
    result = {"host": host, "backend": backend, "gpus": det, "checagens": checks,
              "ok": all(c["ok"] for c in checks),
              "inventario": inventory(Path(out) / "host-inventario")}
    (Path(out) / "preflight.json").write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n")
    return result


if __name__ == "__main__":
    if sys.argv[1:] == ["--descrever"]:
        print(json.dumps(describe(), indent=2))
    else:
        sys.exit("uso: preflight_host.py --descrever")
