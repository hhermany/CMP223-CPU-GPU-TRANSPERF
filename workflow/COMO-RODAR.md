# Como rodar uma campanha em qualquer host do PCAD

Nenhum host fica escrito à mão no código. O workload descobre os hosts no Slurm, mostra a lista e o autor escolhe. Daí
em diante ele decide tudo sozinho em cada nó e registra cada decisão junto dos dados.

## 1. Ver os hosts disponíveis

```
python3 scripts/hosts_auto.py listar
```

Mostra os nós com GPU no ar (nó, partições, GPUs pelo gres, estado) e os nós fora do ar, com o motivo. Só lê o Slurm
(`sinfo`); não aloca nada.

## 2. Escolher onde rodar

No plano (`workflow/<campanha>.json`), uma das formas:

- `"hosts": ["beagle", "blaise"]`: nós escolhidos;
- `"particoes": ["tupi", "poti"]`: todos os nós com GPU no ar dessas partições;
- `"hosts": "auto"`: todos os nós com GPU no ar.

Também dá para escolher na hora, sem mudar o plano: `--hosts beagle,blaise` ou `--particoes tupi,poti` na preparação
(passo 3). A escolha fica registrada no `hosts.json` do snapshot.

Um nó escolhido que está fora do ar ou não existe no Slurm faz a preparação parar com o motivo, antes de qualquer
submissão.

O plano só precisa fixar o que é decisão do estudo: N, J (`J_per_platform` por host, um número único, ou só
`J_default`; R-005), passadas de
aquecimento, sementes e verificação. Partição, grupo de semente de um host novo e backend saem da descoberta.

## 3. Preparar e conferir, sem submeter

```
python3 scripts/preparar_snapshot_piloto_v3.py . <pasta-nova> --plan <plano> --release <liberação> [--hosts ... | --particoes ...]
python3 <pasta-nova>/scripts/submeter_piloto_v3.py --root <pasta-nova> --dry-run
```

A preparação grava no snapshot, com hash:
- `hosts.json`: a descoberta do Slurm naquele momento, a escolha e a configuração resolvida de cada host, com a origem
  de cada valor (plano, sinfo ou novo).
- As validações funcionais de CUDA e HIP; o fonte medido tem de ser o validado.

O `--dry-run` mostra os jobs que seriam submetidos e o tempo pedido.

## 4. Submeter

```
python3 <pasta-nova>/scripts/submeter_piloto_v3.py --root <pasta-nova>
```

Cada job, ao começar, põe o próximo do mesmo host na fila. Um job por host por vez, com nó exclusivo.

## O que cada job decide sozinho no nó (`scripts/executar_piloto_v3.py`, `scripts/preflight_host.py`)

1. **GPUs:** lidas do sistema (sysfs), com fabricante, modelo, endereço PCI, NUMA e enlace (geração e largura).
2. **API:** NVIDIA → CUDA (`nvcc`); AMD → HIP (`hipcc`). Se o plano fixou o backend e ele não bate, o job para. Nó com
   GPUs dos dois fabricantes exige o backend no plano (`"backend"` do host); com ele, mede a GPU desse fabricante
   (R-004, coberto por `scripts/testar_hosts_auto.sh`).
3. **Validação:** usa a validação funcional do mesmo backend; o fonte compilado tem de ter o mesmo hash.
4. **GPU a medir:**
   - host conhecido: a da referência (`workflow/hosts-referencia.json`), a mesma das campanhas anteriores;
   - host novo: a primeira GPU do fabricante pelo endereço PCI. A referência é criada no próprio job
     (`referencia-criada.json`) e depois incorporada por `scripts/montar_referencia_hosts.py`.
5. **Checagem antes de medir:**
   - GPU presente, fabricante coerente com a API, compilador presente;
   - nó exclusivo, sem job de outro usuário;
   - hardware igual à referência e clocksource legível;
   - campo obrigatório ilegível (por exemplo, a largura do enlace) nunca aprova, nem quando a referência também está
     ilegível (R-002).
   Se algo falhar, o job não mede e registra o motivo.
6. **Inventário do host:** `lscpu`, `lstopo`, `lspci`, `lsmem`, `lsmod`, `numactl`, `nvidia-smi` ou `rocm-smi`,
   `ldd` do binário e ambiente sem credenciais.
7. **Medição:**
   - GPU fixada por `--pci-bus-id` e conferida em todas as linhas;
   - passadas de aquecimento só em `warmup-rounds.csv`;
   - ordem aleatória com semente registrada.
8. **Verificação R1/R2 e gráficos em R no fim do job.** O pacote `.tar.gz` sai com o seu `.sha256`.
   - Job reprovado: fica guardado e marcado, e o próprio job pede a reposição no mesmo host.
   - Regras e provas: `docs/regras/verificacao-dos-jobs.md`.

## Depois da campanha: refazer as decisões

```
python3 scripts/reverificar_campanha.py <pasta-nova>
```

Refaz a decisão de cada job a partir dos dados guardados. Tem de terminar em `REVERIFICACAO_OK`.

## Teste local, antes de qualquer job no PCAD

`scripts/testar_hosts_auto.sh` roda o fluxo inteiro numa máquina sem GPU, com Slurm, `/sys` e CUDA falsos:
descoberta, lista, escolha, preparação, simulação da submissão, um job completo de um host novo e um job com
defeito injetado, que tem de ser reprovado e reposto.

`tests/verificacao/testar_verificacao.py` prova as regras R1/R2 com dados sintéticos de defeito conhecido.

Toda mudança no workload passa pelos dois antes de ir para o PCAD.
