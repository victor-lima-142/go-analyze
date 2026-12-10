# Análise da avaliação FinOps

## Validação do replay

Consolidated replay at 0.50 agreed with recorded notifications on 8/8 runs.

Metrics use operationally valid runs. Legacy runs use planned labels as a proxy because raw Prometheus samples are unavailable. For raw data, the reference is recalculated independently at each threshold.

Boundary instability is the share of boundary runs with observations on both sides of the strict comparison. A dash indicates an undefined rate or unavailable statistic. Standard deviation is sampled.

Raw simulation starts 30 s after the measurement begins and uses a trailing 120 s window of available samples. Recorded consolidation times and notification polls can have a different phase.

## Sensibilidade por limiar

| threshold | TP | FN | FP | TN | Precision | Recall | F1 | FPR | notifications | boundary_instability_rate | boundary_runs | raw_references | planned_references |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0.3000 | 8 | 0 | 0 | 0 | 1.0000 | 1.0000 | 1.0000 | — | 8 | 0.0000 | 5 | 8 | 0 |
| 0.4000 | 8 | 0 | 0 | 0 | 1.0000 | 1.0000 | 1.0000 | — | 8 | 0.0000 | 5 | 8 | 0 |
| 0.5000 | 5 | 0 | 2 | 1 | 0.7143 | 1.0000 | 0.8333 | 0.6667 | 7 | 0.6000 | 5 | 8 | 0 |
| 0.6000 | 2 | 0 | 1 | 5 | 0.6667 | 1.0000 | 0.8000 | 0.1667 | 3 | 1.0000 | 5 | 8 | 0 |
| 0.7000 | 1 | 0 | 1 | 6 | 0.5000 | 1.0000 | 0.6667 | 0.1429 | 2 | 1.0000 | 5 | 8 | 0 |

## Sensibilidade da simulação com dados brutos

| threshold | TP | FN | FP | TN | Precision | Recall | F1 | FPR | notifications | boundary_instability_rate | boundary_runs | raw_references | planned_references |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0.3000 | 8 | 0 | 0 | 0 | 1.0000 | 1.0000 | 1.0000 | — | 8 | 0.0000 | 5 | 8 | 0 |
| 0.4000 | 8 | 0 | 0 | 0 | 1.0000 | 1.0000 | 1.0000 | — | 8 | 0.0000 | 5 | 8 | 0 |
| 0.5000 | 5 | 0 | 3 | 0 | 0.6250 | 1.0000 | 0.7692 | 1.0000 | 8 | 0.6000 | 5 | 8 | 0 |
| 0.6000 | 2 | 0 | 0 | 6 | 1.0000 | 1.0000 | 1.0000 | 0.0000 | 2 | 1.0000 | 5 | 8 | 0 |
| 0.7000 | 1 | 0 | 0 | 7 | 1.0000 | 1.0000 | 1.0000 | 0.0000 | 1 | 1.0000 | 5 | 8 | 0 |

## Matriz de confusão e intervalos de Wilson de 95%

