# Detecção sustentada

O [tracker](sustained.go) mantém estado em memória por indicador, namespace, pod e container. O escopo global usa os campos de workload vazios. Nos binários que consolidam dados, CPU e memória usam comparação estrita com `WASTE_THRESHOLD` e exigem que a condição permaneça acima do limiar por `SUSTAINED_CPU_MEM_DURATION`.

Uma observação que falha na comparação ou uma lacuna maior do que dois intervalos de consolidação encerra a sequência vigente. `NOTIFICATION_COOLDOWN` limita a repetição por chave. O [notificador](notifier.go) registra a ocorrência em log e atualiza as métricas em memória. A latência adicional corresponde à duração sustentada observada menos a duração configurada.

Execute `go test ./internal/notifications` na raiz para validar limiares, lacunas e cooldown. Consulte [as métricas de notificação](../telemetry/README.md).
