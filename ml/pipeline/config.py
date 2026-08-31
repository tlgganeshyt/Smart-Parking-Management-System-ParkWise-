from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from ml.pipeline.pipeline_types import PipelineConfig, PipelinePaths


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_PATHS = PipelinePaths(
    root=PROJECT_ROOT,
    dataset_path=PROJECT_ROOT / 'dataset' / 'synthetic' / 'parksense_synthetic_10k.csv',
    metadata_path=PROJECT_ROOT / 'dataset' / 'metadata' / 'column_metadata.json',
    preprocessing_dir=PROJECT_ROOT / 'ml' / 'preprocessing',
    models_dir=PROJECT_ROOT / 'ml' / 'models',
    training_dir=PROJECT_ROOT / 'ml' / 'training',
    evaluation_dir=PROJECT_ROOT / 'ml' / 'evaluation',
    comparison_dir=PROJECT_ROOT / 'ml' / 'comparison',
    explainability_dir=PROJECT_ROOT / 'ml' / 'explainability',
    saved_models_dir=PROJECT_ROOT / 'ml' / 'saved_models',
    reports_dir=PROJECT_ROOT / 'ml' / 'reports',
    configs_dir=PROJECT_ROOT / 'ml' / 'configs',
    logs_dir=PROJECT_ROOT / 'ml' / 'logs',
)

DEFAULT_CONFIG = PipelineConfig(
    target='availability_probability',
    secondary_targets=['prediction_confidence', 'parking_risk_score'],
    random_state=42,
    train_size=0.8,
    val_size=0.1,
    test_size=0.1,
    leakage_columns=[
        'record_id',
        'parking_id',
        'parking_name',
        'timestamp',
        'occupied_slots',
        'available_slots',
        'occupancy_percentage',
        'predicted_occupancy',
        'historical_occupancy',
        'average_daily_occupancy',
        'weekly_occupancy',
        'monthly_occupancy',
    ],
    id_columns=['record_id', 'parking_id', 'parking_name'],
    date_columns=['timestamp'],
    numeric_fill_strategy='median',
    categorical_fill_strategy='most_frequent',
    max_samples_for_explainability=2000,
    leaderboard_primary_metric='r2',
    leaderboard_secondary_metric='rmse',
)


def ensure_directories(paths: PipelinePaths) -> None:
    for directory in [
        paths.preprocessing_dir,
        paths.models_dir,
        paths.training_dir,
        paths.evaluation_dir,
        paths.comparison_dir,
        paths.explainability_dir,
        paths.saved_models_dir,
        paths.reports_dir,
        paths.configs_dir,
        paths.logs_dir,
    ]:
        directory.mkdir(parents=True, exist_ok=True)


def write_default_configs(paths: PipelinePaths, config: PipelineConfig) -> None:
    training_config = {
        'target': config.target,
        'secondary_targets': config.secondary_targets,
        'random_state': config.random_state,
        'split_ratio': {
            'train': config.train_size,
            'validation': config.val_size,
            'test': config.test_size,
        },
        'feature_handling': {
            'id_columns': config.id_columns,
            'date_columns': config.date_columns,
            'leakage_columns': config.leakage_columns,
            'numeric_fill_strategy': config.numeric_fill_strategy,
            'categorical_fill_strategy': config.categorical_fill_strategy,
        },
        'evaluation_metrics': ['mae', 'rmse', 'r2', 'mape', 'training_time_seconds', 'prediction_time_seconds'],
    }
    model_config = {
        'models': {
            'RandomForestRegressor': {'n_estimators': 300, 'max_depth': 18, 'min_samples_split': 2, 'min_samples_leaf': 1, 'random_state': config.random_state, 'n_jobs': -1},
            'ExtraTreesRegressor': {'n_estimators': 300, 'max_depth': 20, 'min_samples_split': 2, 'min_samples_leaf': 1, 'random_state': config.random_state, 'n_jobs': -1},
            'GradientBoostingRegressor': {'n_estimators': 250, 'learning_rate': 0.05, 'max_depth': 3, 'random_state': config.random_state},
            'HistGradientBoostingRegressor': {'max_iter': 350, 'learning_rate': 0.05, 'max_depth': 8, 'random_state': config.random_state},
            'XGBoostRegressor': {'n_estimators': 400, 'learning_rate': 0.05, 'max_depth': 6, 'subsample': 0.85, 'colsample_bytree': 0.85, 'random_state': config.random_state},
            'LightGBMRegressor': {'n_estimators': 500, 'learning_rate': 0.05, 'num_leaves': 31, 'random_state': config.random_state},
            'CatBoostRegressor': {'iterations': 500, 'learning_rate': 0.05, 'depth': 8, 'loss_function': 'RMSE', 'verbose': False, 'random_seed': config.random_state},
        },
        'ranking': {
            'primary_metric': 'r2',
            'secondary_metric': 'rmse',
            'tertiary_metric': 'mae',
        },
    }
    (paths.configs_dir / 'training_config.json').write_text(json.dumps(training_config, indent=2), encoding='utf-8')
    (paths.configs_dir / 'model_config.json').write_text(json.dumps(model_config, indent=2), encoding='utf-8')


def load_json_config(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding='utf-8'))
