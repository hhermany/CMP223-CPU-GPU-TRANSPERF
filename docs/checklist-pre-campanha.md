# Checklist de pré-campanha formal

Antes de submeter qualquer campanha formal, verificar:

## Metodologia e parâmetros

- [ ] Níveis de tamanhos definidos e congelados (1 KiB a 256 MiB, razão 4).
- [ ] Número de repetições definido (30) e registrado no manifesto.
- [ ] Warm-up definido (5) e registrado.
- [ ] Seed de randomização definida e registrada.
- [ ] Regra de integridade explícita (OK + PASS/NOT_DIRECTLY_CHECKED com verificação posterior).

## Ambiente e controles

- [ ] GPU exclusiva (sem outras cargas concorrentes).
- [ ] Afinidade de CPU e threads configurada (evitar migração).
- [ ] NUMA: CPU, memória e GPU no mesmo domínio quando possível.
- [ ] Temperatura e clocks da GPU monitorados (sem throttling).
- [ ] Driver e toolkit CUDA (ou ROCm, em nó AMD) registrados (versões exatas).
- [ ] PCIe: geração e largura negociadas registradas via preflight.
- [ ] Acelerador do nó identificado automaticamente pelo job (`ACCELERATOR=cuda|rocm` no log do Slurm) — nenhuma suposição manual sobre qual fabricante a partição tem.

## Código e versionamento

- [ ] Benchmark compilado e testado no nó alocado (`*.cu` com `nvcc`, ou `gpu_transfer_benchmark_hip.cpp` com `hipcc`, conforme o acelerador detectado).
- [ ] Coletor (`coletar_campanha.py`) capturando git commit, branch e estado dirty.
- [ ] Manifesto JSON preenchido com todos os campos obrigatórios.
- [ ] Checksums SHA-256 gerados para todos os artefatos da campanha.

## Preflight

- [ ] Script de preflight correspondente ao acelerador executado (`gpu_transfer_preflight_nvidia.sh` ou `gpu_transfer_preflight_rocm.sh`) e stdout/stderr preservados.
- [ ] PCIe gen/width registrados (ex.: `Gen3 x16`, `Gen4 x8`, etc.).
- [ ] GPU identity (nome, UUID/identificador, driver) registrada.
- [ ] Topologia CPU/GPU/NUMA registrada.
- [ ] Em nó AMD: `gpu_transfer_preflight_rocm.sh` conferido linha a linha contra a versão real de `rocm-smi`/`amd-smi` instalada (flags exatas variam entre versões — ver nota no cabeçalho do script).

## Pós-campanha

- [ ] CSV de transferências validado (todas as linhas com `operation_status == OK`).
- [ ] Integridade verificada (D2H `PASS`, H2D verificado posteriormente).
- [ ] Checksums validados (`sha256sum -c checksums.sha256`).
- [ ] Pacote de evidências gerado (`.tar.gz` com CSV, manifesto, stderr, preflight, checksums).
