from __future__ import annotations

import json
import math
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATASET_PATH = PROJECT_ROOT / 'dataset' / 'synthetic' / 'parksense_synthetic_10k.csv'
METADATA_PATH = PROJECT_ROOT / 'dataset' / 'metadata' / 'column_metadata.json'
REPORTS_DIR = PROJECT_ROOT / 'ml' / 'reports'
VIZ_DIR = PROJECT_ROOT / 'ml' / 'visualizations'

TARGET_CANDIDATES = ['availability_probability', 'occupancy_percentage', 'predicted_occupancy']
IDENTIFIER_COLUMNS = {'record_id', 'parking_id', 'parking_name'}
DERIVED_FEATURES = {
    'timestamp', 'hour', 'minute', 'day', 'week', 'month', 'season', 'weekend', 'holiday', 'peak_hour',
    'traffic_density', 'road_congestion', 'eta', 'distance', 'walking_distance', 'historical_occupancy',
    'average_daily_occupancy', 'weekly_occupancy', 'monthly_occupancy', 'predicted_occupancy',
    'occupancy_percentage', 'availability_probability'
}
TIME_FEATURES = {
    'timestamp', 'hour', 'minute', 'day', 'week', 'month', 'season', 'weekend', 'holiday', 'peak_hour'
}
BOOLEAN_TRUE_VALUES = {'true', '1', 'yes', 'y'}
BOOLEAN_FALSE_VALUES = {'false', '0', 'no', 'n'}


@dataclass(frozen=True)
class AnalysisResult:
    dataframe: pd.DataFrame
    metadata: list[dict[str, Any]]
    type_map: dict[str, list[str]]
    summary: dict[str, Any]
    numeric_columns: list[str]
    categorical_columns: list[str]
    boolean_columns: list[str]
    datetime_columns: list[str]
    target_columns: list[str]
    derived_columns: list[str]


def ensure_directories() -> None:
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    VIZ_DIR.mkdir(parents=True, exist_ok=True)


def load_metadata() -> list[dict[str, Any]]:
    with METADATA_PATH.open('r', encoding='utf-8') as handle:
        return json.load(handle)


def coerce_boolean_series(series: pd.Series) -> pd.Series:
    if pd.api.types.is_bool_dtype(series):
        return series

    normalized = series.astype('string').str.strip().str.lower()
    if normalized.dropna().isin(BOOLEAN_TRUE_VALUES | BOOLEAN_FALSE_VALUES).all():
        return normalized.map(lambda value: True if value in BOOLEAN_TRUE_VALUES else False if value in BOOLEAN_FALSE_VALUES else pd.NA).astype('boolean')
    return series


def load_dataset() -> pd.DataFrame:
    df = pd.read_csv(DATASET_PATH)
    if 'timestamp' in df.columns:
        df['timestamp'] = pd.to_datetime(df['timestamp'], utc=True, errors='coerce')

    for column in df.columns:
        if column == 'timestamp':
            continue
        df[column] = coerce_boolean_series(df[column])

    return df


def infer_feature_types(df: pd.DataFrame, metadata: list[dict[str, Any]]) -> dict[str, list[str]]:
    metadata_type_map = {item['column']: item.get('data_type', '') for item in metadata}
    boolean_columns: list[str] = []
    datetime_columns: list[str] = []
    numeric_columns: list[str] = []
    categorical_columns: list[str] = []
    target_columns: list[str] = []
    derived_columns: list[str] = []

    for column in df.columns:
        inferred_type = metadata_type_map.get(column, '')
        series = df[column]

        if column in TARGET_CANDIDATES:
            target_columns.append(column)

        if column in DERIVED_FEATURES:
            derived_columns.append(column)

        if column == 'timestamp' or inferred_type == 'datetime' or pd.api.types.is_datetime64_any_dtype(series):
            datetime_columns.append(column)
        elif inferred_type == 'boolean' or pd.api.types.is_bool_dtype(series):
            boolean_columns.append(column)
        elif inferred_type in {'integer', 'float'} or pd.api.types.is_numeric_dtype(series):
            numeric_columns.append(column)
        else:
            categorical_columns.append(column)

    return {
        'numeric': numeric_columns,
        'categorical': categorical_columns,
        'boolean': boolean_columns,
        'datetime': datetime_columns,
        'target': target_columns,
        'derived': derived_columns,
    }


def safe_mode(series: pd.Series) -> Any:
    modes = series.mode(dropna=True)
    if modes.empty:
        return None
    return modes.iloc[0]


def build_numeric_statistics(df: pd.DataFrame, numeric_columns: list[str]) -> dict[str, dict[str, Any]]:
    stats: dict[str, dict[str, Any]] = {}
    for column in numeric_columns:
        series = pd.to_numeric(df[column], errors='coerce')
        stats[column] = {
            'mean': float(series.mean()),
            'median': float(series.median()),
            'mode': float(safe_mode(series)) if pd.notna(safe_mode(series)) else None,
            'std': float(series.std()),
            'min': float(series.min()),
            'max': float(series.max()),
            'variance': float(series.var()),
            'q1': float(series.quantile(0.25)),
            'q3': float(series.quantile(0.75)),
        }
    return stats


