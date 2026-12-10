# Cliente Prometheus

[`HTTPPrometheusClient`](client.go) encapsula a API HTTP do Prometheus com timeout configurável. `QueryInstant` atende ao [calculador](../metrics/README.md) com amostras rotuladas. `Query` e `QueryRange` devolvem séries com timestamps para consultas em um instante explícito ou em um intervalo.

Configure a origem e o timeout com `PROMETHEUS_ENDPOINT` e `QUERY_TIMEOUT`. Na raiz do repositório, execute `go test ./internal/prometheus` para validar os tipos de resposta e as consultas do cliente.
