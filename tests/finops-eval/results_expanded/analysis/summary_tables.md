# Análise da avaliação FinOps

## Validação do replay

Consolidated replay at 0.50 agreed with recorded notifications on 75/75 runs.

Metrics use operationally valid runs. Legacy runs use planned labels as a proxy because raw Prometheus samples are unavailable. For raw data, the reference is recalculated independently at each threshold.

Boundary instability is the share of boundary runs with observations on both sides of the strict comparison. A dash indicates an undefined rate or unavailable statistic. Standard deviation is sampled.

Raw simulation starts 30 s after the measurement begins and uses a trailing 120 s window of available samples. Recorded consolidation times and notification polls can have a different phase.

## Sensibilidade por limiar

| threshold | TP | FN | FP | TN | Precision | Recall | F1 | FPR | notifications | boundary_instability_rate | boundary_runs | raw_references | planned_references |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0.3000 | 65 | 0 | 0 | 10 | 1.0000 | 1.0000 | 1.0000 | 0.0000 | 65 | 0.0400 | 25 | 75 | 0 |
| 0.4000 | 65 | 0 | 0 | 10 | 1.0000 | 1.0000 | 1.0000 | 0.0000 | 65 | 0.0400 | 25 | 75 | 0 |
| 0.5000 | 37 | 3 | 12 | 23 | 0.7551 | 0.9250 | 0.8315 | 0.3429 | 49 | 0.6000 | 25 | 75 | 0 |
| 0.6000 | 20 | 0 | 0 | 55 | 1.0000 | 1.0000 | 1.0000 | 0.0000 | 20 | 0.9600 | 25 | 75 | 0 |
| 0.7000 | 11 | 4 | 0 | 60 | 1.0000 | 0.7333 | 0.8462 | 0.0000 | 11 | 0.9600 | 25 | 75 | 0 |

## Sensibilidade da simulação com dados brutos

| threshold | TP | FN | FP | TN | Precision | Recall | F1 | FPR | notifications | boundary_instability_rate | boundary_runs | raw_references | planned_references |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0.3000 | 65 | 0 | 0 | 10 | 1.0000 | 1.0000 | 1.0000 | 0.0000 | 65 | 0.0000 | 25 | 75 | 0 |
| 0.4000 | 65 | 0 | 0 | 10 | 1.0000 | 1.0000 | 1.0000 | 0.0000 | 65 | 0.0000 | 25 | 75 | 0 |
| 0.5000 | 40 | 0 | 17 | 18 | 0.7018 | 1.0000 | 0.8247 | 0.4857 | 57 | 0.6000 | 25 | 75 | 0 |
| 0.6000 | 20 | 0 | 1 | 54 | 0.9524 | 1.0000 | 0.9756 | 0.0182 | 21 | 0.9600 | 25 | 75 | 0 |
| 0.7000 | 15 | 0 | 0 | 60 | 1.0000 | 1.0000 | 1.0000 | 0.0000 | 15 | 0.9600 | 25 | 75 | 0 |

## Matriz de confusão e intervalos de Wilson de 95%

