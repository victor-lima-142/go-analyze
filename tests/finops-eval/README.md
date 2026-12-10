# Avaliação FinOps no Kubernetes

O harness mede a detecção de desperdício de CPU e memória em um cluster isolado. Os relatórios e resultados medidos estão descritos no [resumo da campanha](../SUMMARY.md).

## Configurações

| Arquivo | Cenários |
| --- | --- |
| [`experiment.yaml`](experiment.yaml) | Quatro cenários de referência com CPU ou memória bem dimensionada ou ociosa. |
| [`experiment_expanded.yaml`](experiment_expanded.yaml) | 75 rodadas planejadas entre os quatro cenários de referência, cinco de fronteira e três dinâmicos. |

Cada configuração registra a seed da ordem de execução. Use `--reps` para sobrescrever o número de repetições e `--scenarios` para filtrar por nome. O dry run valida a configuração e imprime a programação sem acessar o cluster. A maturação de cada cenário precisa superar a soma da janela, da duração sustentada e da margem.

A partir desta pasta, com as dependências de [`requirements.txt`](requirements.txt) instaladas:

```bash
python -m unittest discover -s tests
python -m harness.run --config experiment_expanded.yaml --dry-run
python -m harness.run --config experiment_expanded.yaml --dry-run --reps 1 --scenarios cpu_boundary_49,cpu_boundary_51
```

## Rodar no Minikube

O fluxo usa Python, Docker, Minikube e Helm. O [setup](bin/setup.sh) configura o perfil `mba-finops` com PostgreSQL, Prometheus e o binário combinado do go-analyze. O [chart de monitoramento](k8s/monitoring-values.yaml) usa as métricas de recursos do kubelet para coletar CPU e memória por container no driver Docker.

Escolha uma pasta de saída dedicada, separada dos resultados existentes. A rota de reset é habilitada no perfil de teste. [`run-with-cluster-token.sh`](bin/run-with-cluster-token.sh) carrega o token do cluster e usa o contexto do Minikube.

```bash
python -m pip install -r requirements.txt
bin/setup.sh

export FINOPS_RESULTS_DIR="$PWD/results_expanded_local"
bin/port-forwards.sh

bin/run-with-cluster-token.sh python -m harness.preflight --config experiment_expanded.yaml --output "$FINOPS_RESULTS_DIR/preflight.json"
bin/run-with-cluster-token.sh python -m harness.contracts --config experiment_expanded.yaml --output "$FINOPS_RESULTS_DIR/contracts.json"
bin/run-with-cluster-token.sh python -m harness.run --config experiment_expanded.yaml --results-dir "$FINOPS_RESULTS_DIR"
python analyze.py --results-dir "$FINOPS_RESULTS_DIR" --output-dir "$FINOPS_RESULTS_DIR/analysis"

bin/stop-port-forwards.sh
```

Os forwards usam 8081 para o analisador, 9090 para o Prometheus e 55432 para o PostgreSQL. Defina `FINOPS_ANALYZER_PORT` antes dos forwards se a 8081 estiver ocupada. O runner retoma a campanha a partir dos pares cenário/rodada registrados como `valid` ou `invalid` na pasta escolhida.

Os três manifests dinâmicos usam um init container BusyBox para copiar o shell para um volume compartilhado. A imagem fixada de `stress-ng` expõe `/stress-ng`. Os workloads alternam as fases com `/tools/busybox sh -ec`.

## Interpretar as saídas

| Arquivo ou pasta | Dados |
| --- | --- |
| `per_run.csv` | Custo por recurso e total, valor do indicador, notificação, referência observada, classificação e status. |
| `summary.csv` | Contagens de rodadas válidas, inválidas e com erro, matriz de confusão, taxas e intervalos de Wilson. |
| `metadata.json` | Configuração efetiva, horários e versões registradas para a execução. |
| `evidence/` e `timeseries/` | Evidência por rodada e amostras temporais do Prometheus. |
| `analysis/` | Concordância do replay, tabelas descritivas, sensibilidade ao limiar e figuras. |

O harness mede entre a disponibilização das séries do workload e o fim da maturação. Durante essa janela, identifica a notificação pelos labels `indicator`, `scope`, `namespace`, `pod` e `container`. Rodadas sem evidência suficiente recebem `invalid` e exceções recebem `error`. As métricas de classificação usam rodadas válidas.

A latência adicional é a duração sustentada observada no disparo menos a duração exigida, com mínimo de zero. A auditoria testa a coerência interna do cálculo de custo. A referência expandida vem das amostras alinhadas do Prometheus. A janela de cinco minutos usada no ensaio pode suavizar picos de CPU e alterar a referência observada em relação ao rótulo planejado.

## Replay offline

O replay usa as consolidações salvas e os timestamps de precisão subsegundo dos logs, quando disponíveis. Nas rodadas legadas sem séries brutas, a análise de sensibilidade usa os rótulos planejados como referência.

```bash
python analyze.py --results-dir results --output-dir /tmp/finops-baseline-analysis
```
