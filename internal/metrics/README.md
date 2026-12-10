# Indicadores e custo projetado

O [calculador](calculations.go) consulta requests, limits e uso de CPU e memória em paralelo. CPU é medida em núcleos com `rate(container_cpu_usage_seconds_total[...])`. Memória é medida em bytes a partir de `container_memory_working_set_bytes`. As amostras são agrupadas por namespace, pod e container, após aplicar o [filtro de observabilidade](../observability/README.md).

O desperdício é a fração positiva de `(request - uso) / request`, limitada a `[0, 1]`. Requests não positivos produzem razão zero. O custo de CPU usa núcleos ociosos, tarifa por núcleo-hora e horas mensais. O custo de memória usa a mesma lógica em GiB. Os custos globais somam os custos calculados por workload. As razões globais usam os totais de request e uso.

As [consultas PromQL](queries.go) aceitam as janelas `30s`, `1m`, `5m`, `10m`, `30m` e `1h`. O padrão após normalização é `10m`. Execute `go test ./internal/metrics` na raiz para testar as consultas, a redistribuição de uso e os cálculos.