| scope | name | valid_runs | classified_runs | TP | FN | FP | TN | Precision | Recall | F1 | FPR | Precision_wilson95_low | Precision_wilson95_high | Recall_wilson95_low | Recall_wilson95_high | FPR_wilson95_low | FPR_wilson95_high |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| global | all | 75 | 75 | 37 | 3 | 12 | 23 | 0.7551 | 0.9250 | 0.8315 | 0.3429 | 0.6191 | 0.8540 | 0.8014 | 0.9742 | 0.2083 | 0.5085 |
| group | boundary | 25 | 25 | 10 | 0 | 9 | 6 | 0.5263 | 1.0000 | 0.6897 | 0.6000 | 0.3171 | 0.7267 | 0.7225 | 1.0000 | 0.3575 | 0.8018 |
| scenario | cpu_boundary_45 | 5 | 5 | 0 | 0 | 0 | 5 | — | — | — | 0.0000 | — | — | — | — | 0 | 0.4345 |
| group | baseline | 20 | 20 | 10 | 0 | 0 | 10 | 1.0000 | 1.0000 | 1.0000 | 0.0000 | 0.7225 | 1.0000 | 0.7225 | 1.0000 | 0 | 0.2775 |
| scenario | cpu_negative | 5 | 5 | 0 | 0 | 0 | 5 | — | — | — | 0.0000 | — | — | — | — | 0 | 0.4345 |
| group | dynamic | 30 | 30 | 17 | 3 | 3 | 7 | 0.8500 | 0.8500 | 0.8500 | 0.3000 | 0.6396 | 0.9476 | 0.6396 | 0.9476 | 0.1078 | 0.6032 |
| scenario | cpu_periodic_spikes | 10 | 10 | 0 | 0 | 3 | 7 | 0.0000 | — | 0.0000 | 0.3000 | 0.0000 | 0.5615 | — | — | 0.1078 | 0.6032 |
| scenario | cpu_threshold_oscillation | 10 | 10 | 7 | 3 | 0 | 0 | 1.0000 | 0.7000 | 0.8235 | — | 0.6457 | 1 | 0.3968 | 0.8922 | — | — |
| scenario | memory_negative | 5 | 5 | 0 | 0 | 0 | 5 | — | — | — | 0.0000 | — | — | — | — | 0 | 0.4345 |
| scenario | cpu_high_low_alternating | 10 | 10 | 10 | 0 | 0 | 0 | 1.0000 | 1.0000 | 1.0000 | — | 0.7225 | 1.0000 | 0.7225 | 1.0000 | — | — |
| scenario | cpu_boundary_49 | 5 | 5 | 0 | 0 | 5 | 0 | 0.0000 | — | 0.0000 | 1.0000 | 0 | 0.4345 | — | — | 0.5655 | 1 |
| scenario | memory_positive | 5 | 5 | 5 | 0 | 0 | 0 | 1.0000 | 1.0000 | 1.0000 | — | 0.5655 | 1 | 0.5655 | 1 | — | — |
| scenario | cpu_boundary_51 | 5 | 5 | 5 | 0 | 0 | 0 | 1.0000 | 1.0000 | 1.0000 | — | 0.5655 | 1 | 0.5655 | 1 | — | — |
| scenario | cpu_boundary_55 | 5 | 5 | 5 | 0 | 0 | 0 | 1.0000 | 1.0000 | 1.0000 | — | 0.5655 | 1 | 0.5655 | 1 | — | — |
| scenario | cpu_boundary_50 | 5 | 5 | 0 | 0 | 4 | 1 | 0.0000 | — | 0.0000 | 0.8000 | 0 | 0.4899 | — | — | 0.3755 | 0.9638 |
| scenario | cpu_positive | 5 | 5 | 5 | 0 | 0 | 0 | 1.0000 | 1.0000 | 1.0000 | — | 0.5655 | 1 | 0.5655 | 1 | — | — |

## Estatísticas descritivas