def detect_outliers(df: pd.DataFrame, numeric_columns: list[str]) -> dict[str, dict[str, Any]]:
    outliers: dict[str, dict[str, Any]] = {}
    for column in numeric_columns:
        series = pd.to_numeric(df[column], errors='coerce')
        q1 = series.quantile(0.25)
        q3 = series.quantile(0.75)
        iqr = q3 - q1
        lower = q1 - 1.5 * iqr
        upper = q3 + 1.5 * iqr
        count = int(((series < lower) | (series > upper)).sum())
        outliers[column] = {
            'count': count,
            'ratio': round(count / len(series), 6),
            'lower_bound': float(lower),
            'upper_bound': float(upper),
        }
    return outliers


def compute_skewness(df: pd.DataFrame, numeric_columns: list[str]) -> dict[str, float]:
    return {column: float(pd.to_numeric(df[column], errors='coerce').skew()) for column in numeric_columns}


def compute_feature_correlations(df: pd.DataFrame, numeric_columns: list[str]) -> pd.DataFrame:
    numeric_df = df[numeric_columns].apply(pd.to_numeric, errors='coerce')
    return numeric_df.corr(numeric_only=True)


def top_correlations(correlation_matrix: pd.DataFrame, target_column: str, limit: int = 12) -> list[dict[str, Any]]:
    if target_column not in correlation_matrix.columns:
        return []

    target_series = correlation_matrix[target_column].drop(labels=[target_column]).abs().sort_values(ascending=False)
    results: list[dict[str, Any]] = []
    for feature, score in target_series.head(limit).items():
        results.append({'feature': feature, 'correlation': float(correlation_matrix.loc[feature, target_column]), 'abs_correlation': float(score)})
    return results


def detect_class_imbalance(df: pd.DataFrame, columns: list[str]) -> dict[str, dict[str, Any]]:
    results: dict[str, dict[str, Any]] = {}
    for column in columns:
        series = df[column].astype('string')
        frequencies = series.value_counts(dropna=False)
        top_label = frequencies.index[0]
        top_ratio = float(frequencies.iloc[0] / len(series))
        results[column] = {
            'top_label': str(top_label),
            'top_ratio': round(top_ratio, 6),
            'unique_values': int(series.nunique(dropna=True)),
            'distribution': frequencies.head(10).to_dict(),
        }
    return results


def summarize_dataset(df: pd.DataFrame, metadata: list[dict[str, Any]]) -> AnalysisResult:
    type_map = infer_feature_types(df, metadata)
    numeric_columns = type_map['numeric']
    categorical_columns = type_map['categorical']
    boolean_columns = type_map['boolean']
    datetime_columns = type_map['datetime']
    target_columns = type_map['target']
    derived_columns = type_map['derived']

    missing_values = df.isna().sum().to_dict()
    unique_values = {column: int(df[column].nunique(dropna=True)) for column in df.columns}
    numeric_statistics = build_numeric_statistics(df, numeric_columns)
    outlier_summary = detect_outliers(df, numeric_columns)
    skewness = compute_skewness(df, numeric_columns)
    correlation_matrix = compute_feature_correlations(df, numeric_columns)
    top_target = target_columns[0] if target_columns else numeric_columns[-1]
    correlation_summary = top_correlations(correlation_matrix, top_target)

    class_imbalance_columns = [
        column for column in categorical_columns + boolean_columns if column in df.columns and unique_values.get(column, 0) > 1
    ]
    class_imbalance = detect_class_imbalance(df, class_imbalance_columns)

    summary = {
        'dataset': {
            'rows': int(len(df)),
            'columns': int(df.shape[1]),
            'missing_values': int(df.isna().sum().sum()),
            'duplicate_rows': int(df.duplicated().sum()),
            'column_missing_values': missing_values,
            'unique_values': unique_values,
        },
        'numeric_statistics': numeric_statistics,
        'outliers': outlier_summary,
        'skewness': skewness,
        'correlations': {
            'target_column': top_target,
            'top_correlations': correlation_summary,
        },
        'class_imbalance': class_imbalance,
        'feature_classification': type_map,
    }

    return AnalysisResult(
        dataframe=df,
        metadata=metadata,
        type_map=type_map,
        summary=summary,
        numeric_columns=numeric_columns,
        categorical_columns=categorical_columns,
        boolean_columns=boolean_columns,
        datetime_columns=datetime_columns,
        target_columns=target_columns,
        derived_columns=derived_columns,
    )


