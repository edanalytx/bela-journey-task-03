"""One test for each cleaning rule, each with its own tiny file, and one count test on the real data."""
import json
from pathlib import Path

import pandas as pd
import pytest

from src.join_sales import RAW, REPORT, build

F = Path(__file__).parent / 'fixtures'


def run(name):
    return build(pd.read_csv(F / f'rule_{name}.csv'), *(pd.read_csv(F / f'{f}.csv') for f in ('offers', 'products', 'closed_days')))


def check(name):
    clean, rejected, _ = run(name)
    assert list(clean['entry_no']) == ['G1E', 'G2E']
    assert rejected.set_index('entry_no')['reason'].to_dict() == {'B1': name}


def test_a_repeated_entry_is_kept_once():
    clean, _, counts = run('repeated')
    assert list(clean['entry_no']) == ['G1E', 'G2E'] and counts['repeats_removed'] == 1


def test_an_unknown_product_is_rejected():
    check('unknown_product')


def test_bad_units_are_rejected():
    check('bad_units')


def test_a_closed_day_is_rejected():
    check('shop_closed')


@pytest.mark.skipif(not REPORT.is_file(), reason='run make data first')
def test_the_real_counts_add_up_and_match_the_till():
    c = json.loads(REPORT.read_text(encoding='utf-8'))
    till = pd.read_csv(RAW / 'shop_exports/till.csv')['entry_no']
    assert c['entries_read'] == c['repeats_removed'] + c['rejected'] + c['kept'], f'The counts do not add up: {c}'
    # The sum alone stays right when repeats are kept, so count the different entries in the till too.
    assert c['rejected'] + c['kept'] == till.nunique(), f'{till.nunique()} different entries in the till, but: {c}'
