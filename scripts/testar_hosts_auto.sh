#!/bin/bash
# Teste do workload automático numa máquina SEM GPU e SEM Slurm, antes de qualquer job no PCAD.
# Simula: sinfo (tests/hosts_auto/sinfo.txt), squeue, /sys com GPUs, nvcc (g++ sobre um runtime CUDA falso).
# Confere: lista de hosts, escolha por hosts e por partições, recusa de host fora do ar, preparação do snapshot,
# simulação da submissão, um job completo de um HOST NOVO (sem lista e sem referência) e, com um defeito injetado
# (tempo crescendo ao longo do job), que a verificação reprova o job, guarda os dados e pede o job de reposição.
# Uso (da raiz do repositório, com tudo commitado): bash scripts/testar_hosts_auto.sh
set -u
R=$(git rev-parse --show-toplevel); T=$(mktemp -d); F=$R/tests/hosts_auto; falhas=0
ok(){ echo "PASS $1"; }; ruim(){ echo "FAIL $1"; falhas=$((falhas+1)); }
checa(){ if eval "$2"; then ok "$1"; else ruim "$1"; fi; }
NO=$(uname -n)   # o host novo do teste é a própria máquina (o job confere o nome do nó)
sed "s/^vm|/$NO|/" $F/sinfo.txt > $T/sinfo.txt
mkdir -p $T/bin
cat > $T/bin/nvcc <<NV
#!/bin/bash
if [ "\$1" = "--version" ]; then echo "nvcc falso (teste local)"; exit 0; fi
src=""; out=""; while [ \$# -gt 0 ]; do case "\$1" in -o) out=\$2; shift 2;; -ccbin) shift 2;; *.cu|*.cpp) src=\$1; shift;; *) shift;; esac; done
exec g++ -std=c++17 -O1 -Wno-comment -I$F -x c++ "\$src" -o "\$out"
NV
printf '#!/bin/bash\nfor a in "$@"; do [ "$a" = "-w" ] && { echo "$SLURM_JOB_ID"; exit 0; }; done; exit 0\n' > $T/bin/squeue
# sbatch falso: só registra o pedido (a reposição de um job reprovado chama o submetedor de dentro do job)
printf '#!/bin/bash\necho "$@" >> %s/sbatch.log\necho 900099\n' $T > $T/bin/sbatch
chmod +x $T/bin/*
mk(){ d=$T/sys/bus/pci/devices/$1; mkdir -p $d; echo $2 > $d/vendor; echo $3 > $d/class; echo $4 > $d/device; echo $5 > $d/numa_node
      echo "$6" > $d/max_link_speed; echo $7 > $d/max_link_width; echo "2.5 GT/s PCIe" > $d/current_link_speed; echo $8 > $d/current_link_width; }
mk 0000:05:00.0 0x10de 0x030000 0x1b06 0 "8.0 GT/s PCIe" 16 8
mk 0000:42:00.0 0x10de 0x030000 0x1b06 1 "8.0 GT/s PCIe" 16 16
mk 0000:42:00.1 0x10de 0x040300 0x10ef 1 "8.0 GT/s PCIe" 16 16
mkdir -p $T/sys/devices/system/clocksource/clocksource0; echo tsc > $T/sys/devices/system/clocksource/clocksource0/current_clocksource
export CMP223_SINFO_FILE=$T/sinfo.txt PATH=$T/bin:$PATH

echo "== 1. lista de hosts"
python3 $R/scripts/hosts_auto.py listar | tee $T/lista.txt
checa "lista mostra o host novo e esconde o nó sem GPU" "grep -q '^$NO ' $T/lista.txt && ! grep -q gppd-hpc $T/lista.txt"
checa "lista mostra poti2 fora do ar" "grep -q 'poti2 .*down' $T/lista.txt"

echo "== 2. escolha"
cd $R && python3 - "$NO" <<'PY' && ok "escolha por hosts, por partições, auto, e recusa de host fora do ar" || ruim "escolha"
import json, sys
sys.path.insert(0, 'scripts'); import hosts_auto as h
no = sys.argv[1]; d = h.descobrir()
assert h.selecionar({'hosts': ['beagle', no]}, d) == sorted(['beagle', no])
assert h.selecionar({'particoes': ['shared']}, d) == sorted(['draco3', no])
assert 'poti2' not in h.selecionar({'hosts': 'auto'}, d)
try: h.selecionar({'hosts': ['poti2']}, d); raise AssertionError('poti2 aceito')
except SystemExit as e: assert 'poti2' in str(e)
p = h.plataformas({'hosts': ['draco3', no], 'seed_groups': {'draco3': 4}}, d)
assert p['draco3']['partition'] == 'shared' and p['draco3']['seed_group'] == 4 and p[no]['seed_group'] == 5
PY
python3 - <<'PY' && ok "sementes: passo do plano (seed_group_stride) e índice máximo com reposições" || ruim "sementes"
import sys; sys.path.insert(0, 'scripts'); import hosts_auto as h
assert h.semente({'seed_base': 10}, {'seed_group': 2}, 3) == 213                       # planos antigos: passo 100
assert h.semente({'seed_base': 10, 'seed_group_stride': 1000}, {'seed_group': 2}, 3) == 2013
plano = {'J_per_platform': {'grace2': 115}, 'verificacao': {'reposicao_max_frac': 0.25}}
assert h.indice_maximo(plano, 'grace2') == 144                                           # 115 + ceil(28,75)
PY
python3 - <<'PY' && ok "host fora do ar entra só com esperar_fora_do_ar e partição no plano (campanha com os hosts fixos)" || ruim "esperar host fora do ar"
import sys; sys.path.insert(0, 'scripts'); import hosts_auto as h
d = h.descobrir()
plano = {'hosts': ['beagle', 'poti2'], 'platforms': {'poti2': {'partition': 'poti'}}}
try: h.selecionar(plano, d); raise AssertionError('poti2 fora do ar aceito sem esperar_fora_do_ar')
except SystemExit: pass
assert h.selecionar(dict(plano, esperar_fora_do_ar=True), d) == ['beagle', 'poti2']
assert h.plataformas(dict(plano, esperar_fora_do_ar=True), d)['poti2']['partition'] == 'poti'
try: h.selecionar({'hosts': ['poti2'], 'esperar_fora_do_ar': True}, d); raise AssertionError('sem partição aceito')
except SystemExit: pass
PY
python3 - <<'PY' && ok "API pela placa: NVIDIA→CUDA, AMD→HIP; misto só com o do plano (R-004); nenhum recusado" || ruim "API pela placa"
import sys; sys.path.insert(0, 'scripts'); import hosts_auto as h
assert h.backend_detectado([{'vendor': 'nvidia'}]) == 'cuda' and h.backend_detectado([{'vendor': 'amd'}]) == 'hip'
misto = [{'vendor': 'nvidia'}, {'vendor': 'amd'}]
assert h.backend_detectado(misto, 'hip') == 'hip' and h.backend_detectado(misto, 'cuda') == 'cuda'
for g, plano in ((misto, None), ([], None), ([{'vendor': 'nvidia'}], 'hip')):
    try: h.backend_detectado(g, plano); raise AssertionError((g, plano))
    except ValueError: pass
PY
python3 - <<'PY' && ok "J do plano: por host, número único ou só J_default (R-005); sem J recusado" || ruim "J do plano"
import sys; sys.path.insert(0, 'scripts'); import hosts_auto as h
assert h.J_de({'J_per_platform': {'a': 3}, 'J_default': 2}, 'a') == 3 and h.J_de({'J_per_platform': {'a': 3}, 'J_default': 2}, 'b') == 2
assert h.J_de({'J_default': 4}, 'x') == 4 and h.J_de({'J_per_platform': 7}, 'x') == 7
try: h.J_de({}, 'x'); raise AssertionError('sem J aceito')
except SystemExit: pass
PY
python3 - "$T" <<'PY' && ok "preflight: largura do enlace ilegível não aprova, nem com a referência também ilegível (R-002); misto só com backend do plano" || ruim "preflight com campo ilegível"
import json, os, shutil, sys, tempfile
from pathlib import Path
T = Path(sys.argv[1]); s = T/'sys-ilegivel'; shutil.copytree(T/'sys', s)
(s/'bus/pci/devices/0000:05:00.0/current_link_width').unlink()          # campo ilegível na GPU medida
os.environ['CMP223_SYSFS'] = str(s); sys.path.insert(0, 'scripts'); import preflight_host as pf
ref = dict(pf.describe(), gpu_medida='0000:05:00.0')                     # referência também com None
out = Path(tempfile.mkdtemp()); r = pf.preflight(out, 'cuda', ref)
c = {x['checagem']: x['ok'] for x in r['checagens']}
assert c['largura_negociada_igual'] is False and r['ok'] is False, c
d = s/'bus/pci/devices/0000:81:00.0'; d.mkdir()                          # nó misto: acrescenta uma AMD
for k, v in dict(vendor='0x1002', **{'class': '0x030000'}, device='0x744c', numa_node='1', max_link_speed='16.0 GT/s PCIe',
                 max_link_width='16', current_link_speed='16.0 GT/s PCIe', current_link_width='16').items(): (d/k).write_text(v)
assert {x['checagem']: x['ok'] for x in pf.preflight(out, 'cuda', None)['checagens']}['fabricante_coerente_com_backend'] is False
assert {x['checagem']: x['ok'] for x in pf.preflight(out, 'cuda', None, backend_do_plano=True)['checagens']}['fabricante_coerente_com_backend'] is True
PY

echo "== 3. preparação e simulação da submissão"
python3 - "$T" <<'PY'
import json, hashlib, sys
from pathlib import Path
T = Path(sys.argv[1]); sha = lambda f: hashlib.sha256(open(f, 'rb').read()).hexdigest()
p = dict(schema_version=1, phase='diagnostic', formal_authorized=False, campaign='CMP223-TESTE-LOCAL', protocol='completion-sync-v3-integrity',
         label_prefix='local', job_prefix='cmp223-l-', registry='registro-teste-local.jsonl', N=30, warmup=5, warmup_rounds=2,
         B_bytes=[1024, 4096, 65536], seed_base=9900000, seed_groups={'beagle': 5, 'draco3': 4}, J_per_platform={}, J_default=1,
         validation_nodes={'cuda': 'cidia', 'hip': 'sirius'}, validation_snapshot=str(T/'valid'),
         walltime=dict(seconds_by_node={}, provisional_unmeasured_seconds=1800, extra_job_seconds=300),
         controls={}, preflight=dict(reference='workflow/hosts-referencia.json'),
         verificacao=dict(json.load(open('workflow/piloto-aquecimento-20261122.json'))['verificacao'], graficos=False, reposicao_max_frac=1),
         extra_files=['scripts/verificar_medidas.py', 'workflow/hosts-referencia.json'])
(T/'plano.json').write_text(json.dumps(p)); (T/'lib.json').write_text(json.dumps(dict(submissions_allowed=True, formal_campaign_hold=True)))
for no, be, src in (('cidia', 'cuda', 'benchmark/v3/gpu_transfer_benchmark.cu'), ('sirius', 'hip', 'benchmark/v3/gpu_transfer_benchmark_hip.cpp')):
    d = T/'valid'/'validation'/('validation-' + no); d.mkdir(parents=True)
    (d/'result.json').write_text(json.dumps(dict(backend=be, all_passed=True, source_sha256=sha(src))))
PY
# o plano e a liberação do teste entram num clone temporário (a preparação exige tudo commitado)
git clone -q $R $T/repo && cp $T/plano.json $T/repo/workflow/teste-local.json && cp $T/lib.json $T/repo/workflow/liberacao-teste-local.json
(cd $T/repo && git add -A && git -c user.email=t@t -c user.name=t commit -qm teste)
cd $T/repo && python3 scripts/preparar_snapshot_piloto_v3.py . $T/run --plan workflow/teste-local.json --release workflow/liberacao-teste-local.json --hosts beagle,draco3,$NO > /dev/null
checa "hosts.json no snapshot, com hash, com a escolha" "python3 -c \"import json;s=json.load(open('$T/run/source.json'));h=json.load(open('$T/run/hosts.json'));assert 'hosts.json' in s['files'] and sorted(h['plataformas'])==sorted(['beagle','draco3','$NO'])\""
python3 $T/run/scripts/submeter_piloto_v3.py --root $T/run --dry-run > $T/dry.json
checa "simulação submete os 3 hosts escolhidos" "python3 -c \"import json;d=json.load(open('$T/dry.json'));assert sorted(x['node'] for x in d['new'])==sorted(['beagle','draco3','$NO'])\""

echo "== 4. job completo do host novo (sem referência), com /sys e CUDA falsos"
( export CMP223_SYSFS=$T/sys SLURM_JOB_ID=900001 SLURM_ARRAY_TASK_ID=1 SLURM_JOB_PARTITION=novo
  cd $T && timeout 1200 python3 run/scripts/executar_piloto_v3.py --plan run/workflow/teste-local.json --node $NO > job.out 2> job.err ); rc=$?
checa "job terminou sem erro (rc=$rc)" "[ $rc -eq 0 ]"
J=$(ls -d $T/run/results/$NO/*/ 2>/dev/null | head -1)
python3 - "$J" <<'PY' && ok "resultado: CUDA detectado, referência criada, GPU 05:00 em todas as linhas, aquecimento separado, semente" || { ruim "resultado do job"; tail -20 $T/job.err; }
import csv, glob, json, sys
J = sys.argv[1]; r = json.load(open(J + 'result.json')); pf = json.load(open(J + 'preflight.json'))
assert r['backend'] == 'cuda' if 'backend' in r else json.load(open(J + 'IDENTIFICACAO.json'))['backend'] == 'cuda'
assert json.load(open(J + 'referencia-criada.json'))['gpu_medida'] == '0000:05:00.0'
c = glob.glob(J + 'campaigns/*/transfer.csv')[0]; rows = list(csv.DictReader(open(c)))
assert {x['pci_bus_id'].lower() for x in rows} == {'0000:05:00.0'} and all(int(x['repetition']) >= 1 for x in rows)
w = list(csv.DictReader(open(c.replace('transfer.csv', 'warmup-rounds.csv')))); assert w and all(int(x['repetition']) <= 0 for x in w)
assert r['seed'] == 9900000 + 1 + 100 * 6, r['seed']   # host novo: grupo 6, o próximo livre depois de 5
assert all(c['ok'] or c['checagem'] in ('compilador_presente',) for c in pf['checagens']), pf['checagens']
v = r['verificacao']   # verificação rodou e gravou a decisão coerente com os próprios números
assert v['reprovado'] == (v['R1_frac'] > 0.10 or bool(v['R2'])), v
# Sem assert de aprovação: o CUDA falso copia na CPU de um nó compartilhado, e a deriva real dessa CPU pode reprovar o
# job (no PCAD, bali2 em 22/11: 23% das condições com tendência). Job limpo controlado: tests/verificacao/.
PY
A=$(ls $T/run/archives/*/*.tar.gz 2>/dev/null | head -1)
checa "pacote .tar.gz com .sha256 válido" "[ -n '$A' ] && (cd \$(dirname $A) && sha256sum -c \$(basename $A).sha256 >/dev/null)"


rm -f $T/sbatch.log   # a parte 5 confere só o pedido de reposição dela
echo "== 5. defeito injetado: o tempo cresce ao longo do job; a verificação tem de reprovar e pedir reposição"
cd $T/repo && python3 scripts/preparar_snapshot_piloto_v3.py . $T/run2 --plan workflow/teste-local.json --release workflow/liberacao-teste-local.json --hosts $NO > /dev/null
( export CMP223_SYSFS=$T/sys SLURM_JOB_ID=900002 SLURM_ARRAY_TASK_ID=1 SLURM_JOB_PARTITION=novo CMP223_FAKE_TENDENCIA=10
  cd $T && timeout 1200 python3 run2/scripts/executar_piloto_v3.py --plan run2/workflow/teste-local.json --node $NO > job2.out 2> job2.err ); rc=$?
checa "job com defeito terminou e se registrou (rc=$rc)" "[ $rc -eq 0 ]"
J2=$(ls -d $T/run2/results/$NO/*/ 2>/dev/null | head -1)
python3 - "$J2" <<'PY' && ok "verificação reprovou o job por R1 (tendência), com a decisão gravada em verificacao.json e result.json" || { ruim "verificação do job com defeito"; tail -20 $T/job2.err; }
import json, sys
J = sys.argv[1]; r = json.load(open(J + 'result.json')); v = json.load(open(J + 'verificacao.json'))
assert r['verificacao']['reprovado'] is True and r['verificacao']['R1'] is True, r['verificacao']
assert v['frac_tendencia'] >= 0.9 and v['reprovado'] is True   # bem acima da deriva do nó (até ~25%)
print('  R1_frac =', v['R1_frac'], '| frac_tendencia =', v['frac_tendencia'])
PY
A2=$(ls $T/run2/archives/*/*.tar.gz 2>/dev/null | head -1)
checa "dados do job reprovado guardados: pacote .tar.gz com .sha256 válido e registro" "[ -n '$A2' ] && (cd \$(dirname $A2) && sha256sum -c \$(basename $A2).sha256 >/dev/null) && grep -q reprovado $T/run2/registro-teste-local.jsonl"
checa "reposição pedida: sbatch do índice 2 no mesmo host" "grep -q -- '--array=2 ' $T/sbatch.log && grep -q -- '--nodelist=$NO ' $T/sbatch.log"
[ -f $T/sbatch.log ] && sed 's/ --wrap .*//' $T/sbatch.log | sed 's/^/  sbatch /'
for s in run run2; do
  checa "decisão reproduzível: reverificar_campanha.py refaz a decisão gravada em $s" "python3 $R/scripts/reverificar_campanha.py $T/$s | tee -a $T/rev.txt | grep -q REVERIFICACAO_OK"
done
sed 's/^/  /' $T/rev.txt
# R-006: um job completo sem decisão gravada num plano com verificação tem de fazer a reverificação falhar
cp -r $T/run2 $T/run3 && python3 - "$T/run3" <<'PY'
import json, glob, sys
f = glob.glob(sys.argv[1] + '/results/*/*/result.json')[0]; r = json.load(open(f)); r.pop('verificacao'); json.dump(r, open(f, 'w'))
PY
checa "reverificação falha quando um job completo não tem decisão gravada (R-006)" "! python3 $R/scripts/reverificar_campanha.py $T/run3 > $T/rev3.txt && grep -q SEM_DECISAO $T/rev3.txt"

echo "== 6. nó ARM (como a grace2): o pacote R não roda; o job mede, decide e termina, e o gráfico fica adiado"
python3 - $T/repo/workflow/teste-local.json <<'PY'
import json, sys; p = json.load(open(sys.argv[1])); p['verificacao']['graficos'] = True; json.dump(p, open(sys.argv[1], 'w'))
PY
(cd $T/repo && git add -A && git -c user.email=t@t -c user.name=t commit -qm 'teste parte 6: graficos ligados')
cd $T/repo && python3 scripts/preparar_snapshot_piloto_v3.py . $T/run4 --plan workflow/teste-local.json --release workflow/liberacao-teste-local.json --hosts $NO > /dev/null 2>&1 || ruim "preparação da parte 6"
( export CMP223_SYSFS=$T/sys SLURM_JOB_ID=900004 SLURM_ARRAY_TASK_ID=1 SLURM_JOB_PARTITION=novo CMP223_ARCH=aarch64
  cd $T && timeout 1200 python3 run4/scripts/executar_piloto_v3.py --plan run4/workflow/teste-local.json --node $NO > job4.out 2> job4.err ); rc=$?
checa "job no nó ARM terminou (rc=$rc), com decisão gravada e gráfico adiado" "[ $rc -eq 0 ] && python3 -c \"import json,glob;r=json.load(open(glob.glob('$T/run4/results/*/*/result.json')[0]));v=r['verificacao'];assert v['graficos'].startswith('adiado') and 'reprovado' in v\" && ls $T/run4/results/*/*/verificacao-graficos.args.json > /dev/null"

echo; [ $falhas -eq 0 ] && echo "TESTE_HOSTS_AUTO_OK" || echo "TESTE_HOSTS_AUTO_FALHOU ($falhas)"
rm -rf $T; exit $falhas
