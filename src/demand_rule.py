"""A simple demand rule: the guess for a day is the average of the last four same weekdays in August."""
from pathlib import Path

import pandas as pd

DATA = Path('data/processed')
OUT = Path('reports/demand')
SPLIT, FIRST = '2025-09-01', '2025-08-04'
KEY = ['product_code', 'weekday']


def split(sales):
    return sales[sales['sale_date'] < SPLIT], sales[sales['sale_date'] >= SPLIT]


def usual_sales(train):
    last = train[train['sale_date'] >= FIRST]
    return last.groupby(KEY)['units_sold'].mean().round(2).rename('usual_units').reset_index()


def with_error(test, usual):
    rows = test.merge(usual, on=KEY, how='left', validate='many_to_one')
    return rows.assign(error=(rows['usual_units'] - rows['units_sold']).abs())


def rule_error(rows):
    return rows.groupby('category')['error'].agg(product_days='size', mae_units='mean').round(1).reset_index()


def summary(usual, rows, error):
    busy = usual.groupby('weekday')['usual_units'].sum()
    worst = error.loc[error['mae_units'].idxmax()]
    days = rows.groupby('offer')['error'].mean()
    return '\n'.join([
        '# A simple demand rule', '',
        f'- The busiest weekday is {busy.idxmax()}, with about {busy.max():.0f} units of all 12 products together.',
        f"- The largest error is in {worst['category']}: {worst['mae_units']:.1f} units per product and day, on average.",
        f'- The rule cannot know a day with an offer. There it is wrong by {days[1]:.1f} units, on other days by {days[0]:.1f}.', ''])


def main():
    sales = pd.read_csv(DATA / 'sales.csv')
    train, test = split(sales)
    train.to_csv(DATA / 'train.csv', index=False)
    test.to_csv(DATA / 'test.csv', index=False)
    usual = usual_sales(train)
    rows = with_error(test, usual)
    error = rule_error(rows)
    OUT.mkdir(parents=True, exist_ok=True)
    usual.to_csv(OUT / 'usual_sales.csv', index=False)
    error.to_csv(OUT / 'rule_error.csv', index=False)
    text = summary(usual, rows, error)
    (OUT / 'summary.md').write_text(text, encoding='utf-8')
    print(len(usual), len(train), len(test), rows['usual_units'].isna().sum(), error, text, sep='\n')


if __name__ == '__main__':
    main()
