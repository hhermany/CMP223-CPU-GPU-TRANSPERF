# Passagem do CMP223 para continuidade

Pedido do autor em26/10/2026: registrar e publicar inclusive o trabalho incompleto, informar o que falta e permitir retomada com Claude. Este documento entrega o estado; não inicia outra coleta ou reconstrução dos artefatos.

## Cópia que deve ser aberta

- **Mac, árvore completa e atual:** `/Users/hhermany/Documents/ChatGPT/CMP223/etapa2-revisada`.
- **GitHub:** `https://github.com/hhermany/CMP223-CPU-GPU-TRANSPERF`, branch **`codex/etapa2-auditoria-2026-10-26`**. `main` ainda contém versão antiga. O commit científico imediatamente anterior a esta passagem é `c9a994b345ced33c881d787d44ab2c782f5921d2`; esta passagem acrescenta documentação/logs, sem alterar o instrumento ou resultados.
- **PCAD, repositório Git de publicação:** `/home/users/hhermany/cmp223-codex-publicacao-20261026.git`, acessível como `hhermany@gppd-hpc.inf.ufrgs.br`. É um repositório bare: contém histórico/branch, não uma pasta de fontes aberta para editar.
- **PCAD, snapshot de execução/dados v3:** `/home/users/hhermany/cmp223-v3-campanhas-20261026T200145Z`. Fonte de execução `3266ab97b5900be84cadc951aaeb2c115c1e99b9`. É anterior às últimas análises locais; não sobrescrever seus arquivos ou interpretar essa pasta como a última revisão inteira.
- **Pasta antiga do VSCode:** `/Users/hhermany/Documents/VS Code/pessoal/CMP223-CPU-GPU-TRANSPERF`, branch `etapa2-metodologia-2026-10-11`, HEAD `e6b9407` na conferência desta passagem. Estava limpa, mas é outra versão. A retomada deve usar a pasta atual acima ou um clone explícito da branch atual.

## Ordem de leitura

1. `historico/PROJETO.json` e `CONTINUAR-AQUI.md`: entradas e estado vigente.
2. `docs/historico/DECISOES-ANTES-DA-APRESENTACAO-ETAPA2.md`: decisões após conferir os arquivos exatos da Etapa1; próxima onda proposta, custos e pontos ainda abertos.
3. `docs/historico/PARECER-CRITICO-ETAPA2-20261026.md`: por que a candidata anterior não foi considerada academicamente pronta.
4. `docs/historico/COMPARATIVO-ETAPAS-1-2-3.md`, `docs/historico/FUNDAMENTACAO-AMOSTRAGEM.md`, `docs/historico/SINCRONIZACAO-AULAS-2026-10-26.md` e `docs/historico/MATRIZ-REQUISITOS-ETAPA2.md`.
5. `manuscript/base-cientifica-v3-20261026/CADERNO.md`: resultados novos, curvas e contrastes; `validation.json` identifica fontes, versões e limites.

## Trabalho preservado e verificações já encerradas

- PDF/PPTX da Etapa1, inclusive os dois arquivos exatos indicados por Henrique, idênticos às cópias preservadas; o Git inteiro do tar tinha documentos antigos divergentes. Não substituir o compromisso apresentado por esses documentos.
- Onze configurações/nove modelos mantidos, incluindo Draco3 e Sirius; grade B10×M2×D2×K4=160 condições. K divide B; o objeto é transferência de memória, sem leitura de arquivos/aplicação na janela.
- Auditoria histórica de38 campanhas v2/153.600 observações encerrada;3.200 médias reconstituídas. Não repetir sem mudança de dados ou pergunta nova.
- Quinze jobs v3 completos/72.000 observações preservados: Cidia8, Sirius3, Saude2, Draco3 dois. Novas curvas de tempo/banda,800 contrastes pareados e diagnósticos de distribuição/ordem, sem excluir extremos ou misturar v2/v3.
- Cidia8 tem160/160 ICs individuais condicionais na meta; Sirius136, Saude72, Draco64. Isso não encerra a campanha formal, não demonstra independência/normalidade e não é justificativa de parada opcional.
- Verificação H2D fortalecida e testes adversariais CUDA/HIP reais preservados; falhas injetadas não provam erros físicos nas cópias históricas.
- Coletor local corrigido para registrar metadados do binário executado. Os quinze manifestos antigos têm rótulo v2 no campo de janela, embora fonte/log/registro do job indiquem v3. Não reescrever os manifestos antigos ou alterar o snapshot de execução para corrigir essa história.
-62 testes passaram na revisão anterior. Evidência e hashes em `docs/historico/validacao-base-20261026/testes.json`; escopo é software, não aprovação científica/humana. Nenhum código mudou nesta passagem.

