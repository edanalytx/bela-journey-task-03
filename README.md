# Daily demand forecast for a supermarket

Joins the till with the offer calendar, January to September 2025.

## Run it

```bash
make setup
make data
make test
```

`make data` writes the clean sales to `data/processed/sales.csv`, the bad entries with a reason to `data/processed/rejected_entries.csv` and the counts to `reports/data_quality.json`.

## Data dictionary

`data/processed/sales.csv`: one row for each clean entry.

| Column | Meaning | Unit |
| --- | --- | --- |
| `entry_no` | Number of the till entry | Code, like E00001 |
| `sale_date` | Day of the sale | Date, YYYY-MM-DD |
| `product_code` | Code of the product | Code, like G128 |
| `product_name` | Name of the product, from `products.csv` | Name |
| `category` | Group of the product, from `products.csv` | Name |
| `weekday` | Weekday of the sale | Monday to Sunday |
| `units_sold` | Sold at the counter and in the app together | units |
| `offer` | 1 if the day is inside an offer of that product | 0 or 1 |

`make baseline` splits the sales by date and writes a simple demand rule and its error to `reports/demand/`.

`make train` compares two random forests on the training days and scores the better one once on September.
