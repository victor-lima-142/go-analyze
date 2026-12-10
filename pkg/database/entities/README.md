# Entidades persistidas

| Entidade | Registro |
| --- | --- |
| `ScrapeModel` | Horário e duração de uma coleta. |
| `IndicatorSnapshotModel` | Indicadores globais de uma coleta. |
| `WorkloadItemSnapshotModel` | Uso, requests, limits e custos por workload em uma coleta. |
| `ConsolidationModel` | Agregado global em uma janela. |
| `ConsolidatedWorkloadSnapshotModel` | Indicadores por workload em uma consolidação. |

Os modelos concentram os campos e as operações Active Record. O [serviço de persistência](../README.md) coordena gravações em conjunto. O [esquema SQL](../migrations/README.md) define as tabelas e chaves estrangeiras. Veja o [ADR de persistência](../../../adr/0008-padrao-active-record.md) para o histórico da decisão.
