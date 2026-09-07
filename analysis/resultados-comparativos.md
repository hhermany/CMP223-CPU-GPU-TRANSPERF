# Resultados comparativos: campanhas formais nas 5 máquinas do laboratório PCAD

## Metodologia
- n=30 repetições, warmup=5, seed=22301, por máquina — justificado em `docs/metricas.md` a partir do cálculo real de CoV/n no piloto (margem de ~8,2x sobre o mínimo estatístico, fórmula de Hoefler & Belli).
- Cada máquina corresponde a um job Slurm formal isolado (`jobs/pcad_transfer_formal.slurm`), com `--gres=gpu:1` e partição dedicada (uma partição por nome de máquina física no cluster PCAD).
- Métrica: throughput (GB/s) de `cudaMemcpy` H2D e D2H, memória host pinned (`cudaMallocHost`), tempo isolado via `std::chrono::steady_clock` (nenhuma alocação/kernel incluído na medição).
- Dados brutos, proveniência completa (git commit, driver, topologia PCIe, `nvidia-smi`, `lscpu`, checksums SHA-256) em `campaigns/<id>/manifest.json` para cada uma das 5 campanhas.
- Script de análise: `analysis/analisar_campanhas.py` (biblioteca padrão do Python apenas). Saída: `analysis/resumo_estatistico.csv` e `analysis/maquinas.json`.

## Achado principal: a configuração real do link PCIe explica a maior parte da variação de throughput de pico

| Máquina | GPU | Link PCIe real (medido via `nvidia-smi`) | Teórico aproximado | H2D medido (256 MiB) | D2H medido (256 MiB) | Eficiência (H2D) |
|---|---|---|---:|---:|---:|---:|
| beagle | GTX 1080 Ti | **Gen2 x8** | ~4,0 GB/s | 3,18 GB/s | 3,41 GB/s | ~80% |
| cidia | RTX 2080 Ti | Gen3 x16 | ~15,75 GB/s | 7,20 GB/s | 7,84 GB/s | ~46% |
| poti2 | RTX 4070 | Gen4 x16 | ~31,5 GB/s | 23,90 GB/s | 26,31 GB/s | ~76% |
| tupi3 | RTX 4090 | Gen4 x16 | ~31,5 GB/s | 23,88 GB/s | 26,25 GB/s | ~76% |
| grace1 | L40S (CPU ARM Grace) | Gen4 x16 | ~31,5 GB/s | 26,51 GB/s | 26,30 GB/s | ~84% |

O link PCIe real de cada GPU foi obtido automaticamente por campanha via `nvidia-smi --query-gpu=...,pcie.link.gen.current,pcie.link.width.current,...` (arquivo `pcie_query.txt` em cada `campaigns/<id>/`) — **não foi assumido a partir da especificação nominal da placa**. Isso revelou que o `beagle`, apesar de a GTX 1080 Ti suportar PCIe 3.0 x16, está fisicamente conectado a um link **Gen2 x8** nessa máquina do laboratório — a causa direta do throughput baixo observado, e exatamente o tipo de efeito de topologia física que motivou o pedido original do professor por medições em hardware real e diverso.

## Observação não totalmente explicada: throughput anômalo no `cidia`

Apesar de o `cidia` ter um link PCIe nominalmente completo (Gen3 x16), sua eficiência de pico (~46-50%) ficou bem abaixo das demais máquinas com link "cheio" (76-84%). Além disso, nas 30 medições de H2D para o tamanho mais sensível a latência (1 KiB), os tempos variaram entre 3,3 ms e 15,8 ms (CoV = 41,9%) — ordens de magnitude maiores e muito mais instáveis do que nas outras 4 máquinas no mesmo tamanho (dezenas a poucas centenas de microssegundos, CoV entre 2% e 13%).

Hipóteses não confirmadas (não investigadas a fundo nesta rodada):
- Gerenciamento de energia do link PCIe (ASPM), causando re-treinamento do link entre transferências isoladas e não saturadas.
- Contenção de recursos com a segunda GPU RTX 2080 Ti presente no mesmo node (não utilizada nesta campanha, mas fisicamente compartilhando o mesmo root complex/chipset).
- Particularidade de topologia ou chipset específica dessa máquina do laboratório.

Optamos por registrar esta observação como uma limitação em aberto, em vez de atribuir uma causa não verificada experimentalmente. Investigação adicional (isolar o node, checar uso concorrente da segunda GPU via `nvidia-smi`/`sacct` no momento exato da coleta, repetir a campanha em horário de baixa contenção) fica como trabalho futuro.

**Atualização (2026-09-07)**: as duas primeiras hipóteses acima agora têm captura direta a partir da
próxima campanha executada — não foi possível aplicar retroativamente às 5 campanhas já concluídas,
porque a coleta delas é anterior a esta mudança. O preflight (`scripts/gpu_transfer_preflight_nvidia.sh`
e, por simetria, `scripts/gpu_transfer_preflight_rocm.sh`) passou a registrar o estado de ASPM
(`lspci -vv`, campo `LnkCtl`) e uma checagem informativa de processos concorrentes na GPU
(`nvidia-smi --query-compute-apps`/`rocm-smi --showpids`) — ver `docs/controles-e-limitacoes.md`. Se a
hipótese de ASPM estiver correta, uma repetição futura da campanha no `cidia` com esses dados deve
mostrar reentreinamento de link (mudança de `current_link_speed` entre medições, ou `LnkCtl` indicando
ASPM ativo) coincidindo com os tempos mais altos e instáveis em 1 KiB.

## Rastreabilidade

Cada linha do resumo estatístico é rastreável ao commit git e ao job Slurm exato que a gerou, via o campo `git.commit` e `campaign_id` no `manifest.json` de cada `campaigns/<id>/`:

| Máquina | Campaign ID | Job Slurm | Commit |
|---|---|---:|---|
| beagle | pcad-beagle-job819583_20260907T003123Z | 819583 | bcde1d2 |
| poti2 | pcad-poti2-job819587_20260907T014231Z | 819587 | d67edb5 |
| cidia | pcad-cidia-job819588_20260907T014340Z | 819588 | a2a14d3 |
| tupi3 | pcad-tupi3-job819589_20260907T014757Z | 819589 | c220166 |
| grace1 | pcad-grace1-job819597_20260907T020311Z | 819597 | 108edd8 |

## Extensão pendente: AMD/ROCm e nós "Tesla"

As 5 máquinas acima são todas NVIDIA. O suporte a GPUs AMD via ROCm/HIP está implementado no benchmark e
no job Slurm (detecção automática de acelerador — ver `docs/objeto-e-escopo.md`), mas nenhuma campanha
formal foi executada em hardware AMD ainda, por falta de acesso a um nó AMD/"Tesla" do PCAD até o momento.

Quando essas campanhas existirem, a extensão desta análise é mecânica: adicionar as novas entradas ao
dicionário `FORMAL_CAMPAIGNS` em `analysis/analisar_campanhas.py` e reexecutar o script — ele já gera
`resumo_estatistico.csv` e `maquinas.json` de forma agregada para qualquer conjunto de campanhas ali
listado, sem exigir mudança de lógica.
