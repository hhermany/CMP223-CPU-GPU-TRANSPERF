# A cópia pela CPU explica a banda paginável? Resultado (02/11/2026, noite)

Plano: `PLANO.md` (commit 88d28d6, antes da coleta). Dados: `dados/diagnosticos/memcpy-host-20261102/`. Análise:
`analysis/memcpy_paginavel.py` → `manuscript/etapa3-formal/memcpy/`. Hosts medidos: Beagle, Blaise, Cidia, Draco3,
Grace2, Hype5, Lunaris e Sirius (8). Tupi4: nó ocupado por outro usuário. Saude: nó travado. Poti2: fora do ar.

| Previsão | H2D | D2H | Situação |
|---|---|---|---|
| P1, cópia e DMA em série: 1/(1/β + 1/m) | 0 de 8 a menos de 25% | 2 de 8 | **descartada** |
| P2, cópia e DMA sobrepostos: min(β, m) | 8 de 8 (razão de 1,01 a 1,15) | 7 de 8 (de 1,00 a 1,21; Grace2 1,46) | **compatível** (critério: 7 hosts) |
| P3, Spearman(m, paginável/fixada) > 0 | 0,17 | 0,14 | positiva, mas **fraca** |

**Conclusão permitida.** Nos 8 hosts, a banda paginável com 256 MiB fica perto do menor entre a banda do enlace e a
velocidade com que uma CPU copia memória. Isso explica por que o ganho da memória fixada nos volumes grandes depende do
host: no Blaise, a CPU copia mais rápido que o enlace e as duas memórias quase empatam; no Draco3, a CPU copia a
3 GB/s e limita a paginável. A exceção (Grace2 em D2H) é o caso em que a CPU estava no soquete oposto ao da GPU.
P3 é fraca porque a razão depende de β e de m juntos, não só de m. **Não se pode afirmar** como o driver implementa a
sobreposição; o teste mostra só a associação com uma cópia de uma thread em Python, fora do driver.
