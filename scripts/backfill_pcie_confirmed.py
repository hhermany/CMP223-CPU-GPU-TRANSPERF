#!/usr/bin/env python3
"""Preenche manifest["pcie_confirmed"] para campanhas antigas (anteriores a
2026-09-07) usando o dado JÁ CAPTURADO na própria campanha (pcie_query.txt,
saída bruta de `nvidia-smi --query-gpu=...pcie.link...`), em vez de fazer uma
nova leitura de sysfs "a frio".

--------------------------------------------------------------------------
HISTÓRICO / POR QUE ESTA É A SEGUNDA VERSÃO DESTE SCRIPT
--------------------------------------------------------------------------
A primeira versão deste script (rodada 1) lia o sysfs em tempo real, no
mesmo estilo do `scripts/coletar_campanha.py`. Isso funcionou para BEAGLE,
mas revelou um problema real: a releitura "a frio" (GPU ociosa, sem
transferência ativa, rodando dias depois da campanha original) mostrou
`current_link_speed=2.5 GT/s` (Gen1) para o `beagle`, enquanto o
`nvidia-smi` capturado DURANTE a campanha original (`pcie_query.txt`,
2026-09-07) mostrou `pcie.link.gen.current=2` (Gen2) para o mesmo barramento
--- uma geração inteira de diferença, só na velocidade (a largura, x8,
bateu nas duas leituras).

A causa mais provável (comportamento já documentado do driver NVIDIA em
GPUs ociosas, incluindo Pascal/GTX 1080 Ti): o driver reduz a velocidade do
link PCIe por gerenciamento de energia quando a GPU está ociosa, e
re-treina para a velocidade plena sob carga ativa. A leitura original
(nvidia-smi, capturada minutos depois do benchmark rodar, na mesma
alocação Slurm) reflete a condição real da campanha. Uma releitura de
sysfs feita muito depois, numa alocação nova, sem nenhuma transferência
ativa antes, corre o risco de capturar o link já "adormecido" --- um valor
mais pessimista e não representativo do que realmente aconteceu durante a
medição.

CONSEQUÊNCIA PRÁTICA: o resultado que a rodada 1 já escreveu em
`campaigns/pcad-beagle-job819583_20260907T003123Z/manifest.json` (via
srun, antes desta correção) deve ser DESCARTADO --
`git checkout -- campaigns/pcad-beagle-job819583_20260907T003123Z/manifest.json campaigns/pcad-beagle-job819583_20260907T003123Z/checksums.sha256`
-- e este script (v2) deve ser usado no lugar. Ele NÃO precisa de alocação
Slurm (não toca em hardware nenhum, só lê arquivos já salvos no repositório)
e pode ser rodado direto no frontend do PCAD, uma única vez, para todas as
campanhas de uma vez.

--------------------------------------------------------------------------
O QUE ESTE SCRIPT FAZ
--------------------------------------------------------------------------
Para cada campanha em campaigns/pcad-*-job*/ que ainda não tem
manifest["pcie_confirmed"]:
  1. Lê o(s) pci_bus_id(s) realmente usado(s) pelo benchmark
     (manifest["csv_summary"]["pci_bus_ids"]).
  2. Lê pcie_query.txt (saída de
     `nvidia-smi --query-gpu=name,uuid,pci.bus_id,pcie.link.gen.current,
      pcie.link.gen.max,pcie.link.width.current,pcie.link.width.max
      --format=csv,noheader`, já salva na própria campanha, capturada na
      mesma alocação Slurm, minutos depois do benchmark rodar).
  3. Casa a linha certa pelo bus_id (normalizando zeros à esquerda no
     domínio PCI, que variam entre "0000:05:00.0" e "00000000:05:00.0").
  4. Grava manifest["pcie_confirmed"] com gen/width current e max, e a
     PROVENIÊNCIA explícita: fonte = "pcie_query.txt" (não sysfs a frio),
     para não confundir com o campo já preenchido nativamente por
     scripts/coletar_campanha.py (lunaris, hype5, draco1, blaise) a partir
     de 2026-09-07.

NÃO usa sysfs. NÃO precisa de alocação Slurm. NÃO toca em transfer.csv nem
em nenhum outro arquivo além de manifest.json e a linha correspondente em
checksums.sha256.

Uso (direto no frontend do PCAD, dentro da raiz do repositório):

    python3 scripts/backfill_pcie_confirmed.py

Para reprocessar mesmo campanhas que já têm pcie_confirmed (ex.: para
conferir se bate com o valor já existente), use --force:

    python3 scripts/backfill_pcie_confirmed.py --force
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import hashlib
import io
import json
from pathlib import Path


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as file:
        for block in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def normalize_bus_id(bus_id: str) -> tuple[int, int, int, int]:
    """Converte um pci_bus_id em uma tupla comparável, ignorando padding de
    zeros à esquerda no domínio (ex.: "0000:05:00.0" e "00000000:05:00.0"
    devem ser considerados o mesmo endereço)."""
    bus_id = bus_id.strip()
    domain_bus, dev_func = bus_id.rsplit(":", 1)
    domain, bus = domain_bus.rsplit(":", 1)
    dev, func = dev_func.split(".")
    return (int(domain, 16), int(bus, 16), int(dev, 16), int(func, 16))


def parse_pcie_query(path: Path) -> list[dict]:
    """Parseia pcie_query.txt (CSV sem header do nvidia-smi). Retorna uma
    lista de dicts, um por linha/GPU do node."""
    if not path.is_file() or path.stat().st_size == 0:
        return []
    rows = []
    with path.open(encoding="utf-8") as f:
        reader = csv.reader(f)
        for row in reader:
            if len(row) != 7:
                continue
            name, uuid, bus_id, gen_current, gen_max, width_current, width_max = (
                field.strip() for field in row
            )
            rows.append(
                {
                    "gpu_name": name,
                    "uuid": uuid,
                    "bus_id": bus_id,
                    "gen_current": gen_current,
                    "gen_max": gen_max,
                    "width_current": width_current,
                    "width_max": width_max,
                }
            )
    return rows


def update_checksums_entry(campaign_dir: Path, filename: str, new_digest: str) -> None:
    checksums_path = campaign_dir / "checksums.sha256"
    if not checksums_path.is_file():
        print(f"    aviso: {checksums_path} não existe, pulando atualização de checksum")
        return
    lines = checksums_path.read_text(encoding="utf-8").splitlines()
    new_lines = []
    replaced = False
    for line in lines:
        parts = line.split(None, 1)
        if len(parts) == 2 and parts[1].strip() == filename:
            new_lines.append(f"{new_digest}  {filename}")
            replaced = True
        else:
            new_lines.append(line)
    if not replaced:
        new_lines.append(f"{new_digest}  {filename}")
    checksums_path.write_text("\n".join(new_lines) + "\n", encoding="utf-8")


def process_campaign(campaign_dir: Path, force: bool) -> None:
    manifest_path = campaign_dir / "manifest.json"
    if not manifest_path.is_file():
        return

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))

    if manifest.get("pcie_confirmed") is not None and not force:
        print(f"  {campaign_dir.name}: já tem pcie_confirmed (capturado nativamente), pulando (use --force para reprocessar)")
        return

    bus_ids = manifest.get("csv_summary", {}).get("pci_bus_ids", [])
    if not bus_ids:
        print(f"  aviso: {campaign_dir.name} não tem csv_summary.pci_bus_ids, pulando")
        return

    query_rows = parse_pcie_query(campaign_dir / "pcie_query.txt")
    if not query_rows:
        print(f"  aviso: {campaign_dir.name} não tem pcie_query.txt utilizável, pulando (AMD? ver pcie_query_rocm.txt/pcie_query_amdsmi.txt manualmente)")
        return

    by_norm_bus = {normalize_bus_id(r["bus_id"]): r for r in query_rows}

    confirmed = []
    unmatched = []
    for bus_id in bus_ids:
        try:
            key = normalize_bus_id(bus_id)
        except ValueError:
            unmatched.append(bus_id)
            continue
        row = by_norm_bus.get(key)
        if row is None:
            unmatched.append(bus_id)
            continue
        confirmed.append(
            {
                "bus_id": bus_id,
                "source": "pcie_query.txt (nvidia-smi, capturado durante a campanha original)",
                "current_link_gen": row["gen_current"],
                "current_link_width": row["width_current"],
                "max_link_gen": row["gen_max"],
                "max_link_width": row["width_max"],
            }
        )

    if unmatched:
        print(f"  aviso: {campaign_dir.name}: bus_id(s) não encontrados em pcie_query.txt: {unmatched} -- pulando esses")

    if not confirmed:
        print(f"  {campaign_dir.name}: nenhum bus_id casado, nada gravado")
        return

    manifest["pcie_confirmed"] = confirmed
    manifest.setdefault("pcie_confirmed_backfill_history", []).append(
        {
            "date": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "script": "scripts/backfill_pcie_confirmed.py (v2, a partir de pcie_query.txt)",
            "note": "preenchido a partir do pcie_query.txt já capturado na campanha original "
            "(nvidia-smi, minutos depois do benchmark, mesma alocacao Slurm) -- nao de uma "
            "releitura de sysfs a frio, que mostrou divergencia real por gerenciamento de "
            "energia do link em GPU ociosa (ver docstring do script)",
        }
    )

    manifest_path.write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    new_digest = sha256(manifest_path)
    update_checksums_entry(campaign_dir, "manifest.json", new_digest)

    print(f"  {campaign_dir.name}: pcie_confirmed preenchido a partir de pcie_query.txt")
    for entry in confirmed:
        print(
            f"    bus_id={entry['bus_id']} "
            f"gen(current/max)={entry['current_link_gen']}/{entry['max_link_gen']} "
            f"width(current/max)={entry['current_link_width']}/{entry['max_link_width']}"
        )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument(
        "--project-root",
        default=".",
        help="Raiz do repositório (default: diretório atual). Deve conter campaigns/.",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Reprocessa mesmo campanhas que já têm pcie_confirmed (para conferência).",
    )
    args = parser.parse_args()

    project_root = Path(args.project_root).resolve()
    campaigns_dir = project_root / "campaigns"
    if not campaigns_dir.is_dir():
        raise SystemExit(f"erro: {campaigns_dir} não existe -- rode a partir da raiz do repo")

    campaign_dirs = sorted(p for p in campaigns_dir.glob("pcad-*-job*") if p.is_dir())
    print(f"Campanhas encontradas: {len(campaign_dirs)}")
    for campaign_dir in campaign_dirs:
        process_campaign(campaign_dir, args.force)

    print("\nConcluído. Rode 'git status' e 'git diff --stat -- campaigns/' para revisar antes de commitar.")


if __name__ == "__main__":
    main()
