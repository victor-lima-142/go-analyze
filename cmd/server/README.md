# Servidor HTTP independente

O entrypoint [`main.go`](main.go) registra as rotas da API, Swagger, health check e métricas. As consultas atuais usam Prometheus. O histórico e a auditoria leem dados do PostgreSQL, preenchidos pelo [coletor](../scraper/README.md) ou pelo modo combinado.

A partir da raiz, use `make run-server` ou compile com `make build-server`. Consulte o [contrato HTTP](../../internal/handlers/README.md) e configure a porta com `SERVER_ADDRESS`.
