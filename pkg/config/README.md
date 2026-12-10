# Configuração

[`Load`](config.go) lê variáveis do processo. Os alvos de execução do Makefile carregam `.env`. Ao usar `go run` diretamente, exporte as variáveis antes de iniciar o binário. Use unidades Go como `30s`, `10m` e `72h` para as durações. Valores vazios usam o padrão. Durações, números e booleanos ilegíveis também usam o padrão.

| Variável | Padrão | Uso |
| --- | --- | --- |
| `PROMETHEUS_ENDPOINT` | `http://localhost:9090` | Origem das métricas Kubernetes. |
| `SERVER_ADDRESS` | `:8080` | Endereço do listener HTTP. |
| `QUERY_TIMEOUT` | `10s` | Timeout do cliente Prometheus. |
| `DEFAULT_WINDOW` | `10m` | Janela inicial das consultas de indicadores. |
| `SCRAPE_INTERVAL` | `30s` | Frequência da coleta. |
| `CONSOLIDATE_INTERVAL` | `1m` | Frequência da consolidação. |
| `CONSOLIDATE_WINDOW` | `10m` | Faixa de snapshots usada em cada consolidação. |
| `WASTE_THRESHOLD` | `0.50` | Limiar estrito do detector de desperdício. |
| `SUSTAINED_CPU_MEM_DURATION` | `72h` | Duração contínua exigida para notificação. |
| `NOTIFICATION_COOLDOWN` | `30m` | Intervalo mínimo entre notificações da mesma chave. |
| `CPU_HOURLY_USD` | `0.04048` | Tarifa de CPU por núcleo-hora. |
| `MEMORY_GIB_HOURLY_USD` | `0.004445` | Tarifa de memória por GiB-hora. |
| `MONTHLY_HOURS` | `720` | Horas mensais do modelo de custo. |
| `COST_MODEL_LABEL` | `aws-fargate-us-east-1-static` | Identificador retornado para o modelo de custo. |
| `OBSERVABILITY_NAMESPACES` | `kube-system,kubernetes-dashboard` | Namespaces do filtro, separados por vírgula. |
| `OBSERVABILITY_PATTERNS` | `prometheus,kube-state-metrics,node-exporter,pushgateway,configmap-reload,alertmanager` | Trechos de nomes do filtro, separados por vírgula. |
| `OTEL_ENABLED` | `false` | Habilita a exportação de traces para stdout. |
| `EXPERIMENT_RESET_ENABLED` | `false` | Habilita a rota de reset no modo combinado. |
| `EXPERIMENT_RESET_TOKEN` | vazio | Bearer token exigido na rota de reset. |

A conexão PostgreSQL usa `DB_HOST` (`localhost`), `DB_PORT` (`5432`), `DB_USER` (`postgres`), `DB_PASSWORD` (`postgres`), `DB_NAME` (`go_analyze`) e `DB_SSLMODE` (`disable`). Esses defaults atendem ao banco local criado por `make postgres-run`.
