#!/usr/bin/env python3
"""Executa o benchmark e empacota uma campanha autocontida no projeto."""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import hashlib
import json
import os
import platform
import shlex
import shutil
import socket
import subprocess
import tarfile
import time
from pathlib import Path


def command_exists(name: str) -> bool:
    return shutil.which(name) is not None


def git_value(args: list[str]) -> str:
    try:
        return subprocess.check_output(
            ["git", *args], text=True, stderr=subprocess.DEVNULL
        ).strip()
    except (OSError, subprocess.CalledProcessError):
        return "unavailable"


def capture_git_info(project_root: Path) -> dict:
    """Captura git_revision e dirty status automaticamente se não fornecidos."""
    try:
        commit = subprocess.check_output(
            ["git", "-C", str(project_root), "rev-parse", "HEAD"],
            text=True,
            stderr=subprocess.DEVNULL,
        ).strip()
    except subprocess.CalledProcessError:
        commit = "unavailable"

    try:
        dirty_output = subprocess.check_output(
            ["git", "-C", str(project_root), "status", "--porcelain"],
            text=True,
            stderr=subprocess.DEVNULL,
        ).strip()
        dirty = bool(dirty_output)
    except subprocess.CalledProcessError:
        dirty = True

    return {"git_revision": commit, "dirty_before": dirty}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as file:
        for block in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def execute(command: list[str], stdout_path: Path, stderr_path: Path) -> dict:
    started = dt.datetime.now(dt.timezone.utc)
    try:
        with stdout_path.open("w", encoding="utf-8") as stdout, stderr_path.open(
            "w", encoding="utf-8"
        ) as stderr:
            is_measurement = stdout_path.name == 'transfer.csv'
            bound_cpu = os.getenv('CMP223_BIND_CPU') if is_measurement else None
            if bound_cpu == 'first-allowed':
                bound_cpu = str(min(os.sched_getaffinity(0)))
            if bound_cpu is not None and int(bound_cpu) not in os.sched_getaffinity(0):
                raise ValueError('CPU solicitada fora da alocação permitida')
            monitored = is_measurement and os.getenv('CMP223_DIAGNOSTIC_SAMPLING') == '1'
            if monitored:
                process = subprocess.Popen(command, stdout=stdout, stderr=stderr,
                    preexec_fn=(lambda: os.sched_setaffinity(0,{int(bound_cpu)})) if bound_cpu else None)
                samples = []
                while True:
                    state = {'utc':dt.datetime.now(dt.timezone.utc).isoformat(),
                             'monotonic_ns':time.monotonic_ns(),'pid':process.pid}
                    for name in ('status','stat','numa_maps'):
                        try: state[name]=Path(f'/proc/{process.pid}/{name}').read_text()
                        except OSError as e: state[name]={'error':str(e)}
                    paths=list(Path('/sys/devices/system/cpu').glob('cpu[0-9]*/cpufreq/scaling_cur_freq'))
                    paths+=list(Path('/sys/class/hwmon').glob('hwmon*/temp*_input'))
                    values={}
                    for path in paths:
                        try: values[str(path)]=path.read_text().strip()
                        except OSError as e: values[str(path)]={'error':str(e)}
                    state['sysfs']=values; samples.append(state)
                    if process.poll() is not None: break
                    time.sleep(1)
                returncode=process.wait()
                stdout_path.with_name('diagnostic-state.json').write_text(json.dumps({
                    'interval_seconds':1,'bound_cpu':bound_cpu,'samples':samples,
                    'scope':'diagnostic only; observer competes for resources; not main measurements; GPU state is pre/post only'},indent=2))
            else:
                result = subprocess.run(
                command,
                stdout=stdout,
                stderr=stderr,
                text=True,
                check=False,
                preexec_fn=(lambda: os.sched_setaffinity(0,{int(bound_cpu)})) if bound_cpu else None,
            )
                returncode = result.returncode
    except OSError as exc:
        # Comando nao pode nem ser executado (ex: binario de arquitetura
        # incompativel, "Exec format error" em nodes ARM/aarch64 como o
        # grace). Registrar como falha em vez de derrubar a coleta inteira.
        stderr_path.write_text(f"OSError ao executar {command!r}: {exc}\n", encoding="utf-8")
        if not stdout_path.exists():
            stdout_path.write_text("", encoding="utf-8")
        returncode = -1
    finished = dt.datetime.now(dt.timezone.utc)
    return {
        "command": command,
        "command_shell": shlex.join(command),
        "returncode": returncode,
        "started_utc": started.isoformat(),
        "finished_utc": finished.isoformat(),
        "stdout_file": stdout_path.name,
        "stderr_file": stderr_path.name,
    }


