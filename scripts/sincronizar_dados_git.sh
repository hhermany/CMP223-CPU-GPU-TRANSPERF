#!/usr/bin/env bash
# Copia para o Git tudo o que estava só no PCAD (02/11/2026). Roda na raiz de ~/cmp223-etapa3.
set -euo pipefail
cd ~/cmp223-etapa3
D=dados/campanhas; mkdir -p $D
for c in ~/cmp223-etapa3-piloto-runs/* ~/cmp223-etapa3-runs/*; do
  n=$(basename $c)
  if [ "$n" = inspecao ]; then
    mkdir -p $D/inspecao-xval-20261101 && cp -a $c/. $D/inspecao-xval-20261101/; continue
  fi
  mkdir -p $D/$n
  cp -a $c/archives $D/$n/
  cp -a $c/registro-*.jsonl $c/CAMPANHA.json $c/source.json $D/$n/
  [ -d $c/validation ] && cp -a $c/validation $D/$n/
  [ -d $c/workflow ] && cp -a $c/workflow $D/$n/
done
# Ambiente de análise (pack Guix 832008): receita e identidade; o tarball (502 MB) vai para o Zenodo
P=~/cmp223-preflight-819298/repo/CMP223-CPU-GPU-TRANSPERF/environments
G=reproducibility/guix-pack-832008; mkdir -p $G
cp $P/guix-isolated-830422/{bootstrap-channels.scm,analysis-manifest.scm,analysis-pack-path.txt,analysis-runtime.tar.gz.sha256} $G/
cp $P/guix-analysis-descriptor-832024/environment.json $G/
cp $P/guix-pack-extracted-832008/gnu/store/hmf0asvwl9pwlmsr2410absk439m42xm-profile/manifest $G/profile-manifest-interno.scm
# Validações de backend e logs do diretório antigo do Codex, ainda sem versão
E=reproducibility/evidence-archives; N=codex-preflight-validacoes-e-logs-20261027
(cd ~/cmp223-preflight-819298/repo/CMP223-CPU-GPU-TRANSPERF && git status --porcelain | awk '{print $2}' | grep -v -E '^(environments|results)/' > /tmp/cmp223-lista.txt && tar --sort=name -czf ~/cmp223-etapa3/$E/$N.tar.gz -T /tmp/cmp223-lista.txt) && rm -f /tmp/cmp223-lista.txt
(cd $E && sha256sum $N.tar.gz > $N.tar.gz.sha256)
du -sh dados $G $E/$N.tar.gz