| scope | name | metric | n | mean | std | median | iqr | min | max |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| global | all | W | 75 | 0.4898 | 0.2311 | 0.4998 | 0.2328 | 0.0000 | 0.9001 |
| global | all | cpu_cost_usd | 75 | 12.9864 | 7.4651 | 14.5551 | 3.4834 | 0.0000 | 26.2348 |
| global | all | memory_cost_usd | 75 | 0.0762 | 0.2653 | 0.0064 | 0.0004 | 0.0000 | 1.0623 |
| global | all | total_cost_usd | 75 | 13.0626 | 7.3454 | 14.5611 | 3.4838 | 0.0000 | 26.2412 |
| global | all | error_percent | 75 | 0.0010 | 0.0026 | 0.0004 | 0.0008 | 0.0000 | 0.0219 |
| global | all | detection_latency_seconds | 49 | 20.8162 | 13.9685 | 29.9974 | 29.9968 | 0.0000 | 30.0043 |
| group | boundary | W | 25 | 0.5000 | 0.0329 | 0.5001 | 0.0201 | 0.4500 | 0.5501 |
| group | boundary | cpu_cost_usd | 25 | 14.5739 | 0.9589 | 14.5744 | 0.5855 | 13.1158 | 16.0328 |
| group | boundary | memory_cost_usd | 25 | 0.0064 | 0.0000 | 0.0064 | 0.0000 | 0.0064 | 0.0064 |
| group | boundary | total_cost_usd | 25 | 14.5803 | 0.9589 | 14.5808 | 0.5855 | 13.1222 | 16.0392 |
| group | boundary | error_percent | 25 | 0.0004 | 0.0003 | 0.0004 | 0.0003 | 0.0001 | 0.0012 |
| group | boundary | detection_latency_seconds | 19 | 23.6834 | 12.5645 | 29.9980 | 0.0036 | 0.0001 | 30.0025 |
| scenario | cpu_boundary_45 | W | 5 | 0.4501 | 0.0001 | 0.4501 | 0.0000 | 0.4500 | 0.4502 |
| scenario | cpu_boundary_45 | cpu_cost_usd | 5 | 13.1180 | 0.0017 | 13.1177 | 0.0005 | 13.1158 | 13.1206 |
| scenario | cpu_boundary_45 | memory_cost_usd | 5 | 0.0064 | 0.0000 | 0.0064 | 0.0000 | 0.0064 | 0.0064 |
| scenario | cpu_boundary_45 | total_cost_usd | 5 | 13.1244 | 0.0017 | 13.1241 | 0.0005 | 13.1222 | 13.1270 |
| scenario | cpu_boundary_45 | error_percent | 5 | 0.0004 | 0.0004 | 0.0002 | 0.0003 | 0.0001 | 0.0010 |
| scenario | cpu_boundary_45 | detection_latency_seconds | 0 | — | — | — | — | — | — |
| group | baseline | W | 20 | 0.3910 | 0.4102 | 0.3319 | 0.7229 | 0.0000 | 0.9001 |
| group | baseline | cpu_cost_usd | 20 | 6.5583 | 11.6533 | 0.0007 | 6.5586 | 0.0000 | 26.2348 |
| group | baseline | memory_cost_usd | 20 | 0.2688 | 0.4700 | 0.0064 | 0.2656 | 0.0000 | 1.0623 |
| group | baseline | total_cost_usd | 20 | 6.8271 | 11.5064 | 0.5357 | 7.3491 | 0.0000 | 26.2412 |
| group | baseline | error_percent | 20 | 0.0027 | 0.0047 | 0.0018 | 0.0025 | 0.0000 | 0.0219 |
| group | baseline | detection_latency_seconds | 10 | 20.9992 | 14.4899 | 29.9972 | 22.4986 | 0.0011 | 29.9997 |
| scenario | cpu_negative | W | 5 | 0.0001 | 0.0001 | 0.0001 | 0.0001 | 0.0000 | 0.0001 |
| scenario | cpu_negative | cpu_cost_usd | 5 | 0.0018 | 0.0007 | 0.0019 | 0.0007 | 0.0012 | 0.0028 |
| scenario | cpu_negative | memory_cost_usd | 5 | 0.0064 | 0.0000 | 0.0064 | 0.0000 | 0.0064 | 0.0064 |
| scenario | cpu_negative | total_cost_usd | 5 | 0.0082 | 0.0007 | 0.0083 | 0.0007 | 0.0076 | 0.0092 |
| scenario | cpu_negative | error_percent | 5 | 0.0022 | 0.0014 | 0.0023 | 0.0005 | 0.0003 | 0.0042 |
| scenario | cpu_negative | detection_latency_seconds | 0 | — | — | — | — | — | — |
| group | dynamic | W | 30 | 0.5472 | 0.1224 | 0.4996 | 0.2708 | 0.4247 | 0.7322 |
| group | dynamic | cpu_cost_usd | 30 | 15.9489 | 3.5665 | 14.5602 | 7.8925 | 12.3775 | 21.3397 |
| group | dynamic | memory_cost_usd | 30 | 0.0061 | 0.0002 | 0.0060 | 0.0001 | 0.0058 | 0.0071 |
| group | dynamic | total_cost_usd | 30 | 15.9550 | 3.5664 | 14.5667 | 7.8924 | 12.3834 | 21.3457 |
| group | dynamic | error_percent | 30 | 0.0005 | 0.0004 | 0.0003 | 0.0005 | 0.0000 | 0.0012 |
| group | dynamic | detection_latency_seconds | 20 | 18.0007 | 15.0776 | 29.9974 | 29.9973 | 0.0000 | 30.0043 |
| scenario | cpu_periodic_spikes | W | 10 | 0.4298 | 0.0020 | 0.4307 | 0.0013 | 0.4247 | 0.4310 |
| scenario | cpu_periodic_spikes | cpu_cost_usd | 10 | 12.5263 | 0.0572 | 12.5533 | 0.0381 | 12.3775 | 12.5615 |
| scenario | cpu_periodic_spikes | memory_cost_usd | 10 | 0.0060 | 0.0001 | 0.0060 | 0.0001 | 0.0058 | 0.0061 |
| scenario | cpu_periodic_spikes | total_cost_usd | 10 | 12.5323 | 0.0573 | 12.5594 | 0.0380 | 12.3834 | 12.5676 |
| scenario | cpu_periodic_spikes | error_percent | 10 | 0.0005 | 0.0004 | 0.0003 | 0.0006 | 0.0001 | 0.0012 |
| scenario | cpu_periodic_spikes | detection_latency_seconds | 3 | 0.0029 | 0.0026 | 0.0034 | 0.0026 | 0.0000 | 0.0053 |
| scenario | cpu_threshold_oscillation | W | 10 | 0.4996 | 0.0004 | 0.4996 | 0.0004 | 0.4988 | 0.5001 |
| scenario | cpu_threshold_oscillation | cpu_cost_usd | 10 | 14.5600 | 0.0100 | 14.5602 | 0.0092 | 14.5379 | 14.5746 |
| scenario | cpu_threshold_oscillation | memory_cost_usd | 10 | 0.0062 | 0.0003 | 0.0061 | 0.0001 | 0.0060 | 0.0071 |
| scenario | cpu_threshold_oscillation | total_cost_usd | 10 | 14.5662 | 0.0100 | 14.5667 | 0.0092 | 14.5440 | 14.5807 |
| scenario | cpu_threshold_oscillation | error_percent | 10 | 0.0004 | 0.0004 | 0.0003 | 0.0005 | 0.0000 | 0.0011 |
| scenario | cpu_threshold_oscillation | detection_latency_seconds | 7 | 21.4287 | 14.6370 | 29.9974 | 15.0012 | 0.0021 | 30.0024 |
| scenario | memory_negative | W | 5 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| scenario | memory_negative | cpu_cost_usd | 5 | 0.0001 | 0.0001 | 0.0000 | 0.0001 | 0.0000 | 0.0002 |
| scenario | memory_negative | memory_cost_usd | 5 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| scenario | memory_negative | total_cost_usd | 5 | 0.0001 | 0.0001 | 0.0000 | 0.0001 | 0.0000 | 0.0002 |
| scenario | memory_negative | error_percent | 5 | 0.0025 | 0.0013 | 0.0027 | 0.0015 | 0.0012 | 0.0044 |
| scenario | memory_negative | detection_latency_seconds | 0 | — | — | — | — | — | — |
| scenario | cpu_high_low_alternating | W | 10 | 0.7123 | 0.0108 | 0.7135 | 0.0120 | 0.6965 | 0.7322 |
| scenario | cpu_high_low_alternating | cpu_cost_usd | 10 | 20.7605 | 0.3134 | 20.7953 | 0.3510 | 20.2988 | 21.3397 |
| scenario | cpu_high_low_alternating | memory_cost_usd | 10 | 0.0060 | 0.0001 | 0.0060 | 0.0000 | 0.0059 | 0.0063 |
| scenario | cpu_high_low_alternating | total_cost_usd | 10 | 20.7666 | 0.3134 | 20.8013 | 0.3510 | 20.3051 | 21.3457 |
| scenario | cpu_high_low_alternating | error_percent | 10 | 0.0005 | 0.0003 | 0.0004 | 0.0004 | 0.0001 | 0.0012 |
| scenario | cpu_high_low_alternating | detection_latency_seconds | 10 | 21.0005 | 14.4910 | 29.9984 | 22.4992 | 0.0003 | 30.0043 |
| scenario | cpu_boundary_49 | W | 5 | 0.4900 | 0.0001 | 0.4900 | 0.0002 | 0.4899 | 0.4901 |
| scenario | cpu_boundary_49 | cpu_cost_usd | 5 | 14.2817 | 0.0026 | 14.2827 | 0.0049 | 14.2789 | 14.2842 |
| scenario | cpu_boundary_49 | memory_cost_usd | 5 | 0.0064 | 0.0000 | 0.0064 | 0.0000 | 0.0064 | 0.0064 |
| scenario | cpu_boundary_49 | total_cost_usd | 5 | 14.2881 | 0.0026 | 14.2891 | 0.0049 | 14.2853 | 14.2906 |
| scenario | cpu_boundary_49 | error_percent | 5 | 0.0003 | 0.0001 | 0.0003 | 0.0001 | 0.0001 | 0.0004 |
| scenario | cpu_boundary_49 | detection_latency_seconds | 5 | 29.9984 | 0.0021 | 29.9989 | 0.0030 | 29.9957 | 30.0007 |
| scenario | memory_positive | W | 5 | 0.6639 | 0.0001 | 0.6639 | 0.0001 | 0.6638 | 0.6639 |
| scenario | memory_positive | cpu_cost_usd | 5 | 0.0000 | 0.0001 | 0.0000 | 0.0000 | 0.0000 | 0.0002 |
| scenario | memory_positive | memory_cost_usd | 5 | 1.0623 | 0.0001 | 1.0623 | 0.0001 | 1.0622 | 1.0623 |
| scenario | memory_positive | total_cost_usd | 5 | 1.0623 | 0.0001 | 1.0623 | 0.0000 | 1.0622 | 1.0624 |
| scenario | memory_positive | error_percent | 5 | 0.0059 | 0.0090 | 0.0021 | 0.0022 | 0.0000 | 0.0219 |
| scenario | memory_positive | detection_latency_seconds | 5 | 23.9989 | 13.4149 | 29.9971 | 0.0024 | 0.0017 | 29.9997 |
| scenario | cpu_boundary_51 | W | 5 | 0.5100 | 0.0001 | 0.5100 | 0.0000 | 0.5099 | 0.5101 |
| scenario | cpu_boundary_51 | cpu_cost_usd | 5 | 14.8641 | 0.0016 | 14.8638 | 0.0014 | 14.8625 | 14.8666 |
| scenario | cpu_boundary_51 | memory_cost_usd | 5 | 0.0064 | 0.0000 | 0.0064 | 0.0000 | 0.0064 | 0.0064 |
| scenario | cpu_boundary_51 | total_cost_usd | 5 | 14.8705 | 0.0016 | 14.8702 | 0.0014 | 14.8689 | 14.8730 |
| scenario | cpu_boundary_51 | error_percent | 5 | 0.0004 | 0.0002 | 0.0004 | 0.0003 | 0.0001 | 0.0007 |
| scenario | cpu_boundary_51 | detection_latency_seconds | 5 | 11.9993 | 16.4296 | 0.0016 | 29.9958 | 0.0001 | 29.9973 |
| scenario | cpu_boundary_55 | W | 5 | 0.5500 | 0.0001 | 0.5500 | 0.0001 | 0.5500 | 0.5501 |
| scenario | cpu_boundary_55 | cpu_cost_usd | 5 | 16.0313 | 0.0010 | 16.0311 | 0.0013 | 16.0304 | 16.0328 |
| scenario | cpu_boundary_55 | memory_cost_usd | 5 | 0.0064 | 0.0000 | 0.0064 | 0.0000 | 0.0064 | 0.0064 |
| scenario | cpu_boundary_55 | total_cost_usd | 5 | 16.0377 | 0.0010 | 16.0375 | 0.0013 | 16.0368 | 16.0392 |
| scenario | cpu_boundary_55 | error_percent | 5 | 0.0005 | 0.0002 | 0.0004 | 0.0002 | 0.0002 | 0.0008 |
| scenario | cpu_boundary_55 | detection_latency_seconds | 5 | 29.9997 | 0.0018 | 29.9994 | 0.0014 | 29.9980 | 30.0025 |
| scenario | cpu_boundary_50 | W | 5 | 0.5001 | 0.0001 | 0.5001 | 0.0001 | 0.5000 | 0.5001 |
| scenario | cpu_boundary_50 | cpu_cost_usd | 5 | 14.5742 | 0.0012 | 14.5744 | 0.0018 | 14.5730 | 14.5758 |
| scenario | cpu_boundary_50 | memory_cost_usd | 5 | 0.0064 | 0.0000 | 0.0064 | 0.0000 | 0.0064 | 0.0064 |
| scenario | cpu_boundary_50 | total_cost_usd | 5 | 14.5806 | 0.0012 | 14.5808 | 0.0018 | 14.5794 | 14.5822 |
| scenario | cpu_boundary_50 | error_percent | 5 | 0.0006 | 0.0004 | 0.0005 | 0.0003 | 0.0001 | 0.0012 |
| scenario | cpu_boundary_50 | detection_latency_seconds | 4 | 22.4992 | 14.9980 | 29.9974 | 7.5011 | 0.0023 | 30.0000 |
| scenario | cpu_positive | W | 5 | 0.9000 | 0.0001 | 0.9000 | 0.0001 | 0.8998 | 0.9001 |
| scenario | cpu_positive | cpu_cost_usd | 5 | 26.2313 | 0.0034 | 26.2315 | 0.0022 | 26.2259 | 26.2348 |
| scenario | cpu_positive | memory_cost_usd | 5 | 0.0064 | 0.0000 | 0.0064 | 0.0000 | 0.0064 | 0.0064 |
| scenario | cpu_positive | total_cost_usd | 5 | 26.2377 | 0.0034 | 26.2379 | 0.0022 | 26.2323 | 26.2412 |
| scenario | cpu_positive | error_percent | 5 | 0.0001 | 0.0001 | 0.0002 | 0.0002 | 0.0000 | 0.0003 |
| scenario | cpu_positive | detection_latency_seconds | 5 | 17.9996 | 16.4302 | 29.9973 | 29.9976 | 0.0011 | 29.9995 |
