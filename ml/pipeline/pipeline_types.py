from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import pandas as pd


@dataclass(frozen=True)
class DatasetSplit:
    X_train: pd.DataFrame
    X_val: pd.DataFrame
    X_test: pd.DataFrame
    y_train: pd.Series
    y_val: pd.Series
    y_test: pd.Series


@dataclass(frozen=True)
class PreprocessingArtifacts:
    preprocessor: Any
    encoder: Any
    scaler: Any
    feature_names: list[str]
    feature_columns: list[str]
    categorical_columns: list[str]
    numerical_columns: list[str]


@dataclass(frozen=True)
class ModelSpec:
    name: str
    estimator: Any
    optional: bool = False
    source: str = 'sklearn'


@dataclass
class ModelResult:
    name: str
    estimator: Any
    status: str
    trained: bool = False
    skipped: bool = False
    error: str | None = None
    train_mae: float | None = None
    train_rmse: float | None = None
    train_r2: float | None = None
    train_mape: float | None = None
    val_mae: float | None = None
    val_rmse: float | None = None
    val_r2: float | None = None
    val_mape: float | None = None
    test_mae: float | None = None
    test_rmse: float | None = None
    test_r2: float | None = None
    test_mape: float | None = None
    training_time_seconds: float | None = None
    prediction_time_seconds: float | None = None
    feature_importances: list[dict[str, float]] = field(default_factory=list)
    transformed_feature_count: int | None = None


@dataclass(frozen=True)
class PipelinePaths:
    root: Path
    dataset_path: Path
    metadata_path: Path
    preprocessing_dir: Path
    models_dir: Path
    training_dir: Path
    evaluation_dir: Path
    comparison_dir: Path
    explainability_dir: Path
    saved_models_dir: Path
    reports_dir: Path
    configs_dir: Path
    logs_dir: Path


@dataclass(frozen=True)
class PipelineConfig:
    target: str
    secondary_targets: list[str]
    random_state: int
    train_size: float
    val_size: float
    test_size: float
    leakage_columns: list[str]
    id_columns: list[str]
    date_columns: list[str]
    numeric_fill_strategy: str
    categorical_fill_strategy: str
    max_samples_for_explainability: int
    leaderboard_primary_metric: str
    leaderboard_secondary_metric: str
