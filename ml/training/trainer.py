from __future__ import annotations

import time
from dataclasses import asdict
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd
from sklearn.base import clone
from sklearn.metrics import mean_absolute_error, mean_absolute_percentage_error, mean_squared_error, r2_score

from ml.pipeline.config import DEFAULT_CONFIG, DEFAULT_PATHS
from ml.pipeline.pipeline_types import DatasetSplit, ModelResult, ModelSpec, PreprocessingArtifacts


class ModelTrainer:
    def __init__(self, paths=DEFAULT_PATHS, config=DEFAULT_CONFIG) -> None:
        self.paths = paths
        self.config = config

    def _metrics(self, y_true: pd.Series, y_pred: np.ndarray) -> dict[str, float]:
        mse = mean_squared_error(y_true, y_pred)
        return {
            'mae': float(mean_absolute_error(y_true, y_pred)),
            'rmse': float(np.sqrt(mse)),
            'r2': float(r2_score(y_true, y_pred)),
            'mape': float(mean_absolute_percentage_error(y_true, y_pred)),
        }

    def fit_and_evaluate(self, model_spec: ModelSpec, artifacts: PreprocessingArtifacts, split: DatasetSplit) -> ModelResult:
        estimator = clone(model_spec.estimator)
        X_train = artifacts.preprocessor.transform(split.X_train)
        X_val = artifacts.preprocessor.transform(split.X_val)
        X_test = artifacts.preprocessor.transform(split.X_test)

        start = time.perf_counter()
        estimator.fit(X_train, split.y_train)
        training_time = time.perf_counter() - start

        prediction_start = time.perf_counter()
        train_predictions = estimator.predict(X_train)
        val_predictions = estimator.predict(X_val)
        test_predictions = estimator.predict(X_test)
        prediction_time = time.perf_counter() - prediction_start

        train_metrics = self._metrics(split.y_train, train_predictions)
        val_metrics = self._metrics(split.y_val, val_predictions)
        test_metrics = self._metrics(split.y_test, test_predictions)

        result = ModelResult(
            name=model_spec.name,
            estimator=estimator,
            status='trained',
            trained=True,
            train_mae=train_metrics['mae'],
            train_rmse=train_metrics['rmse'],
            train_r2=train_metrics['r2'],
            train_mape=train_metrics['mape'],
            val_mae=val_metrics['mae'],
            val_rmse=val_metrics['rmse'],
            val_r2=val_metrics['r2'],
            val_mape=val_metrics['mape'],
            test_mae=test_metrics['mae'],
            test_rmse=test_metrics['rmse'],
            test_r2=test_metrics['r2'],
            test_mape=test_metrics['mape'],
            training_time_seconds=training_time,
            prediction_time_seconds=prediction_time,
            transformed_feature_count=len(artifacts.feature_names),
        )
        return result

    def refit_on_train_val(self, result: ModelResult, artifacts: PreprocessingArtifacts, split: DatasetSplit) -> Any:
        estimator = clone(result.estimator)
        combined_X = pd.concat([split.X_train, split.X_val], axis=0)
        combined_y = pd.concat([split.y_train, split.y_val], axis=0)
        transformed = artifacts.preprocessor.transform(combined_X)
        estimator.fit(transformed, combined_y)
        return estimator
