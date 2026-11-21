# Fluxo da E3: da coleta à conclusão

Esta revisão usa a campanha formal existente. Não faz uma nova coleta GPU. Os passos de análise CPU rodam no Slurm/Guix; as referências aos jobs e fontes ficam no log. Ter todas as saídas não substitui leitura científica.

```mermaid
flowchart LR
  A[Plano e coleta preservados] --> B[Validar hash, integridade e cobertura]
  B --> C[Dados tidy sem exclusoes]
  C --> D[Distribuicoes, sequencias e COV]
  D --> E[Medias com IC e contrastes]
  E --> F[Interpretacao e limites]
  F --> G[Relatorio e 7 slides]
  B --> H[Erro tecnico interrompe o fluxo]
  D --> I[Flag exige revisao; dados mantidos]
```

| Passo | Entrada | Saída | Regra |
|---|---|---|---|
| 1. Coleta histórica | Plano B/M/D/K, N/J, fontes e Slurm | 442 pacotes formais | Dados originais não alterados |
| 2. Validação técnica | Registro, tar, CSV e status | `inputs/preflight.json` | Hash, grade, ordem, N, integridade e B/T devem conferir; erro interrompe |
| 3. Dados tidy | CSVs brutos | Observações preservadas e médias de job | 2.121.600 observações, 70.720 células; zero exclusões |
| 4. Dispersão e forma | Observações e médias de job | COV, quantis, IQR/SIQR e atlas de 160 condições | Não misturar condições nem chamar flag de causa |
| 5. Sequência e lag | Ordem cronológica dos jobs e repetições | Diagnósticos por host e flags por condição | Dependência/deriva exigem revisão do modelo, não remoção automática |
| 6. Estimativa principal | Médias de job | 1.760 médias/IC95% t e rankings descritivos | Job como unidade; IC individual, condicional |
| 7. Blocking | Alternativas no mesmo job/host | 880 contrastes M, 1.320 K e 880 D | Diferenças em tempo; Holm separado por família |
| 8. Hosts | Médias de jobs de sistemas distintos | 8.800 contrastes Welch | Sem pareamento por índice; Holm de 55 pares por condição; exploratório |
| 9. Figuras | Dados, sumários e forma | Tempo absoluto, jitter, boxplots, A/B/Diff, histogramas e sequências | Ordem fixa de enlace; unidades; IC separado de dispersão |
| 10. Caderno e verificação | Scripts e tabelas | HTML reexecutável e contrato de saída | Código + resultado + interpretação; falha de passo deve retornar erro |
| 11. Síntese | Evidências revisadas | Conclusões por host/regime e take away | A integrar ao ACM e à defesa; revisão humana pendente |

A reconstrução total inclui o novo fluxo na sua cópia limpa e retorna erro se houver etapa falha, diferença material ou arquivo não regenerado. O teste completo de toda a reconstrução histórica continua sendo uma verificação separada da execução do novo lote; registrar seu ID quando realizado.
