# Migrações PostgreSQL

[`migrate.go`](migrate.go) inclui os arquivos SQL no binário e aplica os pendentes em ordem pelo nome. Cada arquivo roda em uma transação com sua entrada na tabela `schema_migrations`. Adicione um novo arquivo com o próximo prefixo numérico para evoluir um esquema que já foi aplicado.

O teste com PostgreSQL cobre instalação nova, atualização a partir do esquema anterior, persistência transacional e cascatas. Para executá-lo em um banco de teste, configure `TEST_DATABASE_URL` com uma DSN com permissão para criar schemas e rode a partir da raiz:

```bash
go test ./pkg/database/migrations -run TestPostgresFreshUpgradePersistenceTransactionAndCascade -v
```

Sem `TEST_DATABASE_URL`, o teste de integração é pulado.
