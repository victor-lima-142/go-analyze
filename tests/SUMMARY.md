# Avaliação FinOps do go-analyze

A campanha expandida terminou em **10 de dezembro de 2026, às 09h19, no horário de São Paulo**. As **75 rodadas** foram válidas. Não houve rodadas inválidas, erros de execução ou notificações cruzadas. O preflight passou em 9 de 9 verificações. Os contratos passaram em 29 de 29 verificações HTTP e nas duas verificações semânticas.

## Calibração e replay offline

- O piloto de oito cenários expôs a perda de precisão dos timestamps na API de consolidação. O replay passou a usar os timestamps dos logs de consolidação quando disponíveis. Em `cpu_boundary_45`, a duração acima do limiar foi de 299,997930 s. A concordância do replay consolidado a 0,50 foi de **8/8 no piloto** e **40/40 no conjunto legado**.
- O cenário `cpu_periodic_spikes` passou a alternar 150 s de carga a 30% com 120 s a 95%. A verificação isolada foi válida e não registrou notificação cruzada. O `W_raw` variou de **0,3859 a 0,9760**, cruzando 0,50 apesar da janela de cinco minutos do Prometheus. O detector notificou nessa verificação. Na campanha, o cenário teve três falsos positivos em dez rodadas.
- Na campanha expandida, o replay consolidado concordou com **75/75** resultados de notificação a 0,50. A simulação baseada nos dados brutos concordou com **65/75 (86,67%)**.

## Resultado global a 0,50

| Rodadas válidas | TP | FN | FP | TN | Precisão (IC 95% de Wilson) | Recall (IC 95% de Wilson) | F1 |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 75 | 37 | 3 | 12 | 23 | 0,7551 (0,6191–0,8540) | 0,9250 (0,8014–0,9742) | 0,8315 |

As estatísticas globais abaixo usam desvio padrão amostral. A latência adicional foi medida nas 49 rodadas com notificação.

| Métrica | n | Média | Desvio padrão | Mediana |
|---|---:|---:|---:|---:|
| W consolidado | 75 | 0,4898 | 0,2311 | 0,4998 |
| Custo de CPU (USD/mês) | 75 | 12,9864 | 7,4651 | 14,5551 |
| Custo de memória (USD/mês) | 75 | 0,0762 | 0,2653 | 0,0064 |
| Custo total (USD/mês) | 75 | 13,0626 | 7,3454 | 14,5611 |
| Erro de auditoria (%) | 75 | 0,0010 | 0,0026 | 0,0004 |
| Latência adicional (s) | 49 | 20,8162 | 13,9685 | 29,9974 |

## Arquivos

- Campanha expandida, resultados por rodada e metadados. [`finops-eval/results_expanded/`](finops-eval/results_expanded/)
- Matrizes de confusão, intervalos de Wilson, sensibilidade de 0,30 a 0,70 e estatísticas por cenário e grupo. [`summary_tables.md`](finops-eval/results_expanded/analysis/summary_tables.md)
- Evidências por rodada e séries temporais. [`evidence/`](finops-eval/results_expanded/evidence/) · [`timeseries/`](finops-eval/results_expanded/timeseries/)
- 32 figuras em PNG e SVG. [Lista de caminhos](finops-eval/results_expanded/analysis/figures.txt)
- Piloto de oito cenários e verificação do cenário de picos. [`results_pilot/`](finops-eval/results_pilot/) · [`results_pilot_spikes/`](finops-eval/results_pilot_spikes/)

No Google Drive, a pasta `RESULTS-CONSOLIDATED/` corresponde ao conteúdo de `finops-eval/results_expanded/` no repositório.
