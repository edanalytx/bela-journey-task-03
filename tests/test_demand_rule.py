"""One test for each point, on 8 entries worked out by hand."""
from pathlib import Path

import pandas as pd

from src.demand_rule import rule_error, split, summary, usual_sales, with_error

SALES = pd.read_csv(Path(__file__).parent / 'fixtures' / 'clean_sales.csv')
TRAIN, TEST = split(SALES)
USUAL = usual_sales(TRAIN)


def test_ac1_split_by_date_with_nothing_lost():
    assert TRAIN['sale_date'].max() < '2025-09-01' <= TEST['sale_date'].min()
    assert sorted([*TRAIN['entry_no'], *TEST['entry_no']]) == sorted(SALES['entry_no'])


def test_ac2_average_of_the_four_august_saturdays():
    assert USUAL.set_index('weekday').loc['Saturday', 'usual_units'] == 52.5       # 2 August (900) is not used


def test_ac3_errors_up_and_down_do_not_cancel():
    guess = pd.DataFrame({'product_code': ['G1', 'G1'], 'weekday': ['Saturday', 'Sunday'], 'usual_units': [52, 20]})
    error = rule_error(with_error(TEST, guess)).iloc[0]
    assert (error['product_days'], error['mae_units']) == (2, 5.5)


def test_ac4_summary_has_weekday_category_and_offers():
    rows = with_error(TEST, USUAL)
    text = summary(USUAL, rows, rule_error(rows))
    assert 'busiest weekday is Saturday' in text and 'Dairy' in text and 'offer' in text
