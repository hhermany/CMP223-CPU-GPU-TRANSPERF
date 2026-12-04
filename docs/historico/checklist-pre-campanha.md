# Checklist de pré-campanha

Antes de submeter qualquer campanha (piloto ou formal), verificar:

## Metodologia e parâmetros

- [ ] Níveis de tamanhos definidos e congelados (1 KiB a 256 MiB, razão 4).
- [ ] Número de repetições definido para a plataforma-alvo ($N_p$, decidido a
      partir do piloto daquela plataforma — ver `docs/historico/desenho-experimental.md`,
      Tabela de $N$ por plataforma) e registrado no manifesto.
- [ ] Warm-up definido (5) e registrado.
- [ ] Seed de randomização definida e registrada.
- [ ] Regra de integridade explícita: `PASS` por linha D2H; H2D conserva `NOT_DIRECTLY_CHECKED` por linha e requer verificação posterior documentada no log/retorno do job — ver `docs/historico/metricas.md`.

## Ambiente e controles

- [ ] GPU exclusiva: `pcad/executar_campanha_pcad.py` inclui `--exclusive` em
      todo job gerado desde 2026-09-08 (investigação real via `scontrol show
      partition` confirmou 7/9 partições já `OverSubscribe=EXCLUSIVE` por
      padrão e 2/9 — `cidia`, `shared` — `OverSubscribe=NO`; ver
      `docs/historico/controles-e-limitacoes.md`). Para campanhas submetidas pelo
      gerador não há mais nada a confirmar aqui; só marcar este item como
      pendente se o job for submetido por outro caminho (fora do gerador).
- [ ] Afinidade de CPU e threads: controlar quando possível; caso contrário,
      observar e registrar o que o sistema alocou (não presumir controle que
      pode não existir neste cluster).
- [ ] NUMA: controlar (CPU, memória e GPU no mesmo domínio) quando possível;
      caso contrário, observar e registrar a topologia real obtida.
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
