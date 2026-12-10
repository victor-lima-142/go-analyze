# Architecture Decision Records

Esta pasta contém os ADRs do projeto go-analyze, exigidos pela metodologia Design Science Research adotada no TCC. Cada arquivo registra uma decisão arquitetural relevante, sua motivação, alternativas e consequências.

Use este índice para rastrear a justificativa das decisões. Para o comportamento implementado e os valores padrão atuais, consulte a [configuração](../pkg/config/README.md) e o [mapa da aplicação](../internal/README.md). Os intervalos da avaliação Kubernetes estão nas [configurações do harness FinOps](../tests/finops-eval/README.md).

## Índice

- [0001 — Modelo de Custo de Referência (AWS Fargate)](0001-modelo-custo-fargate.md)
- [0002 — Janelas Temporais de Detecção (3d/7d)](0002-janelas-temporais-3d-7d.md)
- [0003 — Filtro Configurável de Observabilidade](0003-filtro-observabilidade.md)
- [0004 — Intervalo de Scraping 30s e Consolidação 1m](0004-scrape-30s-consolidate-1m.md)
- [0005 — Custo Hipotético vs. Custo Real](0005-custo-hipotetico-vs-real.md)
- [0006 — Detecção Sustentada e Sistema de Notificações](0006-deteccao-sustentada-e-notificacoes.md)
- [0007 — Instrumentação OpenTelemetry + Métricas Prometheus](0007-otel-e-prometheus-metrics.md)
- [0008 — Padrão Active Record para Persistência](0008-padrao-active-record.md)
- [0009 — Recálculo de Ratios sobre Totais no Consolidador](0009-recalculo-ratios-no-consolidator.md)
