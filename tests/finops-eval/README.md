# finops-eval

Harness reproduzível para quatro cenários Kubernetes: desperdício de memória, memória bem dimensionada, desperdício de CPU e CPU próxima do request. A ordem das rodadas é embaralhada pela seed registrada em `experiment.yaml`.

Antes da campanha, configure o serviço combinado com `EXPERIMENT_RESET_ENABLED=true`, defina um `EXPERIMENT_RESET_TOKEN` forte no serviço e exporte o mesmo valor no ambiente do harness. A maturação deve ser estritamente maior que janela + duração sustentada + margem; o dry-run valida essa condição sem tocar no cluster.

```bash
python -m unittest discover -s tests
python -m harness.run --dry-run
python -m harness.run --reps 2
python -m harness.run
```

Durante a maturação, o harness faz polling de notificações usando todos os labels do workload (`indicator`, `scope=workload`, `namespace`, `pod`, `container`), ignorando séries globais e outros pods. Rodadas sem item ou auditoria conclusiva são `invalid`; exceções são `error`. Somente rodadas `valid` entram nos denominadores.

Saídas:

- `results/per_run.csv`: custo CPU/memória/total, valor do indicador, latência, classificação, status e erro;
- `results/summary.csv`: TP/FN/FP/TN, contagens válidas/inválidas/erro, taxas e intervalo Wilson de 95%;
- `results/metadata.json`: commit, configuração efetiva, timestamps, versões e imagens.

A latência é `duração_sustentada_observada - duração_sustentada_configurada`. A auditoria mede consistência interna do cálculo e não representa confronto com faturamento real.

## Expanded campaign and offline replay

The expanded configuration schedules 75 runs across the baseline, boundary, and
dynamic scenarios. Inspect the full schedule with
`python -m harness.run --config experiment_expanded.yaml --dry-run`. Add
`--scenarios cpu_boundary_49,cpu_boundary_51` to inspect a subset. Use a separate
`--results-dir` for the expanded campaign so the legacy evidence remains
available for offline comparison.

Run the expanded campaign from this directory with the local Minikube profile.
The kubelet resource metrics endpoint provides the container-level CPU and
memory series on the Docker driver.

```bash
python -m pip install -r requirements.txt
bin/setup.sh
export FINOPS_RESULTS_DIR="$PWD/results_expanded"
bin/port-forwards.sh
bin/run-with-cluster-token.sh python -m harness.preflight --config experiment_expanded.yaml --output "$FINOPS_RESULTS_DIR/preflight.json"
bin/run-with-cluster-token.sh python -m harness.contracts --config experiment_expanded.yaml --output "$FINOPS_RESULTS_DIR/contracts.json"
bin/run-with-cluster-token.sh python -m harness.run --config experiment_expanded.yaml --results-dir "$FINOPS_RESULTS_DIR"
python analyze.py --results-dir "$FINOPS_RESULTS_DIR" --output-dir "$FINOPS_RESULTS_DIR/analysis"
bin/stop-port-forwards.sh
```

Set `FINOPS_ANALYZER_PORT` before starting the forwards if another service uses
8081. The runner resumes from completed rows in the selected results directory.
See [the campaign summary](../SUMMARY.md) for the measured results. Its
artifact paths refer to the generated output directories.

The pinned `alexeiled/stress-ng` image exposes `/stress-ng` and has no
`/bin/sh`. The dynamic manifests use a pinned BusyBox init container to copy
the shell executable into a shared volume. The workload container then uses
`/tools/busybox sh -ec` to run the phases with `/stress-ng`.

Replay the saved baseline with
`python analyze.py --results-dir results --output-dir results/baseline_analysis`.
The baseline sensitivity table uses planned labels because the legacy evidence
has no raw Prometheus series. For expanded runs the reference label comes from
aligned Prometheus samples. The five-minute CPU rate can smooth short load
changes, so the observed reference label can differ from the planned label.
