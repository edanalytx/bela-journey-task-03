# Which model and why

I chose **V2**, the forest with at least 3 days in each final group.

In 5-fold cross-validation on the training days, V1 was wrong by 11.48 units on average and V2 by 7.40. An offer day of one product on one weekday is rare. With groups of 20 days or more, V1 mixes these days with normal days. V2 can keep them apart.

On the test days in September the rule is wrong by 17.0 units and V2 by 8.4, so the model is 8.6 units better than the rule.

I used the test days one time, after the choice was final.
