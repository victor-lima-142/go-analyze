# Pacotes internos

O [cliente Prometheus](prometheus/README.md) executa as consultas do [calculador](metrics/README.md). O [scraper](scraper/README.md) persiste o resultado. O [consolidador](consolidator/README.md) agrupa snapshots e envia observações ao [tracker](notifications/README.md). Os [handlers HTTP](handlers/README.md) consultam os indicadores atuais e o histórico.

| Pacote | Responsabilidade |
| --- | --- |
| [`observability`](observability/README.md) | Filtrar workloads de infraestrutura no cálculo. |
| [`numeric`](numeric/README.md) | Arredondar valores para quatro casas decimais. |
| [`telemetry`](telemetry/README.md) | Expor métricas e instrumentar ciclos com OpenTelemetry. |

Os [entrypoints](../cmd/README.md) conectam esses componentes à [persistência](../pkg/database/README.md). Para testar a camada interna a partir da raiz, execute `go test ./internal/...`.
