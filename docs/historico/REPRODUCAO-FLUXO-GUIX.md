# Fluxo automático com Guix pack

Engine adicional guix-pack, sem instalar dependências durante a execução. O plano contém caminho eSHA256do descriptor; o worker valida descriptor, tarball, inventário e42.405arquivos/links antes de executarR. Kernel e driversGPU permanecem externos. O ambiente privado é usado na análise, após término da coleta; o benchmark continua nativo.

Planos explícitos para validação: workflow/etapa2-guix-pack-cuda.json e etapa2-guix-pack-hip.json. São pilotosN10,160condições e não dimensionamento formal. Nodescidia/sirius devem ser agendados pela conta autorizada; disponibilidade é definida peloSlurm. A nova rota só deve ser considerada validada após os pacotes de teste, não apenas após submissão.

Na raiz do checkout PCAD, o comando leve é:

    python3 scripts/fluxo_etapa2.py submit --root . --plan workflow/etapa2-guix-pack-cuda.json

Pode ser invocado por um job de submissão curto emSlurm. Coleta e análise são jobs dependentes. Não repetir a submissão para consultar andamento: guardar o identificadorRUN e submission.json. Falhas ficam no pacote e nunca são convertidas em medições válidas. O plano formal continua bloqueado semn_decision.

Cada bateria preserva plano/fontes/diff/identificaçãoGit, logsstdout/stderr/argv/retornos/tempos, journal.jsonl, estado/integridade dos dados, referências do ambiente, inventário do runtime, figuras/caderno, notas e pacote comSHA256. A pasta docs também é copiada para o snapshot de novas baterias, preservando as interpretações conhecidas no momento da submissão. O pacote não duplica o runtime de gigabytes: ele identifica o tarball imutável que deve acompanhar a distribuição final, uma vez só.

O descriptor atual referencia caminhos locais doPCAD; transportar para outra instalação exige restaurar o mesmo tarball, conferir arquivos/links e gerar um descriptor com os novos caminhos, cujo novoSHA deve constar do plano. O teste atual não demonstra instalação automática em qualquer host sem preparação. scripts/preparar_runtime_pack.py aceita --archive, --archive-sha256, --runtime, --output e --extract. A auditoria da extração existente passou no Slurm832064; opção --extract para diretório novo ainda requer validação completa. O hash padrão corresponde ao pack verificado, mas caminhos podem ser informados explicitamente. A restauração recusa sobrescrever diretório existente. Não prometer reprodução física sem hardware equivalente ou byte-identidade de figuras entre versõesR.

Avisos de locale dos shells auxiliares são preservados emstderr. UTF-8noR e incorporação de duas figuras são verificações obrigatórias. Falha em qualquer etapa impedePASSdoengine. Anotações interpretativas devem citar oRUN/campanha/hash; campos de interpretação humana não são preenchidos com conclusões inventadas.

Validação de coleta nova concluída: controlador832059, CUDA832060/832061 e HIP832062/832063;1600linhas/160condições cada, dois pacotes com399arquivos internos conferidos noMac. Status FRESH_CUDA_HIP_COLLECTION_ANALYSIS_PACK_PASS. Isso comprova o caminho de execução em jobs Slurm, sem resolver dimensionamentoN/J ou diagnóstico estatístico.

### Render RMarkdown da Etapa 2 — job 833139

O render mais recente foi executado em job Slurm CPU-only na partição `shared`, nó computacional `draco4`; não requer `guix`, `pandoc` ou `Rscript` no login PCAD ou no Mac. Usou o runtime empacotado e validado por descriptor/hash e uma campanha Tupi4 identificada. O job gerou `caderno.html` e duas figuras incorporadas, com status `PASS` e código de retorno zero. O recibo `manuscript/evidence/rmarkdown-render-20261025-job833139/reproducibility-receipt.json` registra fonte, inputs, ambiente, outputs, logs e limites; `SHA256SUMS` permite verificar todos os artefatos do render.

O escopo é uma reexecução de análise por campanha. Não é uma coleta GPU, não repete o experimento de forma independente e não renderiza de ponta a ponta o relatório final, todas as análises entre jobs, apresentação e pacote da Etapa 3. Portanto, demonstra reprodutibilidade computacional parcial e não o fechamento da reprodutibilidade integral do estudo.
