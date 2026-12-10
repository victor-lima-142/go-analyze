# Entrypoints

Os três binários carregam a configuração, conectam ao PostgreSQL e aplicam migrações no início. Execute os comandos a partir da raiz. Os alvos do Makefile carregam `.env` e iniciam o PostgreSQL local. Use `make setup` antes da primeira execução.

| Modo | Comando | Responsabilidade |
| --- | --- | --- |
| Combinado | `make run-local` ou `go run ./cmd` | Coleta, consolidação, notificações e HTTP. |
| [Coletor](scraper/README.md) | `make run-scraper` ou `go run ./cmd/scraper` | Coleta, consolidação e notificações. |
| [Servidor](server/README.md) | `make run-server` ou `go run ./cmd/server` | API HTTP com consultas ao Prometheus e ao banco. |

Ao executar diretamente com `go run`, exporte as [variáveis de configuração](../pkg/config/README.md) no ambiente do processo. O modo combinado é o entrypoint da imagem Docker e do harness FinOps. A [rota de reset da avaliação](../internal/handlers/README.md) fica no binário combinado.
