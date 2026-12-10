# Coleta periódica

O [scraper](scraper.go) calcula os indicadores na inicialização e a cada `SCRAPE_INTERVAL`, usando `DEFAULT_WINDOW` para a consulta. A cada ciclo bem-sucedido, persiste um scrape com o snapshot global e os itens por workload. Erros de cálculo ou persistência são registrados e o próximo ciclo continua no intervalo configurado.

O [consolidador](../consolidator/README.md) lê os snapshots gravados. Para testar o ciclo de coleta e as falhas de cálculo ou gravação com doubles, execute `go test ./internal/scraper` na raiz.
