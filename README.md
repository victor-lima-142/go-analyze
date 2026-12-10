# go-analyze

Serviço FinOps que estima o desperdício de CPU e memória em workloads Kubernetes. O serviço consulta o Prometheus, grava snapshots e consolidações no PostgreSQL e expõe os indicadores por HTTP.

## Executar localmente

Use Go 1.26.2 ou uma versão compatível com [`go.mod`](go.mod), GNU Make, Docker e um Prometheus acessível com métricas de kube-state-metrics e kubelet. O Makefile provisiona o PostgreSQL local.

1. Execute `make setup` na raiz para criar `.env` a partir de [`.env.example`](.env.example).
2. Ajuste `PROMETHEUS_ENDPOINT` se o Prometheus não estiver em `http://localhost:9090`.
3. Execute `make run-local` para iniciar o modo combinado.

Com o processo em execução, use o endereço configurado em `SERVER_ADDRESS` (porta 8080 por padrão).

```bash
curl -fsS http://localhost:8080/healthz
curl -fsS 'http://localhost:8080/api/v1/indicators?window=5m'
```

Use [`cmd/`](cmd/README.md) para consultar os modos combinado, coletor e servidor, e [`pkg/config/`](pkg/config/README.md) para conferir variáveis e valores padrão.

## API e indicadores

| Rota | Dados |
| --- | --- |
| `GET /api/v1/indicators` | Indicadores calculados sob demanda a partir do Prometheus. |
| `GET /api/v1/consolidated` | Consolidações persistidas, com itens por workload quando solicitados. |
| `GET /api/v1/workloads/details` | Valor atual e histórico de um workload. |
| `GET /api/v1/audit` | Auditoria de consistência interna do custo projetado. |
| `GET /healthz` e `GET /metrics` | Estado das dependências e métricas do próprio serviço. |
| `/swagger/` | Interface interativa da API. |

Os indicadores `cpu_waste_ratio` e `mem_waste_ratio` comparam o uso com o request. O custo mensal estimado soma as parcelas de CPU e memória. Limits participam da redistribuição de amostras sem label de container. A auditoria usa `audit_type=internal_consistency` para comparar o cálculo com os snapshots gravados. Consulte [os cálculos](internal/metrics/README.md), [as rotas](internal/handlers/README.md) e [a especificação OpenAPI](docs/README.md).

O modo combinado também oferece `POST /api/v1/experiment/reset` para o harness. A rota começa desabilitada e exige `EXPERIMENT_RESET_ENABLED=true` e um bearer token igual a `EXPERIMENT_RESET_TOKEN`. Ela limpa os dados de coleta e consolidação e reinicia o estado do detector em memória.

As notificações usam medições consolidadas para acompanhar períodos contínuos acima do limiar. Os labels `indicator`, `scope`, `namespace`, `pod` e `container` identificam cada série. Consulte [as regras de detecção](internal/notifications/README.md) e [as métricas exportadas](internal/telemetry/README.md).

## Validar

A partir da raiz do repositório:

```bash
go test ./...
go test -race ./...
go vet ./...
```

O [teste de integração com PostgreSQL](pkg/database/migrations/README.md) usa `TEST_DATABASE_URL`. Para executar a avaliação Kubernetes ou reproduzir a análise offline, consulte [o harness FinOps](tests/finops-eval/README.md) e [o resumo da campanha](tests/SUMMARY.md).

## Organização

| Caminho | Responsabilidade |
| --- | --- |
| [`cmd/`](cmd/README.md) | Entrypoints, composição de dependências e ciclo de vida. |
| [`internal/`](internal/README.md) | Coleta, cálculo, consolidação, notificações e API. |
| [`pkg/`](pkg/README.md) | Configuração, persistência e modelos. |
| [`docs/`](docs/README.md) | Especificação OpenAPI gerada a partir do código. |
| [`adr/`](adr/README.md) | Registro das decisões de arquitetura do projeto. |
