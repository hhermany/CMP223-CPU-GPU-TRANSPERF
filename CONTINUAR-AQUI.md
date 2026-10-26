# Continuar o CMP223 nesta cópia

Esta é a cópia Git separada preparada para Henrique em 26/10/2026. Branch: `codex/etapa2-auditoria-2026-10-26`. O checkout que está em execução no VS Code não foi alterado por esta revisão.

Leia `AGENTS.md`, `docs/RETOMADA-VERIFICADA-2026-10-26.md` e `workflow/escopo-etapa2.json`. Eles preservam as 11 plataformas prometidas, incluindo Draco e Sirius, e ligam as decisões aos dados. Os insumos das 38 campanhas estão congelados em `runs/continuity-audit-20261026/inputs/`, com origem e hashes registrados.

Já concluído: confronto com PDF/PPTX entregues e tag Git; 153.600 linhas auditadas; 3.200 médias da base principal reconstruídas; correção do dimensionador e de instruções que retiravam hosts; verificador de escopo; suíte completa de 43 testes passou. Três tabelas foram reproduzidas byte a byte.

Próximo trabalho: avaliar a elegibilidade e dependência entre coortes por plataforma e testar a força da validação H2D antes de qualquer alteração versionada do instrumento. Usar isso para justificar N/J e apenas as medições faltantes. A Etapa 2 registra progresso, emendas e limitações; a campanha formal ainda não foi aprovada. O PPTX existente veio da outra execução; suas fontes de escopo foram corrigidas aqui e sua regeneração/revisão continua pendente.

Para conferir o escopo: `python3 scripts/verificar_escopo_etapa2.py --repo . --escopo workflow/escopo-etapa2.json`.

Para reexecutar a auditoria em uma saída nova: `python3 scripts/auditar_continuidade.py --repo . --frozen-inputs runs/continuity-audit-20261026/inputs --out runs/continuity-audit-20261026/replay-novo`.

As alterações estão disponíveis no diff local para revisão. Não houve commit/push desta revisão nem envio ao Moodle.
