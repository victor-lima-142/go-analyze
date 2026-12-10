# Análise da avaliação FinOps

## Validação do replay

Consolidated replay at 0.50 agreed with recorded notifications on 40/40 runs.

Metrics use operationally valid runs. Legacy runs use planned labels as a proxy because raw Prometheus samples are unavailable. For raw data, the reference is recalculated independently at each threshold.

Boundary instability is the share of boundary runs with observations on both sides of the strict comparison. A dash indicates an undefined rate or unavailable statistic. Standard deviation is sampled.

Raw simulation starts 30 s after the measurement begins and uses a trailing 120 s window of available samples. Recorded consolidation times and notification polls can have a different phase.

## Sensibilidade por limiar

| threshold | TP | FN | FP | TN | Precision | Recall | F1 | FPR | notifications | boundary_instability_rate | boundary_runs | raw_references | planned_references |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0.3000 | 20 | 0 | 0 | 20 | 1.0000 | 1.0000 | 1.0000 | 0.0000 | 20 | — | 0 | 0 | 40 |
| 0.4000 | 20 | 0 | 0 | 20 | 1.0000 | 1.0000 | 1.0000 | 0.0000 | 20 | — | 0 | 0 | 40 |
| 0.5000 | 20 | 0 | 0 | 20 | 1.0000 | 1.0000 | 1.0000 | 0.0000 | 20 | — | 0 | 0 | 40 |
| 0.6000 | 20 | 0 | 0 | 20 | 1.0000 | 1.0000 | 1.0000 | 0.0000 | 20 | — | 0 | 0 | 40 |
| 0.7000 | 10 | 10 | 0 | 20 | 1.0000 | 0.5000 | 0.6667 | 0.0000 | 10 | — | 0 | 0 | 40 |

## Matriz de confusão e intervalos de Wilson de 95%

| scope | name | valid_runs | classified_runs | TP | FN | FP | TN | Precision | Recall | F1 | FPR | Precision_wilson95_low | Precision_wilson95_high | Recall_wilson95_low | Recall_wilson95_high | FPR_wilson95_low | FPR_wilson95_high |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| global | all | 40 | 40 | 20 | 0 | 0 | 20 | 1.0000 | 1.0000 | 1.0000 | 0.0000 | 0.8389 | 1 | 0.8389 | 1 | 0 | 0.1611 |
| group | baseline | 40 | 40 | 20 | 0 | 0 | 20 | 1.0000 | 1.0000 | 1.0000 | 0.0000 | 0.8389 | 1 | 0.8389 | 1 | 0 | 0.1611 |
| scenario | cpu_negative | 10 | 10 | 0 | 0 | 0 | 10 | — | — | — | 0.0000 | — | — | — | — | 0 | 0.2775 |
| scenario | memory_negative | 10 | 10 | 0 | 0 | 0 | 10 | — | — | — | 0.0000 | — | — | — | — | 0 | 0.2775 |
| scenario | memory_positive | 10 | 10 | 10 | 0 | 0 | 0 | 1.0000 | 1.0000 | 1.0000 | — | 0.7225 | 1.0000 | 0.7225 | 1.0000 | — | — |
| scenario | cpu_positive | 10 | 10 | 10 | 0 | 0 | 0 | 1.0000 | 1.0000 | 1.0000 | — | 0.7225 | 1.0000 | 0.7225 | 1.0000 | — | — |

## Estatísticas descritivas

