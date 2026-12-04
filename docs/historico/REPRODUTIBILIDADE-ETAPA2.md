> Atualização de 26/10: a candidata revisada acrescenta reexecução Python das 33 figuras e do balanço numérico, reconstrução de 3.200 médias e comparação de seis séries nativas do PPTX. Executar `python3 scripts/reproduzir_candidata_etapa2.py --out DESTINO_NOVO`. O novo empacotador valida esses passos após extrair o `.tgz`. Não reexecuta todo R histórico nem repete medições físicas. Recibos em `docs/historico/entrega-revisada-20261026/`; os escopos históricos abaixo continuam identificados.

# Reprodutibilidade demonstrada na Etapa 2

## O que significa reproduzir este experimento

Na prática, outra pessoa deve conseguir seguir o protocolo, reconstruir as condições e repetir as medições em uma GPU compatível; depois, deve conseguir refazer a análise a partir dos dados brutos e conferir tabelas, figuras e conclusões. A repetição física não promete números idênticos entre máquinas ou execuções. Ela exige o mesmo protocolo documentado, recursos equivalentes e critérios para decidir quais medições são válidas.

A reexecução da análise e a repetição da coleta são etapas diferentes. A primeira parte de dados já registrados; a segunda mede novamente o hardware. A rastreabilidade — commits, hashes e logs — mostra de onde vieram os arquivos, mas sozinha não prova nenhuma das duas.

## O que o conteúdo do curso pede aqui

Aula 13 apresenta o experimento em duas fases: automatizar desenho e coleta registrando plataforma, software, dados e tentativas; depois tornar a análise reexecutável e ligar dados brutos, transformações, tabelas/figuras e interpretação. Neste projeto, esse caminho é rastreável, mas a análise foi reexecutada só para uma campanha e a coleta não foi repetida de forma independente.

## Evidências disponíveis

- **Rastreabilidade da coleta:** planos, fatores/parâmetros, seed e ordem, fontes e diffs, snapshots de árvores sujas, identificação do nó/GPU/software, comandos, retornos, logs, CSVs e hashes são preservados por campanha. O snapshot inteiro e os hashes são necessários quando a árvore estava suja; o commit identificado na campanha não descreve sozinho o fonte executado.
- **Reexecução analítica:** job Slurm **833139**, na partição `shared`, nó computacional `draco4`, reexecutou `analysis/etapa2.R` e renderizou `analysis/etapa2.Rmd` no runtime Guix/R fixado, usando **uma campanha Tupi4** (job de coleta 833110, campanha `pcad-tupi4-job833110_20261025T171018Z`). O processo foi CPU-only, retornou zero e gerou o HTML e duas figuras incorporadas. R, pacotes, inputs, outputs, logs e hashes constam em `manuscript/evidence/rmarkdown-render-20261025-job833139/reproducibility-receipt.json` e `SHA256SUMS`.
- **Conferência numérica anterior:** o caminho Guix/R reconstruiu 17 tabelas e conferiu 1.656 hashes; Python/NumPy verificou independentemente 3.200 médias e 8.640 predições retidas. São verificações sobre as análises identificadas nesses registros, não uma nova coleta física.

## Limite da afirmação

O job 833139 demonstra reexecução computacional de uma análise por campanha. Não repete a coleta RAM–GPU; não é uma repetição independente em nova alocação; não roda todas as campanhas, análises entre jobs, texto final e slides de ponta a ponta; e não valida premissas, ausência de confundimento, estabilidade térmica/PCIe nem generalização. A etapa pode ser chamada de **parcialmente reprodutível computacionalmente, com rastreabilidade forte e reexecução demonstrada em um recorte**. A reprodução integral e a repetibilidade física ainda não estão demonstradas.

A limitação estatística reforça a distinção: a calibração suplementar tem J=1 por nó. N=30 observações dentro daquele job não estima variabilidade entre jobs. Na base revisada principal, seis nós têm J=3; nenhum atinge semilargura relativa de IC95% ≤5% em todas as 160 condições. Logo, reexecutar código não equivale a atingir a precisão nem a validar cientificamente todo resultado.

## O que falta para a Etapa 3

Fechar e pré-especificar o estimando, unidade de replicação, dependência, N/J, critério de validade e precisão; obter os recursos que faltam; executar uma campanha aprovada com replicação suficiente; refazer a análise final do conjunto inteiro; reconstruir pacote e artefatos desde os dados identificados; e revisar criticamente os resultados e interpretações. Fixar Guix ajuda a repetir a análise, mas kernel, driver, GPU e estado físico permanecem fora desse ambiente.


## Insumos da auditoria preservados no Git — 26/10/2026

O arquivo `reproducibility/evidence-archives/continuity-inputs-38-campaigns-20261026.tar.gz` conserva os 38 conjuntos congelados utilizados pela auditoria de continuidade: CSV, fonte, manifesto e stderr por campanha. SHA256: `d91ef6d0a3aafd4ebc042e29a328fade7bdef7c08f60d8464343c6364699cbfd`. Os 152 arquivos foram conferidos contra `docs/historico/auditoria-continuidade-20261026/frozen-campaigns-provenance.json`. Extrair em diretório novo; o conteúdo fica em `inputs/`, utilizável por `scripts/auditar_continuidade.py --frozen-inputs`. Esse arquivo resolve a disponibilidade dos insumos dessa auditoria; os demais controles/ambientes históricos mantêm suas próprias localizações e hashes. Não é o pacote final de entrega.