| scope | name | valid_runs | classified_runs | TP | FN | FP | TN | Precision | Recall | F1 | FPR | Precision_wilson95_low | Precision_wilson95_high | Recall_wilson95_low | Recall_wilson95_high | FPR_wilson95_low | FPR_wilson95_high |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| global | all | 8 | 8 | 5 | 0 | 2 | 1 | 0.7143 | 1.0000 | 0.8333 | 0.6667 | 0.3589 | 0.9178 | 0.5655 | 1 | 0.2077 | 0.9385 |
| group | boundary | 5 | 5 | 2 | 0 | 2 | 1 | 0.5000 | 1.0000 | 0.6667 | 0.6667 | 0.1500 | 0.8500 | 0.3424 | 1 | 0.2077 | 0.9385 |
| scenario | cpu_boundary_45 | 1 | 1 | 0 | 0 | 0 | 1 | — | — | — | 0.0000 | — | — | — | — | 0 | 0.7935 |
| scenario | cpu_boundary_51 | 1 | 1 | 1 | 0 | 0 | 0 | 1.0000 | 1.0000 | 1.0000 | — | 0.2065 | 1 | 0.2065 | 1 | — | — |
| scenario | cpu_boundary_55 | 1 | 1 | 1 | 0 | 0 | 0 | 1.0000 | 1.0000 | 1.0000 | — | 0.2065 | 1 | 0.2065 | 1 | — | — |
| group | dynamic | 3 | 3 | 3 | 0 | 0 | 0 | 1.0000 | 1.0000 | 1.0000 | — | 0.4385 | 1 | 0.4385 | 1 | — | — |
| scenario | cpu_periodic_spikes | 1 | 1 | 1 | 0 | 0 | 0 | 1.0000 | 1.0000 | 1.0000 | — | 0.2065 | 1 | 0.2065 | 1 | — | — |
| scenario | cpu_high_low_alternating | 1 | 1 | 1 | 0 | 0 | 0 | 1.0000 | 1.0000 | 1.0000 | — | 0.2065 | 1 | 0.2065 | 1 | — | — |
| scenario | cpu_boundary_50 | 1 | 1 | 0 | 0 | 1 | 0 | 0.0000 | — | 0.0000 | 1.0000 | 0 | 0.7935 | — | — | 0.2065 | 1 |
| scenario | cpu_threshold_oscillation | 1 | 1 | 1 | 0 | 0 | 0 | 1.0000 | 1.0000 | 1.0000 | — | 0.2065 | 1 | 0.2065 | 1 | — | — |
| scenario | cpu_boundary_49 | 1 | 1 | 0 | 0 | 1 | 0 | 0.0000 | — | 0.0000 | 1.0000 | 0 | 0.7935 | — | — | 0.2065 | 1 |

## Estatísticas descritivas