def feature_recommendations(result: AnalysisResult) -> dict[str, Any]:
    df = result.dataframe
    numeric_columns = result.numeric_columns
    preferred_targets = ['availability_probability', 'occupancy_percentage', 'predicted_occupancy']
    target_column = next((column for column in preferred_targets if column in df.columns), result.target_columns[0] if result.target_columns else 'availability_probability')
    correlation_matrix = compute_feature_correlations(df, numeric_columns)
    top_correlated = top_correlations(correlation_matrix, target_column, limit=10)

    features_to_remove = [column for column in ['record_id', 'parking_id', 'parking_name'] if column in df.columns]
    leakage_columns = [column for column in ['predicted_occupancy'] if column in df.columns]
    if target_column == 'availability_probability':
        leakage_columns.extend([column for column in ['occupancy_percentage'] if column in df.columns])
    elif target_column == 'occupancy_percentage':
        leakage_columns.extend([column for column in ['availability_probability'] if column in df.columns])
    features_to_remove.extend(leakage_columns)

    features_to_encode = [
        column for column in ['parking_type', 'parking_zone', 'city', 'season', 'weather_condition', 'event_type', 'vehicle_type']
        if column in df.columns
    ]
    features_to_scale = [
        column for column in [
            'latitude', 'longitude', 'capacity', 'occupied_slots', 'available_slots', 'parking_cost', 'security_rating',
            'hour', 'minute', 'day', 'week', 'month', 'traffic_density', 'average_speed', 'road_congestion', 'eta',
            'distance', 'walking_distance', 'temperature', 'humidity', 'rainfall', 'wind_speed', 'expected_crowd',
            'event_distance', 'historical_occupancy', 'average_daily_occupancy', 'weekly_occupancy', 'monthly_occupancy',
            'preferred_distance', 'preferred_cost', 'predicted_occupancy', 'occupancy_percentage'
        ]
        if column in df.columns
    ]
    features_to_normalize = [
        column for column in ['parking_cost', 'eta', 'distance', 'walking_distance', 'rainfall', 'expected_crowd', 'event_distance', 'preferred_cost']
        if column in df.columns
    ]

    derived_feature_suggestions = [
        'occupancy_utilization = occupied_slots / capacity',
        'free_space_ratio = available_slots / capacity',
        'cost_per_km = parking_cost / max(distance, 0.1)',
        'event_pressure = expected_crowd / max(event_distance, 0.1)',
        'travel_efficiency = average_speed / max(eta, 1.0)',
        'weather_severity = rainfall + wind_speed + humidity',
        'congestion_load = traffic_density * road_congestion',
        'parking_density = occupied_slots / max(capacity, 1)',
    ]
    time_features = [
        'day_of_week', 'is_weekend', 'is_holiday', 'is_peak_hour', 'hour_sin', 'hour_cos', 'month_sin', 'month_cos',
        'rolling_7d_mean_occupancy', 'rolling_7d_std_occupancy'
    ]
    interaction_features = [
        'traffic_density x rainfall',
        'traffic_density x road_congestion',
        'nearby_event x expected_crowd',
        'parking_cost x distance',
        'eta x traffic_density',
        'weekend x parking_zone',
        'holiday x peak_hour',
        'temperature x humidity'
    ]

    target_recommendation = {
        'primary_target': target_column,
        'secondary_target': 'occupancy_percentage' if target_column != 'occupancy_percentage' and 'occupancy_percentage' in df.columns else None,
        'target_type': 'regression',
        'reason': 'The dataset contains a continuous availability score that is suitable for supervised prediction without requiring label creation.'
    }

    algorithm_recommendations = [
        'HistGradientBoostingRegressor',
        'RandomForestRegressor',
        'GradientBoostingRegressor',
        'ExtraTreesRegressor',
        'XGBoostRegressor or LightGBMRegressor when available',
        'CatBoostRegressor for mixed categorical and numeric features'
    ]

    return {
        'target_recommendation': target_recommendation,
        'features_to_remove': features_to_remove,
        'features_to_encode': features_to_encode,
        'features_to_scale': features_to_scale,
        'features_to_normalize': features_to_normalize,
        'derived_feature_suggestions': derived_feature_suggestions,
        'time_feature_suggestions': time_features,
        'rolling_feature_suggestions': [
            '7-day rolling mean of occupancy by parking_id',
            '7-day rolling standard deviation of occupancy by parking_zone',
            '30-day rolling mean of availability_probability by city'
        ],
        'interaction_feature_suggestions': interaction_features,
        'top_correlated_features': top_correlated,
        'recommended_algorithms': algorithm_recommendations,
    }


def json_dump(path: Path, payload: dict[str, Any]) -> None:
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=True), encoding='utf-8')


def markdown_table(rows: list[dict[str, Any]], columns: list[str]) -> str:
    header = '| ' + ' | '.join(columns) + ' |'
    separator = '| ' + ' | '.join(['---'] * len(columns)) + ' |'
    body = []
    for row in rows:
        body.append('| ' + ' | '.join(str(row.get(column, '')) for column in columns) + ' |')
    return '\n'.join([header, separator, *body])


def format_number(value: Any, digits: int = 4) -> str:
    if value is None or (isinstance(value, float) and math.isnan(value)):
        return 'N/A'
    if isinstance(value, (int, np.integer)):
        return str(int(value))
    if isinstance(value, (float, np.floating)):
        return f'{float(value):.{digits}f}'
    return str(value)