def parse_csv(path: Path) -> dict:
    if not path.exists():
        return {"exists": False}
    with path.open(newline="", encoding="utf-8") as file:
        rows = list(csv.DictReader(file))
    by_direction: dict[str, int] = {}
    by_memory_mode: dict[str, int] = {}
    by_k: dict[str, int] = {}
    statuses: dict[str, int] = {}
    conditions: set[tuple[str, str, str]] = set()
    # Chave completa do desenho B x M x D x K, uma condição por direção
    # (2026-09-10 -- antes, direção não fazia parte da condição sorteada, só
    # alternava por paridade da repetição, ver docs/historico/desenho-experimental.md).
    # rows_by_repetition guarda o CONJUNTO de condições vistas em cada
    # repetição para o diagnóstico de completude logo abaixo.
    conditions_bmdk: set[tuple[str, str, str, str]] = set()
    rows_by_repetition: dict[str, int] = {}
    conditions_by_repetition: dict[str, set[tuple[str, str, str, str]]] = {}
    gpu_names = sorted({row.get("gpu_name", "") for row in rows if row.get("gpu_name")})
    pci_bus_ids = sorted({row.get("pci_bus_id", "") for row in rows if row.get("pci_bus_id")})
    for row in rows:
        direction = row.get("direction", "unknown")
        status = row.get("operation_status", "unknown")
        # "host_memory" e "k" só existem no esquema de CSV do desenho B x M x
        # D x K (2026-09-09); CSVs do esquema anterior não têm "k" e sempre
        # tem host_memory="pinned" -- ambos caem em "unknown"/"absent" aqui
        # em vez de quebrar, para que campanhas antigas ainda sejam somadas.
        memory_mode = row.get("host_memory", "unknown")
        k = row.get("k", "unknown")
        bytes_value = row.get("bytes", "unknown")
        repetition = row.get("repetition", "unknown")
        by_direction[direction] = by_direction.get(direction, 0) + 1
        by_memory_mode[memory_mode] = by_memory_mode.get(memory_mode, 0) + 1
        by_k[k] = by_k.get(k, 0) + 1
        statuses[status] = statuses.get(status, 0) + 1
        conditions.add((bytes_value, memory_mode, k))
        condition_key = (bytes_value, memory_mode, k, direction)
        conditions_bmdk.add(condition_key)
        rows_by_repetition[repetition] = rows_by_repetition.get(repetition, 0) + 1
        conditions_by_repetition.setdefault(repetition, set()).add(condition_key)

    # Diagnóstico de completude por repetição: no desenho B x M x D x K, cada
    # repetição deveria conter exatamente o mesmo conjunto de condições
    # (distinct_conditions_bmdk), uma vez cada -- randomização é de ORDEM
    # (via a coluna condition_order), não de CONJUNTO. Uma repetição com
    # menos condições distintas que o total esperado, ou com linhas a mais
    # (repetição incompleta/truncada, ou uma condição repetida por engano),
    # cai fora daqui em vez de passar em silêncio. Não se aplica a CSVs do
    # esquema anterior (sem "k"/"repetition" no formato esperado) -- nesse
    # caso expected_conditions_per_repetition fica 0 e a lista abaixo fica
    # vazia, sem falso positivo.
    expected_conditions_per_repetition = len(conditions_bmdk)
    repetitions_with_incomplete_or_duplicate_conditions = sorted(
        repetition
        for repetition, seen in conditions_by_repetition.items()
        if len(seen) != expected_conditions_per_repetition
        or rows_by_repetition.get(repetition, 0) != expected_conditions_per_repetition
    )

    return {
        "exists": True,
        "rows": len(rows),
        "rows_by_direction": by_direction,
        "rows_by_memory_mode": by_memory_mode,
        "rows_by_k": by_k,
        "distinct_conditions_bytes_memory_k": len(conditions),
        "distinct_conditions_bmdk": len(conditions_bmdk),
        "expected_conditions_per_repetition": expected_conditions_per_repetition,
        "repetitions_seen": sorted(conditions_by_repetition.keys()),
        "repetitions_with_incomplete_or_duplicate_conditions": (
            repetitions_with_incomplete_or_duplicate_conditions
        ),
        "operation_status": statuses,
        "gpu_names": gpu_names,
        "pci_bus_ids": pci_bus_ids,
        "single_gpu_identity": len(gpu_names) == 1 and len(pci_bus_ids) == 1,
        "header": list(rows[0].keys()) if rows else [],
    }


