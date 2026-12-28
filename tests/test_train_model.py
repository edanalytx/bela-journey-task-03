import pandas as pd

from src.train_model import add_day_facts, cross_validate, mae


def test_day_facts():
    rows = add_day_facts(pd.DataFrame({'sale_date': ['2025-01-01', '2025-02-07', '2025-02-08']}))
    assert list(rows['month_start']) == [1, 1, 0] and list(rows['day_no']) == [0, 37, 38]


def test_ac1_ac3_same_cross_validation_score_on_every_run():
    days = pd.date_range('2025-01-01', periods=60)
    rows = add_day_facts(pd.DataFrame({'sale_date': days.strftime('%Y-%m-%d'), 'product_code': 'G1', 'weekday': days.day_name(),
                                       'offer': 0, 'units_sold': 20 + days.dayofweek}))
    assert cross_validate(rows, 'V2', 10) == cross_validate(rows, 'V2', 10) < cross_validate(rows, 'V1', 10)


def test_ac2_average_error_counts_up_and_down():
    assert mae(pd.Series([60, 17]), pd.Series([52, 20])) == 5.5
