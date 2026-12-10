# Handlers HTTP

Os handlers implementam os endpoints registrados pelos [entrypoints](../../cmd/README.md). A [especificação OpenAPI](../../docs/README.md) detalha parâmetros e respostas.

| Endpoint | Comportamento |
| --- | --- |
| `GET /api/v1/indicators` | Calcula indicadores atuais com filtros de namespace, pod, container e janela. |
| `GET /api/v1/consolidated` | Lista consolidações paginadas por período ou intervalo. Use `include_items=false` para omitir os itens. |
| `GET /api/v1/workloads/details` | Combina o cálculo atual com snapshots históricos para o workload informado. |
| `GET /api/v1/audit` | Compara custos persistidos com um recálculo sobre os mesmos dados. `details=true` inclui os pontos de auditoria. |
| `GET /healthz` | Verifica PostgreSQL e Prometheus. |
| `POST /api/v1/experiment/reset` | No modo combinado, limpa dados de avaliação e reinicia o tracker quando habilitado e autenticado. |

Execute `go test ./internal/handlers` na raiz para verificar os contratos HTTP, a validação dos filtros e os fluxos de erro com dependências simuladas.