def state_snapshot(destination: Path, phase: str) -> None:
    """Pré/pós-bateria; não concorre com as transferências nem fixa frequências."""
    def read(path):
        try:
            return Path(path).read_text().strip()
        except OSError as exc:
            return {"error": str(exc)}
    state = {
        "phase": phase, "utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "monotonic_ns": time.monotonic_ns(),
        "collector_affinity": sorted(os.sched_getaffinity(0)) if hasattr(os, 'sched_getaffinity') else None,
        "requested_benchmark_binding": os.getenv('CMP223_BIND_CPU'),
        "process_status": read('/proc/self/status'),
        "clocksource": read('/sys/devices/system/clocksource/clocksource0/current_clocksource'),
        "smt_active": read('/sys/devices/system/cpu/smt/active'),
        "cpu_frequency": {}, "sensors": {},
        "scope": "outside benchmark; pre/post snapshots do not demonstrate constant clocks/temperature during measurements; collector affinity is inherited unless explicit child binding",
    }
    # Read-only context, outside benchmark timing. Missing/denied values stay explicit.
    state['system_context'] = {path: read(path) for path in (
        '/proc/sys/kernel/numa_balancing', '/proc/sys/vm/swappiness',
        '/sys/kernel/mm/transparent_hugepage/enabled',
        '/sys/kernel/mm/transparent_hugepage/defrag',
        '/sys/devices/system/cpu/cpufreq/boost',
        '/sys/devices/system/cpu/intel_pstate/no_turbo',
        '/sys/devices/system/cpu/intel_pstate/status',
        '/sys/module/pcie_aspm/parameters/policy',
        '/sys/devices/system/clocksource/clocksource0/available_clocksource',
        '/proc/meminfo', '/proc/loadavg', '/proc/pressure/cpu',
        '/proc/pressure/memory', '/proc/pressure/io', '/proc/self/cgroup',
        '/proc/self/limits', '/proc/sys/kernel/perf_event_paranoid',
        '/proc/sys/kernel/kptr_restrict')}
    state['cpu_idle'] = {str(p): read(p) for pattern in
        ('cpu[0-9]*/cpuidle/state*/name', 'cpu[0-9]*/cpuidle/state*/disable')
        for p in Path('/sys/devices/system/cpu').glob(pattern)}
    state['scope_limitations'] = [
        'Read access does not imply permission to change any setting.',
        'CPU governor performance does not prove fixed CPU frequency or disabled boost.',
        'Snapshots cannot identify transient throttling, interrupts, background services or per-transfer link state.',
        'Exclusive Slurm allocation does not remove OS/firmware work or guarantee identical initial thermal state.',
        'Collector affinity and allowed NUMA nodes do not establish actual GPU-buffer memory placement.',
        'Absent or denied paths remain unavailable; no sudo, sysctl writes or administrative changes are attempted.'
    ]
    for cpu in Path('/sys/devices/system/cpu').glob('cpu[0-9]*/cpufreq'):
        state['cpu_frequency'][cpu.parent.name] = {name: read(cpu/name) for name in
            ('scaling_driver','scaling_governor','scaling_min_freq','scaling_max_freq','scaling_cur_freq','cpuinfo_min_freq','cpuinfo_max_freq')}
    for sensor in Path('/sys/class/hwmon').glob('hwmon*'):
        state['sensors'][str(sensor)] = {'name': read(sensor/'name'), 'device': str((sensor/'device').resolve()),
            'temperatures': {p.name: {'raw': read(p), 'label': read(p.with_name(p.name.replace('_input','_label')))} for p in sensor.glob('temp*_input')}}
    destination.write_text(json.dumps(state, indent=2, ensure_ascii=False)+'\n')


def read_sysfs_pcie(bus_id: str) -> dict:
    """Le geracao/largura PCIe diretamente do sysfs, endereçado pelo bus_id
    real que o benchmark de fato usou (coluna pci_bus_id do CSV) - nao pelo
    indice "0"/"1" de nvidia-smi ou rocm-smi.

    Isso importa em nodes com mais de uma GPU (beagle, cidia, saude, blaise,
    hype, lunaris - ver docs/historico/inventario-maquinas.md): um teste real em
    lunaris (2026-09-07) mostrou que o indice 0 do rocm-smi nao e
    necessariamente a mesma placa fisica que o runtime HIP escolhe como
    "device 0" - o preflight viu bus 0000:03:00.0, mas o benchmark de fato
    usou 0000:43:00.0. Enderecar pelo bus_id confirmado no CSV, via sysfs,
    elimina essa ambiguidade: e a mesma tecnica ja usada nos preflights
    (scripts/gpu_transfer_preflight_nvidia.sh e _rocm.sh), aplicada aqui de
    forma pos-hoc e garantidamente correta, porque so roda depois que o
    benchmark ja revelou qual placa ele realmente usou.
    """
    candidates = [bus_id]
    if bus_id.startswith("0000:"):
        candidates.append(bus_id[len("0000:"):])
    else:
        candidates.append("0000:" + bus_id)

    for candidate in candidates:
        sysfs_path = Path(f"/sys/bus/pci/devices/{candidate}")
        if sysfs_path.is_dir():
            def read_field(name: str) -> str:
                try:
                    return (sysfs_path / name).read_text().strip()
                except OSError:
                    return "unavailable"

            return {
                "bus_id": bus_id,
                "sysfs_path": str(sysfs_path.resolve()),
                "numa_node": read_field("numa_node"),
                "current_link_speed": read_field("current_link_speed"),
                "current_link_width": read_field("current_link_width"),
                "max_link_speed": read_field("max_link_speed"),
                "max_link_width": read_field("max_link_width"),
            }

    return {"bus_id": bus_id, "sysfs_path": "unavailable"}


