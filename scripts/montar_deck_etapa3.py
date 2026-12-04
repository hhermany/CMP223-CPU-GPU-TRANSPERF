#!/usr/bin/env python3
"""Deck da Etapa 3 (apresentação final), 10 slides, com o mesmo gerador e modelo visual do deck da Etapa 2.

Reaproveita o conteúdo atual do deck da Etapa 2 (scripts/deck_etapa2_conteudo.py) para método, resultados e resposta,
para que os números sejam os mesmos nas duas apresentações, e troca o andamento por conclusões, recomendações e
limitações (critérios CONCL e DISC) e o slide final por reprodutibilidade e uso de IA (REPRO e o requisito de IA).
Uso, na raiz do repositório: python3 scripts/montar_deck_etapa3.py
Saída: historico/presentation-etapa3-novembro/CMP223-Etapa3-Apresentacao.pptx
"""
import copy
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import montar_deck_etapa2 as d  # noqa: E402
from deck_etapa2_conteudo import SLIDES as E2  # noqa: E402

d.SAIDA = Path('historico/presentation-etapa3-novembro/CMP223-Etapa3-Apresentacao.pptx')
d.RODAPE = 'CMP223 — Análise de Desempenho de Sistemas Computacionais · Etapa 3'
S = copy.deepcopy(E2)
capa = S[0]; capa['chapeu'] = 'CMP223 · ETAPA 3 · RELATÓRIO FINAL'
# na Etapa 3 a capa não precisa do roteiro da Etapa 2: fica a pergunta e a situação do trabalho
capa['blocos'] = [b for b in capa['blocos'] if not (b[0] == 'tabela' and b[5][0][0].startswith('O que a Etapa 2 pede'))]
capa['blocos'] = [(b[0], 1.4, b[2], 30.2) + b[4:] if b[0] == 'tabela' else b for b in capa['blocos']]
capa['blocos'] = [b for b in capa['blocos'] if not (b[0] == 'destaque' and 'Etapa 3 já está quase inteira' in b[5][0])]
capa['fala'] = ['Fala (30 s): Este é o resultado final do estudo sobre o custo de levar dados da RAM para a memória da GPU nas máquinas do PCAD. A pergunta é a da proposta, sem mudança.',
                'A tabela mostra a situação de cada etapa do trabalho. Vou mostrar o ambiente e o método, a validação das escolhas, os três resultados, a resposta à pergunta e o que recomendo a partir deles.']
for s_ in S:  # na apresentação final os resultados não são mais preliminares
    s_['chapeu'] = s_['chapeu'].replace('RESULTADO PRELIMINAR · ', 'RESULTADO · ').replace('REQUISITO 1 · ', '')
por_chapeu = {s_['chapeu']: s_ for s_ in S}

