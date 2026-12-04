# Continuidade entre as Etapas 1 e 2

## Referência entregue

O arquivo histórico consultado foi `hhermany-corrigida.tar.gz` (SHA-256 `d65122c9846833e2545b05529ab367c92bdc068a0d6733bba1f1e98910bb36a9`). Ele contém a proposta `proposal/etapa1/CMP223-Etapa1-Proposta-ACM2_14.pdf` (7 páginas; SHA-256 `462cef6e877b976c36835c7ae508c0c907dfa31593502507481c1be2828e5e95`) e a apresentação `presentation/etapa1/CMP223-Etapa1-PPT.pptx` (10 slides; SHA-256 `a06ea8312cec38f00db7328252598d6ba51774c910a6afe35786bd49932a6c11`). O tar também guarda um snapshot Git da Etapa 1; ele é referência histórica, enquanto o branch atual do projeto é a fonte de trabalho da Etapa 2.

## Continuidade visual

O PPTX da Etapa 1 e o deck atual usam a mesma proporção 16:9 e preservam o fundo cinza em gradiente, os rótulos de seção em vermelho, a faixa vermelha no rodapé, o logo e a hierarquia de títulos/rodapés. A Etapa 1 tem 10 slides; a apresentação parcial atual tem 9 slides ativos e acrescenta resultados, diagnóstico, limites da replicação, estado da calibração e declaração de IA. O Keynote apontou fonte ausente ao abrir o deck antigo. O deck da Etapa 2 normaliza as fontes do tema para Arial e não mostrou esse alerta na inspeção final.

## Continuidade metodológica

A proposta original define como objeto principal a transferência H2D, mede D2H como direção complementar e usa o mesmo volume total `B` repartido em `K` chamadas. Mantém `B` (10 níveis), `M` (pageable/pinned), `D` (H2D/D2H) e `K` (1/4/16/64), com 160 condições, cinco aquecimentos, ordem randomizada e seed registrada. Métricas, janela de medição, critérios de validade, parâmetros ambientais e cadeia de proveniência permanecem identificados no manuscrito e nos códigos da Etapa 2.

A Etapa 2 acrescenta as medições observadas e corrige o estado das alegações: a base principal revisada contém 20 jobs e 89.600 medições; seis nós têm `J=3` e `N=30`, e Beagle/Blaise têm `J=1`, sem estimativa de variabilidade entre jobs. Nenhum dos seis nós com `J=3` atinge semi-amplitude relativa de 5% em todas as 160 condições. Há cobertura técnica histórica nas onze configurações host da proposta, que correspondem a nove modelos nomeados; cobertura técnica não é campanha formal dimensionada. A calibração de 24–25/10 concluiu dez hosts com `J=1/N=30`, fora da base principal, e não é requisito de cobertura por modelo. A campanha formal permanece pendente.

Em 26/10, a coleta K20m 833207 em Draco3/shared e sua análise 833208 concluíram; 4.800 tempos/160 condições/N=30 foram auditados. O conjunto de calibração de 24–26/10 passa a ter evidência técnica nas onze configurações e nos nove modelos, com datas e coortes separadas. O manuscrito inclui o piloto K20m de 17/10 e a nova bateria em linhas distintas; o slide 8 registra a cobertura. Essa inclusão preserva o modelo prometido na Etapa 1 e não presume amostra final suficiente. Ver `docs/historico/K20M-ETAPA2-2026-10-26.md`.

## Declaração acumulada de IA

A proposta da Etapa 1 declara ChatGPT, Claude Code e Perplexity como apoio ao planejamento, revisão de texto, desenvolvimento de scripts e auditoria documental. O histórico do repositório descreve também o trabalho de Claude Code/Cowork na extensão AMD/ROCm e auditoria em setembro de 2026. Esta revisão da Etapa 2 foi feita com ChatGPT/Codex. `docs/uso-de-ia.md`, o manuscrito e o slide 9 mantêm essas contribuições separadas por período, identificam o uso atual e deixam explícita a revisão final humana pendente. Nenhuma ferramenta de IA gerou as medições.

## Limites da comparação

O arquivo antigo não substitui o Git atual nem é tratado como evidência nova de experimento. A proposta descreve o plano previsto naquela data; observações, mudanças de estado, resultados e pendências posteriores são sustentados pelo repositório atual, manifestos, dados e registros do PCAD.
