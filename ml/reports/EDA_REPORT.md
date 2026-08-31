# EDA Report

## Dataset Overview
- Source file: C:/Users/AVRADEEP/OneDrive/Desktop/ParkSense-AI/dataset/synthetic/parksense_synthetic_10k.csv
- Rows: 10000
- Columns: 52
- Missing values: 0
- Duplicate rows: 0

## Feature Classification
- Numerical: 33
- Categorical: 10
- Boolean: 8
- Datetime: 1
- Target features: predicted_occupancy, occupancy_percentage, availability_probability
- Derived features: 22

## Key Targets
- Recommended target variable: availability_probability
- Secondary target candidate: occupancy_percentage

## Descriptive Statistics
| Feature | Mean | Median | Mode | Std Dev | Min | Max | Variance | Q1 | Q3 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| occupancy_percentage | 71.9090 | 72.1000 | 100.0000 | 14.3022 | 21.0300 | 100.0000 | 204.5537 | 62.2500 | 81.8200 |
| availability_probability | 0.3557 | 0.3527 | 0.1725 | 0.1389 | 0.0761 | 0.7901 | 0.0193 | 0.2434 | 0.4531 |
| eta | 9.0782 | 8.6900 | 6.6500 | 3.4817 | 2.7200 | 39.2100 | 12.1226 | 6.5400 | 11.1300 |
| traffic_density | 0.3987 | 0.3700 | 0.3500 | 0.1134 | 0.2400 | 0.7700 | 0.0129 | 0.3100 | 0.4900 |
| parking_cost | 7.6144 | 6.6800 | 4.0000 | 4.9143 | 0.0100 | 28.3400 | 24.1499 | 4.3075 | 9.5025 |
| walking_distance | 0.9889 | 0.9100 | 0.0900 | 0.6127 | 0.0500 | 3.8900 | 0.3754 | 0.5300 | 1.3600 |
| temperature | 19.0402 | 19.0000 | 14.9000 | 6.5015 | 5.0000 | 33.0000 | 42.2695 | 14.4000 | 23.7000 |
| rainfall | 2.2712 | 0.0000 | 0.0000 | 5.1161 | 0.0000 | 28.0000 | 26.1750 | 0.0000 | 0.0000 |

## Data Quality
- Missing values: 0
- Duplicate records: 0
- Outlier-prone numeric columns: 22
- Highest absolute skewness: expected_crowd

## Important Features
occupancy_percentage, historical_occupancy, average_daily_occupancy, weekly_occupancy, monthly_occupancy, traffic_density, road_congestion, average_speed

## Correlated Features
| Feature | Correlation | Abs Correlation |
| --- | --- | --- |
| occupancy_percentage | -0.9168 | 0.9168 |
| historical_occupancy | -0.8554 | 0.8554 |
| average_daily_occupancy | -0.8445 | 0.8445 |
| weekly_occupancy | -0.8409 | 0.8409 |
| monthly_occupancy | -0.8238 | 0.8238 |
| traffic_density | -0.8189 | 0.8189 |
| road_congestion | -0.7699 | 0.7699 |
| average_speed | 0.6743 | 0.6743 |
| eta | -0.4197 | 0.4197 |
| predicted_occupancy | -0.4055 | 0.4055 |

## Visualizations
- Histogram: C:/Users/AVRADEEP/OneDrive/Desktop/ParkSense-AI/ml/visualizations/histograms.png
- Box Plot: C:/Users/AVRADEEP/OneDrive/Desktop/ParkSense-AI/ml/visualizations/box_plots.png
- Correlation Heatmap: C:/Users/AVRADEEP/OneDrive/Desktop/ParkSense-AI/ml/visualizations/correlation_heatmap.png
- Scatter Plot: C:/Users/AVRADEEP/OneDrive/Desktop/ParkSense-AI/ml/visualizations/scatter_plots.png
- Pair Plot: C:/Users/AVRADEEP/OneDrive/Desktop/ParkSense-AI/ml/visualizations/pair_plot.png
- Violin Plot: C:/Users/AVRADEEP/OneDrive/Desktop/ParkSense-AI/ml/visualizations/violin_plot.png
- Count Plot: C:/Users/AVRADEEP/OneDrive/Desktop/ParkSense-AI/ml/visualizations/count_plot.png
- Distribution Plot: C:/Users/AVRADEEP/OneDrive/Desktop/ParkSense-AI/ml/visualizations/distribution_plot.png
- Time Series Plot: C:/Users/AVRADEEP/OneDrive/Desktop/ParkSense-AI/ml/visualizations/time_series_plot.png
- Feature Correlation Matrix: C:/Users/AVRADEEP/OneDrive/Desktop/ParkSense-AI/ml/visualizations/feature_correlation_matrix.png

## Findings
- Availability probability and occupancy percentage are the most useful target-like columns for supervised learning.
- Identifiers should be removed before modeling because they do not carry predictive value.
- Seasonal and traffic features are strongly predictive and should be preserved.
- Rainfall, ETA, and traffic density show the strongest operational signal among the engineered metrics.
