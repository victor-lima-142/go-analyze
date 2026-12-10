# Consolidação de snapshots

O [consolidador](consolidator.go) lê snapshots na janela `CONSOLIDATE_WINDOW` ao iniciar e, a seguir, no intervalo `CONSOLIDATE_INTERVAL`. Persiste agregados globais e por namespace, pod e container. Recalcula as razões a partir dos valores agregados de request e uso e usa a média dos custos das amostras.

Após gravar uma consolidação, o ciclo envia razões de desperdício globais e por workload ao [tracker de notificações](../notifications/README.md). Veja o [ADR sobre o cálculo das razões](../../adr/0009-recalculo-ratios-no-consolidator.md). Execute `go test ./internal/consolidator` a partir da raiz.