| scope | name | metric | n | mean | std | median | iqr | min | max |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| global | all | W | 8 | 0.5429 | 0.0876 | 0.5051 | 0.0717 | 0.4501 | 0.7180 |
| global | all | cpu_cost_usd | 8 | 15.8238 | 2.5531 | 14.7223 | 2.0898 | 13.1189 | 20.9260 |
| global | all | memory_cost_usd | 8 | 0.0063 | 0.0002 | 0.0064 | 0.0004 | 0.0060 | 0.0064 |
| global | all | total_cost_usd | 8 | 15.8301 | 2.5530 | 14.7287 | 2.0900 | 13.1253 | 20.9320 |
| global | all | error_percent | 8 | 0.0003 | 0.0002 | 0.0003 | 0.0003 | 0.0000 | 0.0006 |
| global | all | detection_latency_seconds | 7 | 17.1435 | 16.0339 | 29.9973 | 29.9966 | 0.0018 | 30.0006 |
| group | boundary | W | 5 | 0.5001 | 0.0360 | 0.5001 | 0.0201 | 0.4501 | 0.5500 |
| group | boundary | cpu_cost_usd | 5 | 14.5748 | 1.0501 | 14.5766 | 0.5877 | 13.1189 | 16.0302 |
| group | boundary | memory_cost_usd | 5 | 0.0064 | 0.0000 | 0.0064 | 0.0000 | 0.0064 | 0.0064 |
| group | boundary | total_cost_usd | 5 | 14.5812 | 1.0501 | 14.5830 | 0.5877 | 13.1253 | 16.0366 |
| group | boundary | error_percent | 5 | 0.0004 | 0.0002 | 0.0005 | 0.0004 | 0.0001 | 0.0006 |
| group | boundary | detection_latency_seconds | 4 | 15.0004 | 17.3182 | 15.0001 | 29.9952 | 0.0018 | 29.9995 |
| scenario | cpu_boundary_45 | W | 1 | 0.4501 | — | 0.4501 | 0.0000 | 0.4501 | 0.4501 |
| scenario | cpu_boundary_45 | cpu_cost_usd | 1 | 13.1189 | — | 13.1189 | 0.0000 | 13.1189 | 13.1189 |
| scenario | cpu_boundary_45 | memory_cost_usd | 1 | 0.0064 | — | 0.0064 | 0.0000 | 0.0064 | 0.0064 |
| scenario | cpu_boundary_45 | total_cost_usd | 1 | 13.1253 | — | 13.1253 | 0.0000 | 13.1253 | 13.1253 |
| scenario | cpu_boundary_45 | error_percent | 1 | 0.0002 | — | 0.0002 | 0.0000 | 0.0002 | 0.0002 |
| scenario | cpu_boundary_45 | detection_latency_seconds | 0 | — | — | — | — | — | — |
| scenario | cpu_boundary_51 | W | 1 | 0.5101 | — | 0.5101 | 0.0000 | 0.5101 | 0.5101 |
| scenario | cpu_boundary_51 | cpu_cost_usd | 1 | 14.8681 | — | 14.8681 | 0.0000 | 14.8681 | 14.8681 |
| scenario | cpu_boundary_51 | memory_cost_usd | 1 | 0.0064 | — | 0.0064 | 0.0000 | 0.0064 | 0.0064 |
| scenario | cpu_boundary_51 | total_cost_usd | 1 | 14.8745 | — | 14.8745 | 0.0000 | 14.8745 | 14.8745 |
| scenario | cpu_boundary_51 | error_percent | 1 | 0.0006 | — | 0.0006 | 0.0000 | 0.0006 | 0.0006 |
| scenario | cpu_boundary_51 | detection_latency_seconds | 1 | 29.9973 | — | 29.9973 | 0.0000 | 29.9973 | 29.9973 |
| scenario | cpu_boundary_55 | W | 1 | 0.5500 | — | 0.5500 | 0.0000 | 0.5500 | 0.5500 |
| scenario | cpu_boundary_55 | cpu_cost_usd | 1 | 16.0302 | — | 16.0302 | 0.0000 | 16.0302 | 16.0302 |
| scenario | cpu_boundary_55 | memory_cost_usd | 1 | 0.0064 | — | 0.0064 | 0.0000 | 0.0064 | 0.0064 |
| scenario | cpu_boundary_55 | total_cost_usd | 1 | 16.0366 | — | 16.0366 | 0.0000 | 16.0366 | 16.0366 |
| scenario | cpu_boundary_55 | error_percent | 1 | 0.0005 | — | 0.0005 | 0.0000 | 0.0005 | 0.0005 |
| scenario | cpu_boundary_55 | detection_latency_seconds | 1 | 0.0029 | — | 0.0029 | 0.0000 | 0.0029 | 0.0029 |
| group | dynamic | W | 3 | 0.6144 | 0.1096 | 0.6255 | 0.1092 | 0.4996 | 0.7180 |
| group | dynamic | cpu_cost_usd | 3 | 17.9055 | 3.1952 | 18.2301 | 3.1828 | 14.5604 | 20.9260 |
| group | dynamic | memory_cost_usd | 3 | 0.0060 | 0.0000 | 0.0060 | 0.0000 | 0.0060 | 0.0060 |
| group | dynamic | total_cost_usd | 3 | 17.9115 | 3.1952 | 18.2361 | 3.1828 | 14.5664 | 20.9320 |
| group | dynamic | error_percent | 3 | 0.0002 | 0.0002 | 0.0002 | 0.0002 | 0.0000 | 0.0004 |
| group | dynamic | detection_latency_seconds | 3 | 20.0009 | 17.3189 | 29.9994 | 14.9989 | 0.0028 | 30.0006 |
| scenario | cpu_periodic_spikes | W | 1 | 0.6255 | — | 0.6255 | 0.0000 | 0.6255 | 0.6255 |
| scenario | cpu_periodic_spikes | cpu_cost_usd | 1 | 18.2301 | — | 18.2301 | 0.0000 | 18.2301 | 18.2301 |
| scenario | cpu_periodic_spikes | memory_cost_usd | 1 | 0.0060 | — | 0.0060 | 0.0000 | 0.0060 | 0.0060 |
| scenario | cpu_periodic_spikes | total_cost_usd | 1 | 18.2361 | — | 18.2361 | 0.0000 | 18.2361 | 18.2361 |
| scenario | cpu_periodic_spikes | error_percent | 1 | 0.0000 | — | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| scenario | cpu_periodic_spikes | detection_latency_seconds | 1 | 0.0028 | — | 0.0028 | 0.0000 | 0.0028 | 0.0028 |
| scenario | cpu_high_low_alternating | W | 1 | 0.7180 | — | 0.7180 | 0.0000 | 0.7180 | 0.7180 |
| scenario | cpu_high_low_alternating | cpu_cost_usd | 1 | 20.9260 | — | 20.9260 | 0.0000 | 20.9260 | 20.9260 |
| scenario | cpu_high_low_alternating | memory_cost_usd | 1 | 0.0060 | — | 0.0060 | 0.0000 | 0.0060 | 0.0060 |
| scenario | cpu_high_low_alternating | total_cost_usd | 1 | 20.9320 | — | 20.9320 | 0.0000 | 20.9320 | 20.9320 |
| scenario | cpu_high_low_alternating | error_percent | 1 | 0.0004 | — | 0.0004 | 0.0000 | 0.0004 | 0.0004 |
| scenario | cpu_high_low_alternating | detection_latency_seconds | 1 | 30.0006 | — | 30.0006 | 0.0000 | 30.0006 | 30.0006 |
| scenario | cpu_boundary_50 | W | 1 | 0.5001 | — | 0.5001 | 0.0000 | 0.5001 | 0.5001 |
| scenario | cpu_boundary_50 | cpu_cost_usd | 1 | 14.5766 | — | 14.5766 | 0.0000 | 14.5766 | 14.5766 |
| scenario | cpu_boundary_50 | memory_cost_usd | 1 | 0.0064 | — | 0.0064 | 0.0000 | 0.0064 | 0.0064 |
| scenario | cpu_boundary_50 | total_cost_usd | 1 | 14.5830 | — | 14.5830 | 0.0000 | 14.5830 | 14.5830 |
| scenario | cpu_boundary_50 | error_percent | 1 | 0.0006 | — | 0.0006 | 0.0000 | 0.0006 | 0.0006 |
| scenario | cpu_boundary_50 | detection_latency_seconds | 1 | 0.0018 | — | 0.0018 | 0.0000 | 0.0018 | 0.0018 |
| scenario | cpu_threshold_oscillation | W | 1 | 0.4996 | — | 0.4996 | 0.0000 | 0.4996 | 0.4996 |
| scenario | cpu_threshold_oscillation | cpu_cost_usd | 1 | 14.5604 | — | 14.5604 | 0.0000 | 14.5604 | 14.5604 |
| scenario | cpu_threshold_oscillation | memory_cost_usd | 1 | 0.0060 | — | 0.0060 | 0.0000 | 0.0060 | 0.0060 |
| scenario | cpu_threshold_oscillation | total_cost_usd | 1 | 14.5664 | — | 14.5664 | 0.0000 | 14.5664 | 14.5664 |
| scenario | cpu_threshold_oscillation | error_percent | 1 | 0.0002 | — | 0.0002 | 0.0000 | 0.0002 | 0.0002 |
| scenario | cpu_threshold_oscillation | detection_latency_seconds | 1 | 29.9994 | — | 29.9994 | 0.0000 | 29.9994 | 29.9994 |
| scenario | cpu_boundary_49 | W | 1 | 0.4900 | — | 0.4900 | 0.0000 | 0.4900 | 0.4900 |
| scenario | cpu_boundary_49 | cpu_cost_usd | 1 | 14.2804 | — | 14.2804 | 0.0000 | 14.2804 | 14.2804 |
| scenario | cpu_boundary_49 | memory_cost_usd | 1 | 0.0064 | — | 0.0064 | 0.0000 | 0.0064 | 0.0064 |
| scenario | cpu_boundary_49 | total_cost_usd | 1 | 14.2868 | — | 14.2868 | 0.0000 | 14.2868 | 14.2868 |
| scenario | cpu_boundary_49 | error_percent | 1 | 0.0001 | — | 0.0001 | 0.0000 | 0.0001 | 0.0001 |
| scenario | cpu_boundary_49 | detection_latency_seconds | 1 | 29.9995 | — | 29.9995 | 0.0000 | 29.9995 | 29.9995 |
