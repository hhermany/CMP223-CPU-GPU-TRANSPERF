# Passagem para outra IA: estado do projeto em 04/11/2026

Projeto: CMP223 (PPGC/UFRGS, Prof. Lucas Mello Schnorr), Henrique Hermany. Medição do custo de cópias RAM ↔ GPU
(cudaMemcpy/hipMemcpy) em 11 configurações do PCAD. Repositório: branch `etapa3`. Este documento substitui
`docs/PASSAGEM-OUTRA-IA-20261102.md`. **Atualização de 05/11:** ver `docs/NOTA-CONTINUACAO-IA-20261105.md`.

## Regras do autor (obrigatórias)

1. **Pergunta de pesquisa literal, sem alteração:** "Como o custo da transferência RAM→GPURAM varia com o tamanho do
   buffer, o modo da memória host e a granularidade das cópias nas plataformas do PCAD, e como esse comportamento se
   compara à direção inversa?"
2. **Termos da Etapa 1 (`proposal/etapa1/`):** tamanho total B; memória host M (pageable; pinned/page-locked); direção D;
   granularidade K; throughput efetivo (não "banda"); janela cronometrada; η_link = BW / BW_PCIe,ref; replicações;
   meia-largura relativa do IC95%; resultado do serviço. Toda mudança em relação à Etapa 1 precisa ser declarada e
   justificada (tabela de desvios no relatório, Seção 4).
3. **Número só de script versionado.** Afirmação só com evidência num arquivo do repositório. Coleta nova só com plano e
   previsão commitados antes, e só com autorização do autor.
4. **PCAD:** edições, commits e push só no PCAD (`~/cmp223-etapa3`); o Mac só recebe (bundle). Nada instalado no nó de
   acesso; nenhum benchmark no nó de acesso; tudo via Slurm e Guix. Usar só as GPUs alocadas ao job. Repositório privado.
   Publicação externa (Zenodo, Moodle) só com instrução do autor.
5. **Texto e slides:** português acadêmico, claro e humano, sem estilo telegráfico; cada sigla, símbolo ou número
   explicado para quem nunca viu o trabalho.

## Onde está cada coisa

| O quê | Onde |
|---|---|
| Índice dos documentos vigentes | `docs/INDICE-ETAPA3.md` |
| Auditoria contra o enunciado (achados e correções) | `docs/AUDITORIA-ETAPA3-20261104.md` |
| Enunciado e checklist de gráficos | `manuscript/references/Projeto-requisitos.pdf`, `checklist-graficos-recebido.pdf` |
| Relatório final (ACM acmart v2.14) | `report/relatorio.tex`, `report/sections/`; tabelas e figuras geradas por script |
| Resposta à pergunta | relatório, Seção 5.1; tabela gerada por `analysis/sintese_resposta.py` |
| Deck da Etapa 2 (10 slides) | conteúdo em `scripts/deck_etapa2_conteudo.py`; gerador `scripts/montar_deck_etapa2.py`; saída `presentation/etapa2-final/CMP223-Etapa2-Apresentacao.pptx` |
| Deck da Etapa 3 (10 slides) | `scripts/montar_deck_etapa3.py` (reaproveita o conteúdo da Etapa 2); saída `presentation/etapa3/` |
| Cadernos RMarkdown | `manuscript/etapa3-formal/{caderno,modelos,resposta/caderno,complementares}/*.html` |
| Dados brutos | `dados/campanhas/`, `dados/diagnosticos/` (integridade: `python3 scripts/verificar_dados_git.py .`) |
| Reconstrução a partir dos dados | `sbatch scripts/reconstruir_resultados.sbatch`; última: `reproducibility/reconstrucao/RELATORIO-835381.txt` (commit e296d4b: 71 idênticos, 2 idênticos exceto metadados, 1 diferente, o `auditoria-saidas.json`, desatualizado em relação ao teste do Cidia e regenerado em seguida; 0 não regenerados) |
| Como reproduzir | `reproducibility/README.md`, seção "Etapa 3" |
| Pacote de entrega | `scripts/empacotar_etapa3_final.sbatch` (Etapa 2: `scripts/empacotar_etapa2_final.sbatch`) |

## Estado

- **Concluído:** piloto (220 jobs), campanha formal (442 jobs, meta em 1.750 de 1.760 condições), replicação,
  validação cruzada, NUMA, Lunaris, cópia pela CPU, auditoria do enlace (10 de 11 hosts), análises de robustez
  (Holm, validação sem um tamanho, interações, η_link por condição, bootstrap), resposta à pergunta, auditoria
  contra o enunciado, decks das Etapas 2 e 3.
- **Cidia, 04/11:** limite de ~50% do enlace localizado no motor de cópia: duas GPUs juntas dão 1,9 vez uma; um kernel
  lendo a memória do host chega a 11,7 GB/s contra 7,9 da cópia; no controle (Poti2), 1,00 vez
  (`diagnosticos/cidia-concorrencia-20261104/RESULTADO.md`). Candidato: MaxReadReq, só legível por root; o autor
  pediu a leitura aos administradores em 04/11 (`lspci -vvv` de af:00.0 e d8:00.0).
- **Saude:** fora do ar desde 03/11, 12:36; em 05/11 reiniciou com registro inválido no Slurm (DOWN+INVALID_REG), ainda inutilizável. Auditoria do enlace e cópia pela CPU desse host
  declaradas como não feitas; o job 835052 fica na fila.

## Pendências

| Pendência | Quem |
|---|---|
| Declaração pessoal na seção de IA (bloco azul `\rascunho`) | autor |
| Publicar no Zenodo e substituir o `\acompletar` do DOI (o pacote precisa ser gerado de novo) | autor decide |
| Compilar no Overleaf e conferir o PDF (não há LaTeX no PCAD nem no Mac); commitar em `report/relatorio.pdf` | autor |
| Enviar a Etapa 2 ao Moodle até 08/11/2026; apresentações em 09 e 11/11 | autor |
| Interpretar a resposta dos administradores sobre o Cidia | IA, quando chegar |
| Gerar de novo os zips do Overleaf (`python3 scripts/empacotar_overleaf.py`, depois do commit) | IA |

## Comandos usados no PCAD

- Uma conexão SSH reaproveitada: `ssh -o ControlMaster=auto -o ControlPath=~/.ssh/cm-%C -o ControlPersist=60m pcad`.
- Push: `GIT_SSH_COMMAND="ssh -i ~/.ssh/id_ed25519_cmp223_github -o IdentitiesOnly=yes" git push origin etapa3`.
- Commits: autor `Henrique Hermany <hhhermany@gmail.com>`.
- Figuras: `sbatch workflow/figuras-relatorio.sbatch`; caderno de modelos: `sbatch workflow/caderno-etapa3-modelos.sbatch`.
- Evitar o nó draco6 nos renders (travou em 04/11): `sbatch --exclude=bali2,draco6 ...`.
