"""Compare two random forests on the training days, then use the better one once on the test days."""
from pathlib import Path

import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import KFold, cross_val_predict
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder

from src.demand_rule import DATA, OUT, usual_sales, with_error

MODEL = Path('models/demand_model.joblib')
LEAF = {'V1': 20, 'V2': 3}
WORDS, NUMBERS = ['product_code', 'weekday'], ['offer', 'month_start', 'day_no']


def add_day_facts(sales):
    day = pd.to_datetime(sales['sale_date'])
    return sales.assign(month_start=(day.dt.day <= 7).astype(int), day_no=(day - pd.Timestamp('2025-01-01')).dt.days)


def make_model(version, trees=100):
    columns = ColumnTransformer([('words', OneHotEncoder(handle_unknown='ignore'), WORDS), ('numbers', 'passthrough', NUMBERS)])
    return make_pipeline(columns, RandomForestRegressor(n_estimators=trees, min_samples_leaf=LEAF[version], random_state=1))


def mae(real, guess):
    return float((real - guess).abs().mean())


def cross_validate(train, version, trees=100):
    guess = cross_val_predict(make_model(version, trees), train[WORDS + NUMBERS], train['units_sold'],
                              cv=KFold(5, shuffle=True, random_state=1))
    return round(mae(train['units_sold'], guess), 2)


def main():
    train, test = (add_day_facts(pd.read_csv(DATA / f'{f}.csv')) for f in ('train', 'test'))
    cv = pd.DataFrame({'version': list(LEAF)})
    cv['cv_mae_units'] = [cross_validate(train, v) for v in cv['version']]
    best = cv.loc[cv['cv_mae_units'].idxmin(), 'version']
    model = make_model(best).fit(train[WORDS + NUMBERS], train['units_sold'])
    test['predicted_units'] = model.predict(test[WORDS + NUMBERS]).round().astype(int)
    rule = with_error(test, usual_sales(train))['error'].mean()
    scores = pd.DataFrame({'name': ['rule', 'model'], 'mae_units': [rule, mae(test['units_sold'], test['predicted_units'])]}).round(1)
    MODEL.parent.mkdir(exist_ok=True)
    joblib.dump(model, MODEL)
    cv.to_csv(OUT / 'cv_scores.csv', index=False)
    test[['entry_no', 'units_sold', 'predicted_units']].to_csv(OUT / 'predictions.csv', index=False)
    scores.to_csv(OUT / 'model_scores.csv', index=False)
    print(best, cv, scores, sep='\n')


if __name__ == '__main__':
    main()