## O que ficou pela metade, já registrado no Git

1. **Implantação do plano revisto:** o executor/dispatcher ainda segue J8; o plano científico propõe piloto P20/N30. `workflow/revisao-metodo-v3.json` retém novas submissões. Não tirar a retenção para contornar a incompatibilidade. Criar snapshot novo, vincular índices/falhas existentes e conferir parâmetros/seeds/controles/tempo.
2. **Dimensionamento final por host:** ainda sem N/J final fixado para as onze configurações.220 é orçamento proposto de piloto, não número suficiente de jobs finais. Há15 completos e205 por concluir nesse piloto proposto. A próxima onda proposta prioriza12 Cidia e17 Sirius; ainda não submetida. O piloto fica fora da campanha formal separada.
3. **Resultados/relato integrados:** caderno v3 novo já existe; integrar seus resultados e métodos no relato, sem apresentar contagem de trabalho como resposta à pergunta de desempenho. Modelagem quantitativa por regimes/interações e validação por jobs retidos continuam necessárias para a final.
4. **PPT/PDF:** os arquivos atuais `presentation/etapa2/CMP223-Etapa2-Apresentacao-10min.{pptx,pdf}` têm10 páginas, mas continuam em revisão científica/editorial. Não são entrega aprovada. Usar o modelo original cinza/vermelho/Arial/INF mais recente do VSCode;9–10 slides **totais** para10min, sem apêndices. Incorporar métricas principais, DOE/ambiente, histogramas e direção da final, com dados reais/API.
5. **Git de entrega/pacote:** integrar a versão terminada à branch destinada à avaliação ou indicar branch/tag inequívoca, gerar pacote daquele commit e conferir sua reexecução. Os `.tgz` antigos de `../entregas` são versões anteriores; não contêm esta última análise inteira. Não enviar ao Moodle sem pedido específico.

## Dados, arquivos externos e itens fora do Git

Os brutos necessários já estão versionados em `reproducibility/evidence-archives/`, com arquivos SHA256 irmãos:38 campanhas históricas, recortes v3 e timeout Draco. O recorte v3 completo desta análise é `v3-presentation-20261026T2206Z.tar.gz`. Não depende das extrações privadas em `.work` para recuperar os dados.

Ficam fora do Git os diretórios ignorados `.work/`, `.chart-data-*`, `__pycache__/`, `.DS_Store` e `runs/continuity-audit-20261026/` (extração/execução local da auditoria já preservada). Contêm caches, extrações, renderizações, rascunhos e verificações locais; não são a entrada oficial do estudo. Recibos locais de publicação estão também em `../auditoria-20261026/assuncao/`. Nesta passagem foram acrescentados explicitamente os dois pequenos logs Slurm `cidia-833252.out` e `sirius-833253.out`, antes ignorados pela extensão; resultados detalhados desses diagnósticos já estavam rastreados.

Os PDFs originais das aulas continuam em `/Users/hhermany/Downloads/CMP223 - Aulas/`; inventário, hashes, leitura e aplicação das técnicas estão no repositório. A proposta/PPT entregues e o enunciado têm cópias canônicas versionadas. Não confundir arquivos originais externos, caches privados e trabalho científico sem commit.

## Estado operacional e publicação

A última consulta de fila preservada antes desta passagem foi26/10/2026 às20:57BRT, fila vazia. Estado de fila sempre exige consulta nova. Não há monitor/coordenador novo iniciado nesta passagem. Duração integral derivada para próximos jobs N30: Cidia20min, Saude20min, Sirius10min, Draco30min; último Draco foi executado com teto60min e terminou22min41–42s. O teto30min seguinte ainda não foi observado numa nova execução. Não reduzir N ou retirar verificações para caber no Slurm.

O Mac não usou push direto ao GitHub: a rota funcional é um bundle incremental enviado ao PCAD, verificado/importado no bare de publicação, push da mesma branch sem force e `ls-remote` para conferir o hash. A chave SSH GitHub já está configurada nessa rota; não ler/copiar chaves privadas. Não usar o checkout experimental antigo como repositório de publicação.

Uma conferência de arquivos/CI/layout não constitui aprovação acadêmica. A entrega continua em revisão e a interpretação humana requerida pela disciplina permanece pendente.
