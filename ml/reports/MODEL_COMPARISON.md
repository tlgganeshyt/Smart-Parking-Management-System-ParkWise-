# Model Comparison

|   rank | model                         |   val_r2 |   val_rmse |   val_mae |
|-------:|:------------------------------|---------:|-----------:|----------:|
|      1 | GradientBoostingRegressor     | 0.854075 |  0.0522229 | 0.0415147 |
|      2 | CatBoostRegressor             | 0.849601 |  0.0530175 | 0.0422542 |
|      3 | HistGradientBoostingRegressor | 0.847624 |  0.0533648 | 0.0424838 |
|      4 | XGBoostRegressor              | 0.847593 |  0.0533701 | 0.0427047 |
|      5 | LightGBMRegressor             | 0.846864 |  0.0534978 | 0.0425835 |
|      6 | RandomForestRegressor         | 0.838222 |  0.0549866 | 0.0434085 |
|      7 | ExtraTreesRegressor           | 0.837528 |  0.0551043 | 0.0438468 |

## Summary
- Total compared models: 7
- Best validation R²: 0.854075
