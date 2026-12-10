# Telemetria do serviço

[`metrics.go`](metrics.go) registra no Prometheus contadores de coleta e consolidação, histograma de duração da coleta e latência de requisições HTTP. Os binários HTTP expõem o registro do processo em `/metrics`.

| Série de notificação | Valor |
| --- | --- |
| `go_analyze_notifications_total` | Total de notificações emitidas. |
| `go_analyze_notification_last_timestamp_seconds` | Timestamp Unix da última notificação. |
| `go_analyze_notification_sustained_duration_seconds` | Duração sustentada registrada na emissão. |

As três séries usam `indicator`, `scope`, `namespace`, `pod` e `container`. O [harness FinOps](../../tests/finops-eval/README.md) lê as métricas do modo combinado para observar a coleta e o detector no mesmo processo.

[`otel.go`](otel.go) instala um tracer sem exportação por padrão. Com `OTEL_ENABLED=true`, usa exportação para stdout e amostragem de 10% para novos traces, respeitando a decisão do trace pai.
