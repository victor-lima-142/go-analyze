# Configuração, persistência e modelos

| Pacote | Responsabilidade |
| --- | --- |
| [`config`](config/README.md) | Lê variáveis de ambiente e fornece os defaults para os binários. |
| [`database`](database/README.md) | Persiste e consulta snapshots e consolidações no PostgreSQL. |
| [`models`](models/README.md) | Define estruturas de consultas, indicadores e séries. |

Os [entrypoints](../cmd/README.md) montam essas dependências para os [pacotes internos](../internal/README.md).
