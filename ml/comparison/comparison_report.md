# Model Comparison Report

## Leaderboard
|   rank | model                         |   val_r2 |   val_rmse |   val_mae |   training_time_seconds |   prediction_time_seconds |
|-------:|:------------------------------|---------:|-----------:|----------:|------------------------:|--------------------------:|
|      1 | GradientBoostingRegressor     | 0.854075 |  0.0522229 | 0.0415147 |               18.8129   |                 0.0477774 |
|      2 | CatBoostRegressor             | 0.849601 |  0.0530175 | 0.0422542 |                5.60263  |                 0.0188713 |
|      3 | HistGradientBoostingRegressor | 0.847624 |  0.0533648 | 0.0424838 |                4.06542  |                 0.155562  |
|      4 | XGBoostRegressor              | 0.847593 |  0.0533701 | 0.0427047 |                1.23401  |                 0.0242613 |
|      5 | LightGBMRegressor             | 0.846864 |  0.0534978 | 0.0425835 |                0.874929 |                 0.0854308 |
|      6 | RandomForestRegressor         | 0.838222 |  0.0549866 | 0.0434085 |                7.54387  |                 0.369757  |
|      7 | ExtraTreesRegressor           | 0.837528 |  0.0551043 | 0.0438468 |                5.12803  |                 0.345618  |

## Best Model
- Model: GradientBoostingRegressor
- Validation R²: 0.854075
- Validation RMSE: 0.052223
- Validation MAE: 0.041515

## Diagnostics
- prediction_vs_actual: C:/Users/AVRADEEP/OneDrive/Desktop/ParkSense-AI/ml/evaluation/prediction_vs_actual.png
- residual_plot: C:/Users/AVRADEEP/OneDrive/Desktop/ParkSense-AI/ml/evaluation/residual_plot.png
- error_distribution: C:/Users/AVRADEEP/OneDrive/Desktop/ParkSense-AI/ml/evaluation/error_distribution.png
- model_comparison_chart: C:/Users/AVRADEEP/OneDrive/Desktop/ParkSense-AI/ml/comparison/model_comparison_chart.png
- training_time_chart: C:/Users/AVRADEEP/OneDrive/Desktop/ParkSense-AI/ml/comparison/training_time_chart.png
- feature_importance_png: C:/Users/AVRADEEP/OneDrive/Desktop/ParkSense-AI/ml/evaluation/feature_importance.png

## Selection Rule
- Highest validation R² wins. Ties are broken by lower RMSE and then lower MAE.