| scope | name | metric | n | mean | std | median | iqr | min | max |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| global | all | W | 40 | 0.3950 | 0.4013 | 0.3410 | 0.7171 | 0.0000 | 0.9021 |
| global | all | cpu_cost_usd | 40 | 6.7795 | 11.3971 | 0.2840 | 6.7289 | 0.0961 | 26.2914 |
| global | all | memory_cost_usd | 40 | 0.2678 | 0.4637 | 0.0052 | 0.2652 | 0.0000 | 1.0611 |
| global | all | total_cost_usd | 40 | 7.0474 | 11.2506 | 0.8427 | 7.2804 | 0.0961 | 26.2966 |
| global | all | error_percent | 40 | 0.0027 | 0.0033 | 0.0013 | 0.0027 | 0.0000 | 0.0130 |
| global | all | detection_latency_seconds | 20 | 13.5004 | 15.3110 | 0.0026 | 29.9965 | 0.0000 | 30.0022 |
| group | baseline | W | 40 | 0.3950 | 0.4013 | 0.3410 | 0.7171 | 0.0000 | 0.9021 |
| group | baseline | cpu_cost_usd | 40 | 6.7795 | 11.3971 | 0.2840 | 6.7289 | 0.0961 | 26.2914 |
| group | baseline | memory_cost_usd | 40 | 0.2678 | 0.4637 | 0.0052 | 0.2652 | 0.0000 | 1.0611 |
| group | baseline | total_cost_usd | 40 | 7.0474 | 11.2506 | 0.8427 | 7.2804 | 0.0961 | 26.2966 |
| group | baseline | error_percent | 40 | 0.0027 | 0.0033 | 0.0013 | 0.0027 | 0.0000 | 0.0130 |
| group | baseline | detection_latency_seconds | 20 | 13.5004 | 15.3110 | 0.0026 | 29.9965 | 0.0000 | 30.0022 |
| scenario | cpu_negative | W | 10 | 0.0157 | 0.0035 | 0.0163 | 0.0023 | 0.0073 | 0.0192 |
| scenario | cpu_negative | cpu_cost_usd | 10 | 0.4104 | 0.0929 | 0.4273 | 0.0585 | 0.1901 | 0.5027 |
| scenario | cpu_negative | memory_cost_usd | 10 | 0.0052 | 0.0001 | 0.0052 | 0.0001 | 0.0051 | 0.0052 |
| scenario | cpu_negative | total_cost_usd | 10 | 0.4156 | 0.0929 | 0.4325 | 0.0584 | 0.1953 | 0.5078 |
| scenario | cpu_negative | error_percent | 10 | 0.0029 | 0.0036 | 0.0018 | 0.0030 | 0.0000 | 0.0108 |
| scenario | cpu_negative | detection_latency_seconds | 0 | — | — | — | — | — | — |
| scenario | memory_negative | W | 10 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| scenario | memory_negative | cpu_cost_usd | 10 | 0.2142 | 0.0625 | 0.2161 | 0.0815 | 0.0961 | 0.2857 |
| scenario | memory_negative | memory_cost_usd | 10 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| scenario | memory_negative | total_cost_usd | 10 | 0.2142 | 0.0625 | 0.2161 | 0.0815 | 0.0961 | 0.2857 |
| scenario | memory_negative | error_percent | 10 | 0.0053 | 0.0042 | 0.0048 | 0.0059 | 0.0003 | 0.0130 |
| scenario | memory_negative | detection_latency_seconds | 0 | — | — | — | — | — | — |
| scenario | memory_positive | W | 10 | 0.6630 | 0.0001 | 0.6630 | 0.0001 | 0.6628 | 0.6631 |
| scenario | memory_positive | cpu_cost_usd | 10 | 0.2228 | 0.0516 | 0.2264 | 0.0741 | 0.1164 | 0.2727 |
| scenario | memory_positive | memory_cost_usd | 10 | 1.0609 | 0.0001 | 1.0610 | 0.0001 | 1.0607 | 1.0611 |
| scenario | memory_positive | total_cost_usd | 10 | 1.2837 | 0.0515 | 1.2873 | 0.0740 | 1.1775 | 1.3336 |
| scenario | memory_positive | error_percent | 10 | 0.0023 | 0.0015 | 0.0023 | 0.0019 | 0.0002 | 0.0056 |
| scenario | memory_positive | detection_latency_seconds | 10 | 9.0002 | 14.4894 | 0.0021 | 22.4945 | 0.0000 | 29.9999 |
| scenario | cpu_positive | W | 10 | 0.9014 | 0.0004 | 0.9013 | 0.0005 | 0.9008 | 0.9021 |
| scenario | cpu_positive | cpu_cost_usd | 10 | 26.2708 | 0.0114 | 26.2703 | 0.0156 | 26.2547 | 26.2914 |
| scenario | cpu_positive | memory_cost_usd | 10 | 0.0052 | 0.0001 | 0.0052 | 0.0001 | 0.0051 | 0.0052 |
| scenario | cpu_positive | total_cost_usd | 10 | 26.2760 | 0.0114 | 26.2754 | 0.0156 | 26.2599 | 26.2966 |
| scenario | cpu_positive | error_percent | 10 | 0.0005 | 0.0003 | 0.0005 | 0.0002 | 0.0000 | 0.0009 |
| scenario | cpu_positive | detection_latency_seconds | 10 | 18.0006 | 15.4905 | 29.9975 | 29.9974 | 0.0020 | 30.0022 |
