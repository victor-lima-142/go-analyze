# Filtro de observabilidade

O [filtro](filter.go) identifica workloads de infraestrutura pelo namespace exato ou por trechos do nome do pod ou container, sem distinguir maiúsculas e minúsculas nos padrões. Ele também oferece uma busca de padrões nos valores dos labels de uma amostra.

Ajuste as listas separadas por vírgula com `OBSERVABILITY_NAMESPACES` e `OBSERVABILITY_PATTERNS`. Listas vazias usam os padrões definidos na [configuração](../../pkg/config/README.md). Execute `go test ./internal/observability` na raiz.
