# A cópia pela CPU explica a banda paginável? Resultado (02/11/2026, noite)

Plano: `PLANO.md` (commit 88d28d6, antes da coleta). Dados: `dados/diagnosticos/memcpy-host-20261102/`. Análise:
`analysis/memcpy_paginavel.py` → `manuscript/etapa3-formal/memcpy/`. Hosts medidos: Beagle, Blaise, Cidia, Draco3,
Grace2, Hype5, Lunaris, Poti2, Sirius e Tupi4 (10). Saude: nó travado.

| Previsão | H2D | D2H | Situação |
|---|---|---|---|
| P1, cópia e DMA em série: 1/(1/β + 1/m) | 2 de 10 a menos de 25% | 4 de 10 | **descartada** |
| P2, cópia e DMA sobrepostos: min(β, m) | 8 de 10 (de 1,01 a 1,15; Tupi4 1,54, Poti2 1,60) | 7 de 10 (de 1,00 a 1,21; Grace2 1,46, Tupi4 1,64, Poti2 1,68) | **compatível** (critério: 7 hosts) |
| P3, Spearman(m, paginável/fixada) > 0 | −0,02 | −0,03 | **não confirmada** |

**Conclusão permitida.** Em nenhum dos 10 hosts a banda paginável com 256 MiB passou do menor entre a banda do enlace e
a velocidade com que uma CPU copia memória (razões ≥ 1,00), e ficou a menos de 25% desse teto em 15 de 20 casos. Isso explica por que o ganho da memória fixada nos volumes grandes depende do
host: no Blaise, a CPU copia mais rápido que o enlace e as duas memórias quase empatam; no Draco3, a CPU copia a
3 GB/s e limita a paginável. As exceções são o Grace2 em D2H, com a CPU no soquete oposto ao da GPU, e os dois desktops Intel Core de 14ª geração
(Tupi4 e Poti2), cujas CPUs copiam a 24 GB/s e cuja paginável fica em 15 GB/s: ali o gargalo é outro, não medido.
P3 não se confirmou: a razão depende de β e de m juntos, não só de m. **Não se pode afirmar** como o driver implementa a
sobreposição; o teste mostra só a associação com uma cópia de uma thread em Python, fora do driver.
