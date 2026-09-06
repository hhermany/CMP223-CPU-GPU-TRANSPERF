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
- [ ] Driver e toolkit CUDA registrados (versões exatas).
- [ ] PCIe: geração e largura negociadas registradas via preflight.

## Código e versionamento

- [ ] Benchmark (`*.cu`) compilado e testado localmente.
- [ ] Coletor (`coletar_campanha.py`) capturando git commit, branch e estado dirty.
- [ ] Manifesto JSON preenchido com todos os campos obrigatórios.
- [ ] Checksums SHA-256 gerados para todos os artefatos da campanha.

## Preflight

- [ ] Script de preflight executado e stdout/stderr preservados.
- [ ] PCIe gen/width registrados (ex.: `Gen3 x16`, `Gen4 x8`, etc.).
- [ ] GPU identity (nome, UUID, driver) registrada.
- [ ] Topologia CPU/GPU/NUMA registrada.

## Pós-campanha

- [ ] CSV de transferências validado (todas as linhas com `operation_status == OK`).
- [ ] Integridade verificada (D2H `PASS`, H2D verificado posteriormente).
- [ ] Checksums validados (`sha256sum -c checksums.sha256`).
- [ ] Pacote de evidências gerado (`.tar.gz` com CSV, manifesto, stderr, preflight, checksums).
