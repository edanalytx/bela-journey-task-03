"""Join the till with the offer calendar into one clean sales register."""
import json
from pathlib import Path

import pandas as pd

RAW = Path('data/raw')
OUT = Path('data/processed')
REPORT = Path('reports/data_quality.json')
DAY = '%d/%m/%Y'
COLUMNS = ['entry_no', 'sale_date', 'product_code', 'product_name', 'category', 'weekday', 'units_sold', 'offer']


def offer_days(offers):
    """One row for each product and day of an offer, first and last day included."""
    first, last = (pd.to_datetime(offers[c], format=DAY) for c in ('starts_on', 'ends_on'))
    days = pd.DataFrame({'product_code': offers['product_code'],
                         'sale_date': [pd.date_range(a, b) for a, b in zip(first, last)]})
    return days.explode('sale_date').astype({'sale_date': 'datetime64[ns]'}).drop_duplicates().assign(offer=1)


def reasons(rows, products, closed):
    """rows['sale_date'] is already a real date here: build() converts it first."""
    reason = pd.Series('', index=rows.index)
    reason[rows['sale_date'].isin(pd.to_datetime(closed['closed_on']))] = 'shop_closed'
    reason[~(rows['counter_units'] >= 0)] = 'bad_units'
    reason[~rows['product_code'].isin(products['product_code'])] = 'unknown_product'
    return reason


def build(till, offers, products, closed):
    once = till.drop_duplicates('entry_no').rename(columns={'date': 'sale_date'})
    once['sale_date'] = pd.to_datetime(once['sale_date'], format=DAY)
    reason = reasons(once, products, closed)
    rejected = once[reason != ''].assign(reason=reason[reason != ''])
    clean = once[reason == ''].merge(products, on='product_code', how='left', validate='many_to_one')
    clean = clean.merge(offer_days(offers), on=['product_code', 'sale_date'], how='left', validate='many_to_one')
    clean['offer'] = clean['offer'].fillna(0).astype(int)
    clean['units_sold'] = (clean['counter_units'] + clean['app_units'].fillna(0)).astype(int)
    clean['weekday'] = clean['sale_date'].dt.day_name()
    counts = {'entries_read': len(till), 'repeats_removed': len(till) - len(once), 'rejected': len(rejected),
              'kept': len(clean)}
    return clean[COLUMNS], rejected, counts


def main():
    clean, rejected, counts = build(*(pd.read_csv(RAW / f'{f}.csv') for f in (
        'shop_exports/till', 'shop_exports/offers', 'products', 'closed_days')))
    OUT.mkdir(parents=True, exist_ok=True)
    clean.to_csv(OUT / 'sales.csv', index=False, date_format='%Y-%m-%d')
    rejected.to_csv(OUT / 'rejected_entries.csv', index=False, date_format='%Y-%m-%d')
    REPORT.write_text(json.dumps(counts, indent=2) + '\n', encoding='utf-8')
    print(counts, rejected['reason'].value_counts().to_dict(), 'offer days:', int(clean['offer'].sum()))


if __name__ == '__main__':
    main()
