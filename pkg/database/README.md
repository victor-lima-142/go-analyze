# Persistência PostgreSQL

[`db.go`](db.go) abre conexões e implementa as operações usadas pela coleta, consolidação, auditoria e API. Cada gravação de snapshot persiste o scrape, o agregado e os itens por workload em uma transação. A gravação da consolidação também inclui os respectivos itens em uma transação.

- [Entidades](entities/README.md) descrevem os registros persistidos.
- [Migrações](migrations/README.md) gerenciam o esquema e registram as versões aplicadas.
- [Configuração](../config/README.md) descreve as variáveis de conexão.

Os [entrypoints](../../cmd/README.md) aplicam migrações ao iniciar. Para validar persistência e exclusões em cascata, consulte o [teste de integração](migrations/README.md).
