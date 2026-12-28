# Daily demand forecast for a supermarket

Joins the till with the offer calendar, January to September 2025.

## Run it

```bash
make setup
make data
make test
```

`make data` writes the clean sales to `data/processed/sales.csv`, the bad entries with a reason to `data/processed/rejected_entries.csv` and the counts to `reports/data_quality.json`.
