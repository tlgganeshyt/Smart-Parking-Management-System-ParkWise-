from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.inspection import permutation_importance

from ml.pipeline.config import DEFAULT_CONFIG, DEFAULT_PATHS
from ml.pipeline.pipeline_types import ModelResult, PipelineConfig, PipelinePaths, PreprocessingArtifacts, DatasetSplit


class EvaluationManager:
    def __init__(self, paths=DEFAULT_PATHS, config=DEFAULT_CONFIG) -> None:
        self.paths = paths
        self.config = config

    def _save_fig(self, figure: plt.Figure, path: Path) -> str:
        figure.tight_layout()
        figure.savefig(path, bbox_inches='tight')
        plt.close(figure)
        return str(path)

    def plot_prediction_vs_actual(self, y_true: pd.Series, y_pred: np.ndarray) -> str:
        figure, axis = plt.subplots(figsize=(8, 8))
        axis.scatter(y_true, y_pred, alpha=0.35, color='#1d4ed8')
        axis.plot([y_true.min(), y_true.max()], [y_true.min(), y_true.max()], linestyle='--', color='#111827')
        axis.set_title('Prediction vs Actual')
        axis.set_xlabel('Actual')
        axis.set_ylabel('Predicted')
        return self._save_fig(figure, self.paths.evaluation_dir / 'prediction_vs_actual.png')

    def plot_residuals(self, y_true: pd.Series, y_pred: np.ndarray) -> str:
        residuals = y_true - y_pred
        figure, axis = plt.subplots(figsize=(10, 6))
        axis.scatter(y_pred, residuals, alpha=0.35, color='#b91c1c')
        axis.axhline(0, linestyle='--', color='#111827')
        axis.set_title('Residual Plot')
        axis.set_xlabel('Predicted')
        axis.set_ylabel('Residual')
        return self._save_fig(figure, self.paths.evaluation_dir / 'residual_plot.png')

    def plot_error_distribution(self, y_true: pd.Series, y_pred: np.ndarray) -> str:
        errors = y_true - y_pred
        figure, axis = plt.subplots(figsize=(10, 6))
        axis.hist(errors, bins=30, color='#0f766e', alpha=0.85)
        axis.set_title('Error Distribution')
        axis.set_xlabel('Prediction Error')
        axis.set_ylabel('Frequency')
        return self._save_fig(figure, self.paths.evaluation_dir / 'error_distribution.png')

    def save_feature_importance(self, feature_names: list[str], estimator: Any, X_reference: np.ndarray, y_reference: pd.Series) -> tuple[str, str]:
        if hasattr(estimator, 'feature_importances_'):
            importances = np.asarray(estimator.feature_importances_)
        else:
            importance_result = permutation_importance(
                estimator,
                X_reference,
                y_reference,
                n_repeats=5,
                random_state=self.config.random_state,
                scoring='r2',
            )
            importances = importance_result.importances_mean

        ordered = sorted(zip(feature_names, importances), key=lambda item: item[1], reverse=True)
        dataframe = pd.DataFrame(ordered, columns=['feature', 'importance'])
        dataframe.to_csv(self.paths.evaluation_dir / 'feature_importance.csv', index=False)

        figure, axis = plt.subplots(figsize=(12, 10))
        top = dataframe.head(20).iloc[::-1]
        axis.barh(top['feature'], top['importance'], color='#2563eb')
        axis.set_title('Feature Importance')
        axis.set_xlabel('Importance')
        png_path = self._save_fig(figure, self.paths.evaluation_dir / 'feature_importance.png')
        return str(self.paths.evaluation_dir / 'feature_importance.csv'), png_path

    def save_model_comparison_chart(self, comparison_table: pd.DataFrame) -> str:
        figure, axis = plt.subplots(figsize=(12, 7))
        axis.bar(comparison_table['model'], comparison_table['val_r2'], color='#7c3aed')
        axis.set_title('Model Comparison Chart')
        axis.set_ylabel('Validation R²')
        axis.tick_params(axis='x', rotation=30)
        return self._save_fig(figure, self.paths.comparison_dir / 'model_comparison_chart.png')

    def save_training_time_chart(self, comparison_table: pd.DataFrame) -> str:
        figure, axis = plt.subplots(figsize=(12, 7))
        axis.bar(comparison_table['model'], comparison_table['training_time_seconds'], color='#ea580c')
        axis.set_title('Training Time Chart')
        axis.set_ylabel('Seconds')
        axis.tick_params(axis='x', rotation=30)
        return self._save_fig(figure, self.paths.comparison_dir / 'training_time_chart.png')

    def save_model_diagnostics(self, result: ModelResult, split: DatasetSplit, artifacts: PreprocessingArtifacts) -> dict[str, str]:
        X_test = artifacts.preprocessor.transform(split.X_test)
        predictions = result.estimator.predict(X_test)
        return {
            'prediction_vs_actual': self.plot_prediction_vs_actual(split.y_test, predictions),
            'residual_plot': self.plot_residuals(split.y_test, predictions),
            'error_distribution': self.plot_error_distribution(split.y_test, predictions),
        }
