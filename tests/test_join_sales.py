"""One test for each point, on 8 entries worked out by hand."""
from pathlib import Path

import pandas as pd

from src.join_sales import build

F = Path(__file__).parent / 'fixtures'
CLEAN, REJECTED, COUNTS = build(*(pd.read_csv(F / f'{f}.csv') for f in ('till', 'offers', 'products', 'closed_days')))
ROWS = CLEAN.set_index('entry_no')


def test_ac1_units_and_offer_days():
    assert (ROWS.loc['E1', 'units_sold'], ROWS.loc['E1', 'offer'], ROWS.loc['E1', 'weekday']) == (42, 1, 'Saturday')
    assert ROWS.loc['E2', 'offer'] == 0 and ROWS.loc['E7', 'offer'] == 1       # the day after, and the first day


def test_ac2_bad_entries_have_a_reason():
    assert REJECTED.set_index('entry_no')['reason'].to_dict() == {'E3': 'unknown_product', 'E4': 'bad_units',
                                                                  'E5': 'bad_units', 'E6': 'shop_closed'}


def test_ac3_a_repeat_is_kept_once():
    assert (CLEAN['entry_no'] == 'E1').sum() == 1 and COUNTS['repeats_removed'] == 1


def test_ac4_the_counts_add_up():
    assert COUNTS['entries_read'] == COUNTS['repeats_removed'] + COUNTS['rejected'] + COUNTS['kept'] == 8


def test_ac2_closed_days_are_compared_as_real_dates():
    till = pd.DataFrame({'entry_no': ['X1', 'X2'], 'date': ['01/05/2025', '05/01/2025'], 'product_code': ['G1'] * 2,
                         'counter_units': [4, 4], 'app_units': [0, 0]})
    closed = pd.DataFrame({'closed_on': ['2025-05-01']})       # 1 May, not 5 January
    _, rejected, _ = build(till, pd.read_csv(F / 'offers.csv'), pd.read_csv(F / 'products.csv'), closed)
    assert rejected.set_index('entry_no')['reason'].to_dict() == {'X1': 'shop_closed'}
