#!/usr/bin/env python3
"""Re-confirma (ou preenche pela primeira vez) o campo manifest["pcie_confirmed"]
de todas as campanhas já coletadas para um node físico, lendo o sysfs local
diretamente -- sem re-rodar o benchmark e sem alterar nenhum dado bruto já
coletado (transfer.csv, preflight, checksums de outros arquivos).

Contexto (ver docs/controles-e-limitacoes.md e docs/metricas.md): o campo
"pcie_confirmed" foi introduzido em 2026-09-07 e por isso só existe nas
campanhas coletadas a partir daquela data (lunaris, hype5, draco1, blaise).
As 6 campanhas anteriores (beagle, cidia, grace1, poti2, poti4, tupi3) têm o
mesmo dado real (a geração/largura PCIe do bus_id realmente usado pelo
benchmark), só que registrado de forma manual/menos autodocumentada
(pcie_query.txt bruto, cruzado manualmente pelo pci_bus_id do CSV). Este
script roda a MESMA leitura de sysfs (função read_sysfs_pcie, copiada
verbatim de scripts/coletar_campanha.py para garantir resultado idêntico) em
TODAS as campanhas de um node, homogeneizando o formato -- e servindo também
como reconfirmação para as campanhas que já tinham o campo.

Uso (rodar UMA VEZ POR NODE FÍSICO, com o node alocado via Slurm -- a leitura
de sysfs só enxerga as GPUs do node em que o processo está rodando):

    srun --partition=<partição> --nodelist=<node> --time=00:02:00 \
        python3 scripts/backfill_pcie_confirmed.py --host <node>

Ou, sem --host (detecta o hostname automaticamente via socket.gethostname()):

    srun --partition=<partição> --nodelist=<node> --time=00:02:00 \
        python3 scripts/backfill_pcie_confirmed.py

O script varre campaigns/pcad-<host>-job*/manifest.json (todas as campanhas
já coletadas naquele node físico, sem precisar saber os IDs de job de
antemão) e atualiza cada manifest.json in-place. NÃO toca em transfer.csv,
preflight, nem nos demais arquivos da campanha. Atualiza apenas a linha do
próprio manifest.json em checksums.sha256 (o hash muda porque o conteúdo do
manifesto mudou), preservando os hashes dos demais arquivos exatamente como
estavam.

Idempotente: pode ser rodado quantas vezes for preciso: se um campo
pcie_confirmed já existente bater com a releitura, o script reporta
"confirmado, sem mudança"; se divergir (não deveria acontecer, já que o
hardware físico não muda), o script AVISA explicitamente em vez de
sobrescrever silenciosamente.
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import socket
from pathlib import Path


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as file:
        for block in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def read_sysfs_pcie(bus_id: str) -> dict:
    """Copiado verbatim de scripts/coletar_campanha.py (mesma função, mesmo
    comportamento) para garantir que o resultado deste backfill é idêntico ao
    que teria sido gravado se o campo já existisse desde o início."""
    candidates = [bus_id]
    if bus_id.startswith("0000:"):
        candidates.append(bus_id[len("0000:") :])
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

    return {
        "bus_id": bus_id,
        "sysfs_path": "unavailable",
        "numa_node": "unavailable",
        "current_link_speed": "unavailable",
        "current_link_width": "unavailable",
        "max_link_speed": "unavailable",
        "max_link_width": "unavailable",
    }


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


def process_campaign(campaign_dir: Path) -> None:
    manifest_path = campaign_dir / "manifest.json"
    if not manifest_path.is_file():
        print(f"  aviso: {manifest_path} não existe, pulando")
        return

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    bus_ids = manifest.get("csv_summary", {}).get("pci_bus_ids", [])
    if not bus_ids:
        print(f"  aviso: {campaign_dir.name} não tem csv_summary.pci_bus_ids, pulando")
        return

    old_confirmed = manifest.get("pcie_confirmed")
    new_confirmed = [read_sysfs_pcie(b) for b in bus_ids]

    status = "novo (campo não existia)"
    if old_confirmed is not None:
        if old_confirmed == new_confirmed:
            status = "confirmado, sem mudança"
        else:
            status = "DIVERGIU do valor anterior -- ver detalhes abaixo"

    manifest["pcie_confirmed"] = new_confirmed
    manifest.setdefault("pcie_confirmed_backfill_history", []).append(
        {
            "date": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "script": "scripts/backfill_pcie_confirmed.py",
            "note": "releitura de sysfs para homogeneizar/reconfirmar pcie_confirmed "
            "em todas as campanhas do projeto (mesmo bus_id já usado pelo "
            "benchmark, sem re-executar a campanha)",
            "status": status,
        }
    )

    manifest_path.write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    new_digest = sha256(manifest_path)
    update_checksums_entry(campaign_dir, "manifest.json", new_digest)

    print(f"  {campaign_dir.name}: {status}")
    for entry in new_confirmed:
        print(
            f"    bus_id={entry['bus_id']} "
            f"gen/width atual={entry['current_link_speed']}/{entry['current_link_width']} "
            f"(max={entry['max_link_speed']}/{entry['max_link_width']})"
        )
    if status.startswith("DIVERGIU"):
        print(f"    ATENÇÃO: valor anterior era {old_confirmed}")
        print(f"    valor novo é             {new_confirmed}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--host",
        default=None,
        help="Nome do node físico (ex.: cidia, beagle). Default: hostname atual "
        "(socket.gethostname(), primeiro componente antes do primeiro ponto).",
    )
    parser.add_argument(
        "--project-root",
        default=".",
        help="Raiz do repositório (default: diretório atual). Deve conter campaigns/.",
    )
    args = parser.parse_args()

    host = args.host or socket.gethostname().split(".")[0]
    project_root = Path(args.project_root).resolve()
    campaigns_dir = project_root / "campaigns"

    if not campaigns_dir.is_dir():
        raise SystemExit(f"erro: {campaigns_dir} não existe -- rode a partir da raiz do repo")

    pattern = f"pcad-{host}-job*"
    campaign_dirs = sorted(campaigns_dir.glob(pattern))

    print(f"Host detectado/informado: {host}")
    print(f"Padrão de busca: campaigns/{pattern}")
    print(f"Campanhas encontradas: {len(campaign_dirs)}")
    if not campaign_dirs:
        print(
            "  nenhuma campanha encontrada para este host -- confira se --host "
            "está correto, ou se este node realmente tem campanha coletada"
        )
        return

    for campaign_dir in campaign_dirs:
        process_campaign(campaign_dir)

    print("\nConcluído. Revise as linhas 'DIVERGIU' acima com atenção especial "
          "(não deveria acontecer para hardware físico que não mudou de slot).")


if __name__ == "__main__":
    main()
