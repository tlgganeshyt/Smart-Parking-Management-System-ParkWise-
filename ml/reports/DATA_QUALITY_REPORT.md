# Data Quality Report

## Validation Summary
- Rows: 10000
- Columns: 52
- Missing values: 0
- Duplicate rows: 0

## Outlier Review
| Feature | Outliers | Outlier Ratio | Lower Bound | Upper Bound | Skewness |
| --- | --- | --- | --- | --- | --- |
| rainfall | 2324 | 0.232400 | 0.0000 | 0.0000 | 2.5554 |
| expected_crowd | 1758 | 0.175800 | 0.0000 | 0.0000 | 3.3110 |
| capacity | 574 | 0.057400 | -140.0000 | 924.0000 | 1.9419 |
| parking_cost | 507 | 0.050700 | -3.4850 | 17.2950 | 1.6418 |
| available_slots | 487 | 0.048700 | -66.0000 | 270.0000 | 2.1193 |
| predicted_occupancy | 473 | 0.047300 | -164.0000 | 748.0000 | 1.8085 |
| occupied_slots | 464 | 0.046400 | -163.0000 | 749.0000 | 1.7968 |
| preferred_cost | 461 | 0.046100 | -2.5600 | 12.6400 | 0.8976 |
| average_speed | 253 | 0.025300 | 25.7750 | 55.1750 | -1.1428 |
| eta | 171 | 0.017100 | -0.3450 | 18.0150 | 0.8576 |
| walking_distance | 127 | 0.012700 | -0.7150 | 2.6050 | 0.7153 |
| historical_occupancy | 45 | 0.004500 | 33.6113 | 110.5412 | -0.1620 |

## Class Imbalance Review
| Feature | Top Label | Top Ratio | Unique Values |
| --- | --- | --- | --- |
| record_id | rec_0000001 | 0.000100 | 10000 |
| parking_id | PK-SHO-0000001 | 0.000100 | 10000 |
| parking_name | CarePoint Parking Level 2 31 | 0.000800 | 5611 |
| parking_type | garage | 0.512600 | 3 |
| parking_zone | mall_district | 0.125500 | 10 |
| city | San Francisco | 0.415800 | 5 |
| season | summer | 0.261000 | 4 |
| weather_condition | clear | 0.356100 | 6 |
| event_type | none | 0.824200 | 9 |
| vehicle_type | sedan | 0.396200 | 5 |
| covered_parking | True | 0.921600 | 2 |
| ev_charging | False | 0.613000 | 2 |

## Notes
- No structural quality issues were found in the generated synthetic dataset.
- Identifier columns and target-like fields should be excluded from feature matrices when modeling.
- Slight skew is expected for demand and event-driven features because the dataset intentionally models real-world imbalance.
