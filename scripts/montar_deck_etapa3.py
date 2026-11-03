#!/usr/bin/env python3
"""Rascunho do deck da Etapa 3 (relatório final), 10 slides, com o mesmo gerador e modelo visual do deck da Etapa 2.

Ênfase nos critérios de maior peso da Etapa 3 (RESUL 6, CONCL 4, DISC 2, STAT 4, MODEL 2, ARTE 4). Números só do relatório.
Uso, na raiz do repositório: python3 scripts/montar_deck_etapa3.py
Saída: presentation/etapa3/CMP223-Etapa3-Apresentacao.pptx
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import montar_deck_etapa2 as d  # noqa: E402

d.SAIDA = Path('presentation/etapa3/CMP223-Etapa3-Apresentacao.pptx')
d.RODAPE = 'CMP223 — Análise de Desempenho de Sistemas Computacionais · Etapa 3'
d.CAPA = {'ETAPA 2 · RESULTADOS E CAMPANHA FORMAL': 'ETAPA 3 · RELATÓRIO FINAL', 'Da proposta aos resultados:': 'Pergunta:',
          'o que se confirmou': 'do que depende o custo', 'e o que mudou': 'de copiar dados RAM ↔ GPU?', 'Etapa 2': 'Etapa 3'}
d.FALA_CAPA = ('Este é o resultado final do estudo sobre o custo de copiar dados entre a RAM e a GPU. Vou mostrar como medi, a resposta '
               'fator por fator, o que explica cada comportamento e o que recomendo a quem programa com GPU.', '30s')
d.SLIDES = [
    None,
    ('AMBIENTE E MÉTODO', '160 condições, 11 configurações, plano registrado antes de cada coleta', None,
     ['Fatores: volume B (1 KiB a 256 MiB) · memória M (paginável, fixada) · direção D · chamadas K (1 a 64)',
      'Slurm com nó exclusivo; ambiente de análise Guix fixado; R e Python; dados, código e planos no Git',
      'Piloto de 220 jobs dimensionou a formal: 442 jobs, J de 12 a 115 por host, N = 30 por job',
      'Depois: replicação, validação por outro medidor, NUMA, Lunaris, cópia pela CPU e auditoria do enlace'],
     'O estudo é um fatorial completo de 160 condições, medido em onze configurações do PCAD. O piloto dimensionou o número de execuções por host. Cada coleta seguinte teve plano e previsão registrados antes.', '50s'),
    ('VALIDADE', 'As medições são precisas, estáveis e confirmadas por outro medidor', 'fig-precisao.png',
     ['Meta de 5% em 1.750 de 1.760 combinações', 'Replicação dias depois: 10 de 11 configurações sem mudança',
      'Outro medidor: até 2% nas NVIDIA com memória fixada', 'Modelo prevê dados novos com o mesmo erro da formal',
      '3.960.000 medições com o conteúdo conferido, todas corretas'],
     'Antes dos resultados, por que confiar neles: a precisão planejada foi atingida, os resultados se repetiram dias depois, outro medidor concordou e o modelo previu dados que não viu.', '55s'),
    ('RESPOSTA À PERGUNTA', 'Do que depende o custo de uma cópia', None,
     ['Volume: 82% da variação; a banda satura em n½ = (c0 + α)·β, de 27 KiB a 1,1 MiB',
      'Chamadas: cada uma custa de 3,4 a 19 µs; 64 chamadas para 1 KiB custam 31 a 60× uma só',
      'Memória: fixada até 2,9× (NVIDIA) e 6,2× (AMD); paginável até 13% mais rápida em H2D até 16 KiB (NVIDIA)',
      'Direção: importa com memória paginável e com a CPU no soquete errado',
      'Sistema: banda e custo por chamada dependem do host, não só da GPU'],
     'Uma linha por fator. O volume domina e tem um ponto de saturação previsível; cada chamada tem um custo fixo; a memória fixada não é sempre melhor; e o sistema pesa mais que a GPU.', '60s'),
    ('MODELO', 'Dois números por máquina dizem onde a banda satura', 'fig-meia-banda.png',
     ['t = c0 + α·K + B/β, ajustado em metade dos jobs', 'Meia banda prevista contra observada: 21 de 22 casos entre 0,79 e 1,25×',
      'Em dados novos, NVIDIA fixada: erro de 0,4% a 5,0%', 'Nas AMD o modelo erra mais (11% a 21%)'],
     'O modelo tem dois parâmetros por máquina. Com eles, prevemos o volume em que a cópia passa a aproveitar o enlace, e todos os hosts caem na mesma curva. Nas AMD o ajuste é pior, e digo isso explicitamente.', '60s'),
    ('SISTEMA OU GPU', 'O enlace explica a banda: no mesmo Beagle, 8 lanes dão a metade de 16', 'fig-mesma-gpu.png',
     ['Mesma GTX 1080 Ti: 3,2 GB/s (Gen2 ×8) ou 12,0 GB/s (Gen3 ×16)',
      'No Beagle: GPU num slot de 8 lanes 3,2 GB/s; a outra, num de 16, 6,2 GB/s (1,96×)',
      'Auditoria: 76% a 89% do nominal onde o enlace é o limite', 'Mesmo chip AD102: 3,7 ou 8,4 µs por cópia de 1 KiB'],
     'A auditoria do enlace leu o caminho de cada GPU até a CPU. Onde o enlace é o limite, a banda fica em 76% a 89% do nominal. No Beagle, duas GPUs iguais em slots de 8 e de 16 lanes mostram o efeito direto.', '60s'),
    ('MEMÓRIA FIXADA', 'A paginável é limitada pela cópia da CPU', 'fig-memcpy.png',
     ['Previsão registrada: paginável ≈ menor entre enlace e cópia da CPU', 'Nunca acima desse teto; perto dele em 15 de 20 casos (10 hosts)',
      'Blaise: CPU copia mais rápido que o enlace, e as memórias quase empatam', 'Exceções: Tupi4 e Poti2 (outro limite) e Grace2 em D2H (NUMA)'],
     'Por que a vantagem da memória fixada depende do host? Com memória paginável, a CPU copia para um buffer intermediário. Medimos a velocidade dessa cópia em dez hosts e a banda paginável nunca passou do teto previsto.', '55s'),
    ('DISCUSSÃO E LIMITES', 'O que fica explicado e o que não', None,
     ['Afinidade NUMA: 8% no Cidia e 5% no Hype5; 2,2× na paginável D2H do Grace2',
      'Cidia: Gen3 ×16 completo, mas 50% do nominal; sem defeito, sem queda, sem erro de enlace; IOMMU não explica',
      'Limite: MaxPayload e MaxReadReq só um administrador do PCAD lê (lspci: access denied)',
      'Comparações entre hosts são de sistemas completos; o workload é a cópia síncrona isolada'],
     'Nem tudo ficou explicado. O Cidia entrega metade do enlace e as hipóteses testáveis sem acesso de administrador foram descartadas. Também deixo claro o que as comparações entre hosts podem e não podem dizer.', '60s'),
    ('CONCLUSÕES', 'Recomendações para quem programa com GPU', None,
     ['Compare o volume de cada chamada com o n½ da máquina: abaixo dele, agrupe cópias',
      'Use memória fixada a partir de 64 KiB; nas NVIDIA, a paginável ganha em H2D pequenos',
      'Fixe a CPU no nó NUMA da GPU, sobretudo com memória paginável',
      'Meça na própria máquina: a mesma GPU deu 3,2 ou 12 GB/s; no Beagle, prefira a GPU do slot de 16 lanes'],
     'As recomendações saem direto dos números: o n½ diz quando agrupar, a memória fixada compensa a partir de 64 KiB, a CPU deve estar no soquete da GPU, e o sistema precisa ser medido.', '60s'),
    ('REPRODUTIBILIDADE E IA', 'Cada número pode ser refeito a partir dos dados brutos', None,
     ['Dados de cada job com SHA256; planos e previsões em commit antes de cada coleta',
      'Um script reconstrói todos os resultados do relatório a partir dos dados brutos do Git, idênticos (salvo a data de geração)',
      'Cadernos RMarkdown com código, saída e interpretação', 'IA: agentes declarados no relatório; decisões e revisão pelo autor'],
     'Tudo está versionado, e um único script refaz os resultados a partir das medições originais. O uso de IA está declarado como pede o enunciado.', '30s'),
]

if __name__ == '__main__':
    d.main()
