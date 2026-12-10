# Especificação OpenAPI

[`swagger.json`](swagger.json), [`swagger.yaml`](swagger.yaml) e [`docs.go`](docs.go) são gerados pelo Swaggo a partir das anotações de [`cmd/main.go`](../cmd/main.go) e dos [handlers](../internal/handlers/README.md). A UI fica em `/swagger/` e carrega a especificação de `/swagger/doc.json`.

Depois de alterar anotações ou modelos que fazem parte da API, regenere os arquivos a partir da raiz. O alvo `make swagger` procura o executável em `$(go env GOPATH)/bin`.

```bash
GOBIN="$(go env GOPATH)/bin" go install github.com/swaggo/swag/cmd/swag@v1.16.6
make swagger
```
