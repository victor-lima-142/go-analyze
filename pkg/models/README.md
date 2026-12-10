# Modelos de dados

- [`indicator_result.go`](indicator_result.go) define filtros, indicadores, entradas e itens por workload.
- [`metric_sample.go`](metric_sample.go) representa uma amostra com labels.
- [`query_result.go`](query_result.go) representa séries e pontos com timestamp.

Para alterar o contrato HTTP efetivamente exposto, confira também as estruturas de resposta dos [handlers](../../internal/handlers/README.md) e a [especificação OpenAPI](../../docs/README.md).