CONCL = dict(chapeu='CONCLUSÕES E LIMITAÇÕES', titulo='O que fazer com esses números, e até onde eles valem',
    blocos=[
        ('tabela', 1.4, 3.5, 18.4, [0.42, 0.58], [
            ['Recomendação para quem programa com GPU', 'Evidência'],
            ['Compare o tamanho de cada chamada com o n½ da máquina; abaixo dele, agrupe cópias', '64 chamadas em 1 KiB custam 31 a 60× o tempo de uma; α = 3,3 a 18,9 µs por chamada'],
            ['Use pinned a partir de 64 KiB; em H2D pequeno nas NVIDIA, pageable basta', 'pinned até 2,9× (NVIDIA) e 6,2× (AMD); pageable 3% a 13% mais rápida até 16 KiB'],
            ['Estime o custo por t ≈ c0 + α·K + B/β com os parâmetros da máquina', 'NVIDIA, pinned: erro de 0,5% a 5,2%; 1,8% num tamanho fora do ajuste'],
            ['Com pageable, prenda o processo no nó NUMA da GPU', 'Grace2: cópia pageable D2H 2,2× mais rápida com a CPU local'],
            ['Meça na própria máquina antes de comparar sistemas', 'a mesma GPU deu 3,2 ou 12,0 GB/s; um Gen3 ×16 deu 39% menos que outro'],
        ], 10),
        ('tabela', 20.4, 3.5, 11.2, [0.30, 0.70], [
            ['Para', 'O que verificar'],
            ['PCAD: Beagle', 'GPU 05:00.0 num slot de 8 lanes; a 42:00.0, num de 16, rende 1,96×'],
            ['PCAD: Cidia', 'limite no motor de cópia (o kernel lê a 74% do enlace); MaxPayload em 128 bytes, abaixo dos 256 aceitos'],
            ['Avaliação de desempenho', 'piloto curto dimensiona J; mais jobs que repetições; plano antes de cada coleta'],
        ], 10),
        ('destaque', 1.4, 11.0, 30.2, 3.4, ['## Limitações',
                                           'Comparações entre máquinas são observacionais: CPU, chipset, enlace, driver e GPU mudam juntos. O modelo erra 11% a 21% nas AMD e com pageable em um regime. A CPU 0 ficou no soquete oposto à GPU em 4 hosts (efeito medido). Sem acesso de administrador, os clocks não foram fixados; a configuração PCIe do Cidia só foi lida com a ajuda dos administradores, e a causa do seu limite segue em aberto.'], 11),
    ],
    fala=['Fala (60 s): À esquerda, o que eu recomendo a quem programa com GPU, cada recomendação com o número que a sustenta. A primeira é a mais útil: compare o tamanho de cada chamada com o n½ da máquina; abaixo dele, o custo é o custo fixo, e agrupar cópias compensa muito.',
          'À direita, o que vale verificar no PCAD: no Beagle, a GPU usada está num slot de 8 lanes; no Cidia, o motor de cópia não aproveita o enlace, e o parâmetro candidato só um administrador consegue ler.',
          'Embaixo, até onde os resultados valem. As comparações entre máquinas são observacionais. O modelo é preciso nas NVIDIA com pinned, mas erra mais nas AMD e com pageable. E o que exige acesso de administrador ficou declarado como limitação, como a proposta previa.'],
    tempo='60s')

REPRO = copy.deepcopy(por_chapeu['REPRODUTIBILIDADE E AUDITORIA'])
REPRO['chapeu'] = 'REPRODUTIBILIDADE E USO DE IA'; REPRO['titulo'] = 'Tudo se refaz a partir dos dados brutos, e o uso de IA está declarado'
tab_ia = ('tabela', 1.4, 11.7, 30.2, [0.18, 0.82], [
    ['Uso de IA', 'Como foi feito'],
    ['Agentes', 'Claude Code (Claude Opus 5.5) e ChatGPT/Codex, com autonomia supervisionada: tarefas de vários passos a pedido do autor'],
    ['Critérios', 'número só de script versionado; afirmação só com evidência no repositório; mudança de método só registrada antes da coleta'],
    ['Verificação', 'reconstrução idêntica a partir dos dados brutos; números do texto e dos slides conferidos contra os arquivos'],
    ['Do autor', 'objetivos, decisões científicas, interpretação final, revisão e defesa; registro por sessão em docs/uso-de-ia.md'],
], 10)
REPRO['blocos'] = [b for b in REPRO['blocos'] if b[0] not in ('texto', 'destaque')] + [tab_ia]
REPRO['fala'] = ['Fala (45 s): Tudo o que mostrei pode ser refeito por outra pessoa. O Git registra o plano antes de medir; o Slurm isola cada job; o hash protege os dados brutos; o Guix fixa o ambiente; e um único script apaga e refaz todas as tabelas, figuras e cadernos a partir dos dados brutos. Na última execução, todos os resultados saíram idênticos, salvo a data de geração em dois arquivos.',
                 'Os problemas do caminho viraram método, e estão no meio. Embaixo, o uso de IA, como o enunciado pede: quais agentes, em que condições, com que critérios de aceitação e como verifiquei. As decisões científicas, a interpretação e a defesa são minhas.']

d.SLIDES = [capa, por_chapeu['AMBIENTE DE TESTE'], por_chapeu['PROJETO EXPERIMENTAL (DOE)'], por_chapeu['VALIDAÇÃO DOS MÉTODOS'],
            por_chapeu['RESULTADO · TENDÊNCIA'], por_chapeu['RESULTADO · GARGALO'], por_chapeu['RESULTADO · COMPARAÇÃO'],
            por_chapeu['RESPOSTA À PERGUNTA DE PESQUISA'], CONCL, REPRO]
assert len(d.SLIDES) == 10
for s in d.SLIDES:  # referências cruzadas entre slides seguem a nova numeração
    s['blocos'] = [tuple(x.replace('está no slide 7.', 'está no slide 7.') if isinstance(x, str) else x for x in b) for b in s['blocos']]

if __name__ == '__main__':
    d.main()
