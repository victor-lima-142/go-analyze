# Arredondamento

[`Round4`](round.go) aplica `math.Round` após multiplicar por 10.000 e devolve o valor na escala original. [Cálculo](../metrics/README.md) e [consolidação](../consolidator/README.md) compartilham essa regra nos indicadores e custos. Para paridade no replay offline, preserve também a etapa de arredondamento usada no cálculo.

Execute `go test ./internal/numeric` na raiz.