def collect_optional(command: list[str], output: Path) -> dict | None:
    if not command_exists(command[0]):
        output.write_text(f"command_unavailable={command[0]}\n", encoding="utf-8")
        return None
    return execute(command, output, output.with_name(output.stem + ".stderr" + output.suffix))


def protocol_metadata(stderr: str) -> dict:
    """Record the protocol emitted by the executed binary, never infer v3 from a filename."""
    fields = {}
    for line in stderr.splitlines():
        key, separator, value = line.partition("=")
        if separator and key in ("protocol", "integrity", "warmup_semantics", "timed_operation",
                                    "warmup_rounds", "warmup_rounds_semantics", "protocol_revision",
                                    "device_selection"):
            if key in fields and fields[key] != value:
                raise ValueError("Conflicting benchmark metadata: " + key)
            fields[key] = value
    protocol = fields.get("protocol", "UNREPORTED_INSPECT_PRESERVED_SOURCE")
    return {
        "protocol": protocol,
        "metadata_source": "benchmark.stderr from this executed binary",
        "timed_operation": fields.get("timed_operation", "unreported; inspect preserved source"),
        "integrity": fields.get("integrity", "unreported; inspect preserved source"),
        "warmup_semantics": fields.get("warmup_semantics", "unreported; inspect preserved source"),
        "warmup_rounds": fields.get("warmup_rounds", "unreported (binary before v3.1-warmup-rounds)"),
        "warmup_rounds_semantics": fields.get("warmup_rounds_semantics", "unreported"),
        "protocol_revision": fields.get("protocol_revision", "unreported (before v3.1-warmup-rounds)"),
        "device_selection": fields.get("device_selection", "unreported (before v3.2: default device)"),
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--benchmark", type=Path, required=True)
    parser.add_argument("--benchmark-source", type=Path, default=None)
    parser.add_argument("--project-root", type=Path, default=Path.cwd())
    parser.add_argument("--label", default=None)
    parser.add_argument("--repetitions", type=int, required=True)
    parser.add_argument("--warmup", type=int, required=True)
    parser.add_argument("--seed", type=int, required=True)
    # Rodadas de aquecimento (v3.1, 21/11): R passadas completas pela grade antes
    # das repeticoes formais. As linhas vao para warmup-rounds.csv, nunca para
    # transfer.csv. 0 = comportamento anterior.
    parser.add_argument("--warmup-rounds", type=int, default=0)
    # v3.2: GPU escolhida pelo endereço PCI (referência do host); vazio = device padrão.
    parser.add_argument("--pci-bus-id", default=None)
    parser.add_argument("--source-git-commit", default=None)
    parser.add_argument("--source-git-branch", default=None)
    parser.add_argument("--source-git-dirty", choices=["true", "false"], default=None)
    parser.add_argument("--sizes", nargs="+", type=int, required=True)
    parser.add_argument(
        "--memory-modes", nargs="+", default=["pinned"],
        help="Fator M: pageable e/ou pinned (default: pinned, igual ao comportamento anterior a este desenho).",
    )
    parser.add_argument(
        "--k-levels", nargs="+", type=int, default=[1],
        help="Fator K: granularidade -- em quantas chamadas de cópia o mesmo total B é dividido (default: 1, igual ao comportamento anterior).",
    )
    args = parser.parse_args()

    if not 0 <= args.warmup_rounds <= 1000:
        parser.error("--warmup-rounds deve estar entre 0 e 1000")
    if args.repetitions <= 0 or args.warmup < 0 or any(size <= 0 for size in args.sizes):
        parser.error("repetitions deve ser > 0, warmup >= 0 e tamanhos devem ser > 0")
    if any(mode not in ("pageable", "pinned") for mode in args.memory_modes):
        parser.error("--memory-modes só aceita 'pageable' e/ou 'pinned'")
    if any(k <= 0 for k in args.k_levels):
        parser.error("--k-levels deve conter apenas inteiros positivos")
    invalid_bk = [
        (size, k) for size in args.sizes for k in args.k_levels if size % k != 0
    ]
    if invalid_bk:
        pairs = ", ".join(f"(bytes={b}, k={k})" for b, k in invalid_bk)
        parser.error(
            f"combinações (bytes, k) sem divisão exata: {pairs} -- escolha uma "
            "grade de --sizes/--k-levels sem resto em nenhuma combinação"
        )
    if not args.benchmark.exists() or not os.access(args.benchmark, os.X_OK):
        parser.error(f"benchmark inexistente ou não executável: {args.benchmark}")

    now = dt.datetime.now(dt.timezone.utc)
    stamp = now.strftime("%Y%m%dT%H%M%SZ")
    label = args.label or socket.gethostname()
    campaign_id = f"{label}_{stamp}"
    campaign_dir = args.project_root / "campaigns" / campaign_id
    campaign_dir.mkdir(parents=True, exist_ok=False)

    benchmark_command = [
        str(args.benchmark.resolve()),
        str(args.repetitions),
        str(args.warmup),
        str(args.seed),
        "--memory-modes", *args.memory_modes,
        "--k-levels", *[str(k) for k in args.k_levels],
        # "--sizes" precisa vir explícita aqui (rodada 14): sem ela, o laço
        # de parsing de --k-levels no benchmark (.cu/_hip.cpp) não tem como
        # distinguir "mais um nível de k" de "primeiro tamanho" -- os dois
        # são só inteiros positivos -- e acaba consumindo os tamanhos junto,
        # deixando a lista de tamanhos vazia e o benchmark saindo com
        # código 2 sem nenhuma mensagem (foi exatamente essa a causa raiz
        # do job 820366/820367 falhando: "benchmark falhou; consulte
        # benchmark.stderr" com benchmark.stderr vazio).
        "--sizes", *[str(size) for size in args.sizes],
    ]
    if args.pci_bus_id:
        benchmark_command += ["--pci-bus-id", args.pci_bus_id]
    if args.warmup_rounds > 0:
        benchmark_command += ["--warmup-rounds", str(args.warmup_rounds),
                              "--warmup-out", str((campaign_dir / "warmup-rounds.csv").resolve())]

    # Usar capture_git_info se --source-git-commit não for passado
    if args.source_git_commit is not None:
        git_commit = args.source_git_commit
        git_branch = args.source_git_branch or git_value(["branch", "--show-current"])
        git_status = git_value(["status", "--porcelain"])
        git_dirty = (None if git_status == "unavailable" else bool(git_status)) if args.source_git_dirty is None else (args.source_git_dirty == "true")
    else:
        git_info = capture_git_info(args.project_root)
        git_commit = git_info["git_revision"]
        git_branch = git_value(["branch", "--show-current"])
        git_status = git_value(["status", "--porcelain"])
        git_dirty = bool(git_status)

    manifest = {
        "campaign_id": campaign_id,
        "timestamp_utc": now.isoformat(),
        "hostname": socket.gethostname(),
        "user": os.environ.get("USER", "unavailable"),
        "benchmark": args.benchmark.name,
        "benchmark_path": str(args.benchmark.resolve()),
        "benchmark_source": str(args.benchmark_source.resolve()) if args.benchmark_source else "unavailable",
        "parameters": {
            "repetitions": args.repetitions,
            "warmup": args.warmup,
            "warmup_rounds": args.warmup_rounds,
            "pci_bus_id_requested": args.pci_bus_id,
            "warmup_rounds_file": "warmup-rounds.csv (excluded from all formal analysis)" if args.warmup_rounds > 0 else None,
            "seed": args.seed,
            "sizes_bytes": args.sizes,
            "memory_modes": args.memory_modes,
            "k_levels": args.k_levels,
        },
        # Desenho fatorial B x M x D x K (2026-09-09) -- ver
        # docs/historico/desenho-experimental.md. B (sizes_bytes), M (memory_modes) e K
        # (k_levels), acima em "parameters", sao fatores manipulados pelo
        # protocolo, nao condicoes fixas: cada campanha registra a grade
        # efetivamente usada. "factors" abaixo documenta como cada um e
        # controlado; "fixed_condition" fica só com o que de fato não varia
        # neste desenho.
        "factors": {
            "B_transfer_size": "manipulated; levels = parameters.sizes_bytes (bytes)",
            "M_host_memory": "manipulated; levels = parameters.memory_modes (pageable, pinned)",
            "D_direction": "manipulated; levels = H2D, D2H (both; randomized jointly with B/M/K since 2026-09-10, see condition_randomization below -- before, it alternated by repetition parity, not a real randomization of this factor)",
            "K_granularity": "manipulated; levels = parameters.k_levels (number of chunked copy calls per condition; BW_eff = bytes/T, never k*bytes/T)",
        },
        "fixed_condition": {
            "timed_operation": "pending executed-binary metadata; inspect benchmark.stderr and preserved source",
            "bandwidth_estimand": "effective host-observed completion bandwidth B/(elapsed_ms*1e6) in decimal GB/s; includes API/staging/final wait, not isolated PCIe capacity; K divides B",
            "timer": "std::chrono::steady_clock",
            # Nome deliberadamente diferente da coluna do CSV "condition_order"
            # (inteiro 1..C, a ordem realmente usada numa repetição) -- este
            # campo aqui é uma descrição textual do MECANISMO de
            # randomização, não um valor por linha; nomes iguais para coisas
            # diferentes (um campo de manifest e uma coluna de CSV) já geraram
            # confusão numa auditoria anterior deste projeto, por isso o nome
            # próprio.
            "condition_randomization": "the full cross of (bytes, memory_mode, k, direction) is rebuilt and shuffled together for each repetition, using one deterministic generator seeded by the recorded seed -- see the per-row 'condition_order' CSV column (1..C) for the resulting order actually used in a given run",
            "directions_measured": ["H2D", "D2H"],
        },
        "git": {
            "commit": git_commit,
            "branch": git_branch,
            "dirty_before": git_dirty,
        },
        "platform_visible": {
            "os": platform.platform(),
            "kernel": platform.release(),
            "architecture": platform.machine(),
            "python": platform.python_version(),
        },
        "commands": [],
        "limitations": {
            "physical_host_pcie_topology": "may_be_unavailable_from_guest",
            "hypervisor_cpu_placement": "not_assumed_from_guest",
            "other_guest_load": "not_observed_unless_reported",
        },
    }

    # Optional prospective diagnostic: compile/probe before warmup, never in the timed loop.
    if os.environ.get('CMP223_CLOCK_PREFLIGHT') == '1':
        clock_source = args.project_root / 'benchmark/clock_resolution.cpp'
        manifest['clock_preflight'] = {'scope': 'empty timer pairs before benchmark; not correction/subtraction or proof of timing error', 'source_sha256': sha256(clock_source)}
        shutil.copy2(clock_source, campaign_dir / 'clock_resolution.cpp')
        record = collect_optional(['g++', '-O2', '-std=c++17', str(clock_source), '-o', str(campaign_dir / 'clock_resolution')], campaign_dir / 'clock-compile.stdout')
        if record:
            manifest['commands'].append(record)
        if (campaign_dir / 'clock_resolution').is_file():
            record = execute([str(campaign_dir / 'clock_resolution')], campaign_dir / 'clock-probe.stdout', campaign_dir / 'clock-probe.stderr')
            manifest['commands'].append(record)
            manifest['clock_preflight']['returncode'] = record['returncode']
        else:
            manifest['clock_preflight']['status'] = 'UNAVAILABLE_COMPILE_FAILED'
    state_snapshot(campaign_dir / 'state-before.json', 'before-benchmark')
    manifest['native_binary'] = {'sha256': sha256(args.benchmark),
        'scope': 'native CUDA/HIP toolchain and GPU driver remain platform dependencies; ldd covers linked libraries, not every dlopen library'}
    manifest['commands'].append(execute(['ldd', str(args.benchmark.resolve())],
        campaign_dir/'native-linked-libraries.txt', campaign_dir/'native-linked-libraries.stderr'))
    run_record = execute(
        benchmark_command,
        campaign_dir / "transfer.csv",
        campaign_dir / "benchmark.stderr",
    )
    # Keep the benchmark command first: validation contract checks its exit.
    manifest["commands"].insert(0, run_record)
    manifest["fixed_condition"].update(protocol_metadata(
        (campaign_dir / "benchmark.stderr").read_text(encoding="utf-8", errors="replace")
    ))
    state_snapshot(campaign_dir / 'state-after.json', 'after-benchmark')
    if run_record["returncode"] != 0:
        (campaign_dir / "manifest.json").write_text(
            json.dumps(manifest, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
        raise RuntimeError("benchmark falhou; consulte benchmark.stderr")

    if args.benchmark_source and args.benchmark_source.exists():
        # Preserva a extensao real do fonte (.cu para NVIDIA/CUDA, .cpp para
        # AMD/ROCm/HIP) em vez de fixar ".cu" para qualquer fabricante -
        # nomear um fonte HIP como "benchmark_source.cu" seria enganoso para
        # quem for reproduzir a campanha a partir dos artefatos preservados.
        destination_name = "benchmark_source" + args.benchmark_source.suffix
        shutil.copy2(args.benchmark_source, campaign_dir / destination_name)

    for provenance_name in (
        "flake.nix",
        "flake.lock",
        "reproducibility/guix-manifest.scm",
        "reproducibility/guix-channels-pcad-2026-09-05.scm",
    ):
        provenance_path = args.project_root / provenance_name
        if provenance_path.is_file():
            shutil.copy2(provenance_path, campaign_dir / Path(provenance_name).name)

    (campaign_dir / "cuda_visible_devices.txt").write_text(
        os.environ.get("CUDA_VISIBLE_DEVICES", "unavailable") + "\n",
        encoding="utf-8",
    )
    (campaign_dir / "amd_visible_devices.txt").write_text(
        "HIP_VISIBLE_DEVICES=" + os.environ.get("HIP_VISIBLE_DEVICES", "unavailable") + "\n"
        + "ROCR_VISIBLE_DEVICES=" + os.environ.get("ROCR_VISIBLE_DEVICES", "unavailable") + "\n",
        encoding="utf-8",
    )

    optional = [
        (["nix", "--version"], "nix_version.txt"),
        (["guix", "--version"], "guix_version.txt"),
        (["guix", "describe"], "guix_describe.txt"),
        (["guix", "describe", "-f", "channels"], "guix_channels_observed.scm"),
        # Comandos NVIDIA/CUDA e AMD/ROCm sao tentados incondicionalmente: em
        # qualquer node, so um dos dois conjuntos vai de fato existir no
        # PATH. collect_optional() ja degrada de forma graciosa
        # (command_unavailable=...) quando o binario nao existe - o mesmo
        # padrao ja usado aqui para nix vs. guix. Sem isso, uma campanha
        # rodada num node AMD ficaria sem NENHUM registro de identidade de
        # GPU/PCIe/toolchain no manifest.json, porque so nvidia-smi/nvcc
        # eram tentados.
        (["nvidia-smi", "--query-gpu=name,uuid,pci.bus_id,driver_version,pstate,persistence_mode,temperature.gpu,clocks.current.graphics,power.draw,power.limit", "--format=csv,noheader"], "gpu_identity.txt"),
        (["nvidia-smi", "--query-gpu=name,uuid,pci.bus_id,pcie.link.gen.current,pcie.link.gen.max,pcie.link.width.current,pcie.link.width.max", "--format=csv,noheader"], "pcie_query.txt"),
        (["nvidia-smi", "topo", "-m"], "gpu_topology.txt"),
        (["nvidia-smi", "--version"], "nvidia_smi_version.txt"),
        (["nvcc", "--version"], "nvcc_version.txt"),
        (["rocm-smi", "--showproductname", "--showuniqueid", "--showdriverversion"], "gpu_identity_rocm.txt"),
        (["rocm-smi", "--showpcieinfo"], "pcie_query_rocm.txt"),
        (["rocm-smi", "--showtoposeparate"], "gpu_topology_rocm.txt"),
        (["rocm-smi", "--version"], "rocm_smi_version.txt"),
        (["amd-smi", "static"], "gpu_identity_amdsmi.txt"),
        (["amd-smi", "metric", "--pcie"], "pcie_query_amdsmi.txt"),
        (["amd-smi", "version"], "amd_smi_version.txt"),
        (["hipcc", "--version"], "hipcc_version.txt"),
        (["lspci", "-nn"], "pci_devices.txt"),
        (["uname", "-a"], "uname.txt"),
        (["lscpu"], "cpu_topology.txt"),
        (["free", "-h"], "memory.txt"),
        (["swapon", "--show"], "swap.txt"),
        (["numactl", "--hardware"], "numa.txt"),
        (["systemd-detect-virt"], "virtualization.txt"),
    ]
    for command, filename in optional:
        record = collect_optional(command, campaign_dir / filename)
        if record:
            manifest["commands"].append(record)

    (campaign_dir / "command.txt").write_text(
        shlex.join(benchmark_command) + "\n", encoding="utf-8"
    )
    (campaign_dir / "git_revision.txt").write_text(
        git_commit + "\n", encoding="utf-8"
    )

    slurm_environment = {
        key: value for key, value in sorted(os.environ.items())
        if key.startswith("SLURM_")
    }
    if slurm_environment:
        slurm_environment["CUDA_VISIBLE_DEVICES"] = os.environ.get("CUDA_VISIBLE_DEVICES", "unavailable")
        slurm_environment["HIP_VISIBLE_DEVICES"] = os.environ.get("HIP_VISIBLE_DEVICES", "unavailable")
        slurm_environment["ROCR_VISIBLE_DEVICES"] = os.environ.get("ROCR_VISIBLE_DEVICES", "unavailable")
        (campaign_dir / "slurm_environment.txt").write_text(
            "".join(f"{key}={value}\n" for key, value in slurm_environment.items()),
            encoding="utf-8",
        )

    manifest["cuda_environment"] = {
        "cuda_home": os.environ.get("CUDA_HOME", "unavailable"),
        "ld_library_path_present": bool(os.environ.get("LD_LIBRARY_PATH")),
    }
    # Bloco paralelo ao "cuda_environment" acima, mesmo quando vazio numa
    # campanha NVIDIA - mantem o schema do manifest simetrico entre
    # fabricantes em vez de so existir quando o acelerador e AMD.
    manifest["rocm_environment"] = {
        "rocm_path": os.environ.get("ROCM_PATH", "unavailable"),
        "hip_visible_devices": os.environ.get("HIP_VISIBLE_DEVICES", "unavailable"),
        "rocr_visible_devices": os.environ.get("ROCR_VISIBLE_DEVICES", "unavailable"),
    }

    manifest["csv_summary"] = parse_csv(campaign_dir / "transfer.csv")
    manifest["gpu_identity_validation"] = {
        "single_gpu_identity": manifest["csv_summary"].get("single_gpu_identity"),
        "gpu_names": manifest["csv_summary"].get("gpu_names", []),
        "pci_bus_ids": manifest["csv_summary"].get("pci_bus_ids", []),
        "result": (
            "PASS"
            if manifest["csv_summary"].get("single_gpu_identity") is True
            else "REVIEW_REQUIRED"
        ),
    }
    # Confirma, a partir do CSV de fato coletado (não do que foi pedido em
    # --sizes/--memory-modes/--k-levels), que cada repetição contém o mesmo
    # conjunto de condições (bytes, memory_mode, k, direction), uma vez cada
    # -- ver o diagnóstico em parse_csv(). Cobre diretamente os itens do
    # checklist de smoke test "confirmar N condições distintas por
    # repetição" e "confirmar que cada combinação B,M,D,K aparece exatamente
    # uma vez por repetição" (auditoria DoE V15, 2026-09-10) sem depender de
    # inspeção manual do CSV a cada campanha.
    incomplete_repetitions = manifest["csv_summary"].get(
        "repetitions_with_incomplete_or_duplicate_conditions", []
    )
    manifest["condition_completeness_validation"] = {
        "expected_conditions_per_repetition": manifest["csv_summary"].get(
            "expected_conditions_per_repetition"
        ),
        "repetitions_seen": manifest["csv_summary"].get("repetitions_seen", []),
        "repetitions_with_incomplete_or_duplicate_conditions": incomplete_repetitions,
        "result": "PASS" if not incomplete_repetitions else "REVIEW_REQUIRED",
    }
    # Captura de PCIe autoritativa, endereçada pelo(s) bus_id(s) que o
    # benchmark de fato reportou no CSV - nao pelo indice 0/1 de
    # nvidia-smi/rocm-smi, que pode nao corresponder a mesma placa fisica em
    # nodes com mais de uma GPU (ver docstring de read_sysfs_pcie() acima).
    # Esta e a fonte que deve ser usada em analise, nao o preflight.
    manifest["pcie_confirmed"] = [
        read_sysfs_pcie(bus_id)
        for bus_id in manifest["csv_summary"].get("pci_bus_ids", [])
    ]
    manifest["files"] = {
        path.name: {
            "bytes": path.stat().st_size,
            "sha256": sha256(path),
        }
        for path in sorted(campaign_dir.iterdir())
        if path.is_file() and path.name not in {"manifest.json", "checksums.sha256"}
    }

    (campaign_dir / "manifest.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    checksums = {
        path.name: sha256(path)
        for path in sorted(campaign_dir.iterdir())
        if path.is_file() and path.name != "checksums.sha256"
    }
    (campaign_dir / "checksums.sha256").write_text(
        "".join(f"{digest}  {name}\n" for name, digest in checksums.items()),
        encoding="utf-8",
    )

    archive = args.project_root / "campaigns" / f"{campaign_id}.tar.gz"
    with tarfile.open(archive, "w:gz") as tar:
        tar.add(campaign_dir, arcname=campaign_id)

    print(json.dumps({
        "campaign_id": campaign_id,
        "campaign_dir": str(campaign_dir),
        "archive": str(archive),
        "csv_summary": manifest["csv_summary"],
        "git_commit": git_commit,
        "git_dirty_before": manifest["git"]["dirty_before"],
    }, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
