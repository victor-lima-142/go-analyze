# Coletor independente

O entrypoint [`main.go`](main.go) conecta o Prometheus e o PostgreSQL e inicia o scraper e o consolidador. O consolidador alimenta o tracker de notificações no mesmo processo. Para servir HTTP no modo separado, execute também o [servidor](../server/README.md) com acesso ao mesmo PostgreSQL.

A partir da raiz, use `make run-scraper`. Para compilar o binário, use `make build-scraper`. As variáveis de janela, intervalo e limiar estão na [referência de configuração](../../pkg/config/README.md).
