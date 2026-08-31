from __future__ import annotations

import json
import logging
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd

from ml.comparison.comparator import ModelComparator
from ml.evaluation.evaluator import EvaluationManager
from ml.explainability.explainer import ExplainabilityManager
from ml.models.model_factory import ModelFactory
from ml.pipeline.config import DEFAULT_CONFIG, DEFAULT_PATHS, ensure_directories, write_default_configs
from ml.pipeline.pipeline_types import ModelResult
from ml.preprocessing.data_loader import DatasetLoader
from ml.preprocessing.preprocessor import DataPreprocessor
from ml.training.trainer import ModelTrainer


class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        payload = {
            'timestamp': datetime.now(timezone.utc).isoformat(),
            'level': record.levelname,
            'logger': record.name,
            'message': record.getMessage(),
        }
        if record.exc_info:
            payload['exception'] = self.formatException(record.exc_info)
        return json.dumps(payload)


class MLTrainingPipeline:
    def __init__(self, paths=DEFAULT_PATHS, config=DEFAULT_CONFIG) -> None:
        self.paths = paths
        self.config = config
        ensure_directories(paths)
        write_default_configs(paths, config)
        self.logger = self._configure_logging()
        self.loader = DatasetLoader(paths.dataset_path, paths.metadata_path)
        self.preprocessor = DataPreprocessor(paths, config)
        self.model_factory = ModelFactory(paths.configs_dir / 'model_config.json', config.random_state)
        self.trainer = ModelTrainer(paths, config)
        self.evaluator = EvaluationManager(paths, config)
        self.comparator = ModelComparator(paths, config)
        self.explainer = ExplainabilityManager(paths, config)

    def _configure_logging(self) -> logging.Logger:
        logger = logging.getLogger('parksense.ml.pipeline')
        logger.setLevel(logging.INFO)
        logger.handlers.clear()
        log_path = self.paths.logs_dir / f'pipeline_{datetime.now().strftime("%Y%m%d_%H%M%S")}.log'

        file_handler = logging.FileHandler(log_path, encoding='utf-8')
        file_handler.setFormatter(JsonFormatter())
        stream_handler = logging.StreamHandler()
        stream_handler.setFormatter(logging.Formatter('%(levelname)s: %(message)s'))
        logger.addHandler(file_handler)
        logger.addHandler(stream_handler)
        logger.propagate = False
        logger.info('Logging initialized')
        return logger

    def _save_best_model(self, result, artifacts, split) -> dict[str, Any]:
        trained_model = self.trainer.refit_on_train_val(result, artifacts, split)
        joblib.dump(trained_model, self.paths.saved_models_dir / 'best_model.pkl')
        metadata = {
            'best_model': result.name,
            'target': self.config.target,
            'secondary_targets': self.config.secondary_targets,
            'selected_by': ['val_r2', 'val_rmse', 'val_mae'],
            'validation_metrics': {
                'mae': result.val_mae,
                'rmse': result.val_rmse,
                'r2': result.val_r2,
                'mape': result.val_mape,
            },
            'test_metrics': {
                'mae': result.test_mae,
                'rmse': result.test_rmse,
                'r2': result.test_r2,
                'mape': result.test_mape,
            },
            'feature_count': len(artifacts.feature_names),
            'feature_columns': artifacts.feature_columns,
            'generated_at': datetime.now(timezone.utc).isoformat(),
        }
        (self.paths.saved_models_dir / 'model_metadata.json').write_text(json.dumps(metadata, indent=2), encoding='utf-8')
        return {'trained_model': trained_model, 'metadata': metadata}

    def _persist_training_metrics(self, results: list) -> None:
        payload = {
            'target': self.config.target,
            'models': [
                {
                    'model': result.name,
                    'status': result.status,
                    'train_mae': result.train_mae,
                    'train_rmse': result.train_rmse,
                    'train_r2': result.train_r2,
                    'train_mape': result.train_mape,
                    'val_mae': result.val_mae,
                    'val_rmse': result.val_rmse,
                    'val_r2': result.val_r2,
                    'val_mape': result.val_mape,
                    'test_mae': result.test_mae,
                    'test_rmse': result.test_rmse,
                    'test_r2': result.test_r2,
                    'test_mape': result.test_mape,
                    'training_time_seconds': result.training_time_seconds,
                    'prediction_time_seconds': result.prediction_time_seconds,
                    'trained': result.trained,
                    'skipped': result.skipped,
                    'error': result.error,
                }
                for result in results
            ],
            'generated_at': datetime.now(timezone.utc).isoformat(),
        }
        (self.paths.saved_models_dir / 'training_metrics.json').write_text(json.dumps(payload, indent=2), encoding='utf-8')

    def _write_leakage_review(self, artifacts) -> dict[str, Any]:
        review = {
            'target': self.config.target,
            'excluded_features': self.config.leakage_columns,
            'excluded_reason': 'Removed identifier, direct occupancy, and occupancy-aggregation columns that can leak target information.',
            'timestamp': datetime.now(timezone.utc).isoformat(),
        }
        (self.paths.reports_dir / 'LEAKAGE_REVIEW.json').write_text(json.dumps(review, indent=2), encoding='utf-8')
        (self.paths.reports_dir / 'LEAKAGE_REVIEW.md').write_text('\n'.join([
            '# Leakage Review',
            '',
            f'- Target: {self.config.target}',
            f'- Excluded features: {", ".join(self.config.leakage_columns)}',
            '- Reason: direct identifiers and occupancy-derived aggregates were removed to prevent leakage.',
        ]) + '\n', encoding='utf-8')
        return review

    def _write_reports(self, comparison_table: pd.DataFrame, best_result, diagnostics: dict[str, str], explainability_paths: dict[str, str]) -> str:
        model_comparison_report = self.comparator.build_report(comparison_table, best_result, diagnostics)
        explainability_report = self.explainer.build_explainability_report(explainability_paths)
        feature_importance_report = self._write_best_model_report(best_result)
        training_guide = self._write_training_guide(comparison_table, best_result)
        pipeline_guide = self._write_pipeline_guide(comparison_table, best_result)
        model_comparison_md = self._write_model_comparison_overview(comparison_table)
        return '\n'.join([model_comparison_report, explainability_report, feature_importance_report, training_guide, pipeline_guide, model_comparison_md])

    def _write_best_model_report(self, result) -> str:
        lines = [
            '# Best Model Report',
            '',
            f'- Best model: {result.name}',
            f'- Validation R²: {result.val_r2:.6f}',
            f'- Validation RMSE: {result.val_rmse:.6f}',
            f'- Validation MAE: {result.val_mae:.6f}',
            f'- Training time: {result.training_time_seconds:.6f} seconds',
            f'- Prediction time: {result.prediction_time_seconds:.6f} seconds',
            '',
            '## Notes',
            '- The winner was selected using validation R² first, then RMSE, then MAE.',
        ]
        report = '\n'.join(lines) + '\n'
        (self.paths.reports_dir / 'BEST_MODEL_REPORT.md').write_text(report, encoding='utf-8')
        return report

    def _write_training_guide(self, comparison_table: pd.DataFrame, best_result) -> str:
        lines = [
            '# Model Training Guide',
            '',
            '## Scope',
            f'- Target: {self.config.target}',
            f'- Trained models: {", ".join(comparison_table["model"].tolist())}',
            '',
            '## Process',
            '- Load dataset and metadata',
            '- Build preprocessing pipeline',
            '- Train available regressors',
            '- Evaluate on validation and test sets',
            '- Compare and save the best model',
            '',
            '## Best Model',
            f'- {best_result.name}',
        ]
        report = '\n'.join(lines) + '\n'
        (self.paths.reports_dir / 'MODEL_TRAINING_GUIDE.md').write_text(report, encoding='utf-8')
        return report

    def _write_model_comparison_overview(self, comparison_table: pd.DataFrame) -> str:
        lines = [
            '# Model Comparison',
            '',
            comparison_table[['rank', 'model', 'val_r2', 'val_rmse', 'val_mae']].to_markdown(index=False),
            '',
            '## Summary',
            f'- Total compared models: {len(comparison_table)}',
            f'- Best validation R²: {comparison_table.iloc[0]["val_r2"]:.6f}',
        ]
        report = '\n'.join(lines) + '\n'
        (self.paths.reports_dir / 'MODEL_COMPARISON.md').write_text(report, encoding='utf-8')
        return report

    def _write_pipeline_guide(self, comparison_table: pd.DataFrame, best_result) -> str:
        lines = [
            '# Pipeline Guide',
            '',
            '## Directories',
            '- `ml/preprocessing/` for fitted preprocessing objects',
            '- `ml/comparison/` for model leaderboards and charts',
            '- `ml/evaluation/` for diagnostic plots and feature importance',
            '- `ml/explainability/` for SHAP outputs when available',
            '- `ml/saved_models/` for the winning model and metadata',
            '',
            '## Operational Notes',
            '- Optional model libraries are skipped without failing the pipeline.',
            '- Any model error is logged and the remaining models continue training.',
            '- The best model is refit on train+validation before being saved.',
            '',
            f'- Best model: {best_result.name}',
            f'- Trained models: {len(comparison_table)}',
        ]
        report = '\n'.join(lines) + '\n'
        (self.paths.reports_dir / 'PIPELINE_GUIDE.md').write_text(report, encoding='utf-8')
        return report

    def run(self) -> dict[str, Any]:
        self.logger.info('Loading dataset and metadata')
        dataframe, metadata = self.loader.load()
        self.logger.info('Dataset loaded rows=%s columns=%s', len(dataframe), len(dataframe.columns))

        self.logger.info('Building preprocessing artifacts')
        preprocessing_result = self.preprocessor.fit_transform(dataframe)
        artifacts = preprocessing_result.artifacts
        split = preprocessing_result.split
        self.logger.info('Preprocessing complete feature_count=%s', len(artifacts.feature_names))
        leakage_review = self._write_leakage_review(artifacts)

        model_specs = self.model_factory.build_models()
        self.logger.info('Prepared %s model specs', len(model_specs))

        results = []
        for model_spec in model_specs:
            try:
                self.logger.info('Training %s', model_spec.name)
                result = self.trainer.fit_and_evaluate(model_spec, artifacts, split)
                results.append(result)
                self.logger.info('Completed %s val_r2=%.6f val_rmse=%.6f', model_spec.name, result.val_r2, result.val_rmse)
            except Exception as exc:
                failure = ModelResult(name=model_spec.name, estimator=model_spec.estimator, status='failed', skipped=True, error=str(exc))
                results.append(failure)
                self.logger.exception('Model %s failed but pipeline continues', model_spec.name)

        comparison_table = self.comparator.build_table(results)
        leaderboard = self.comparator.build_leaderboard(comparison_table)
        best_row = comparison_table.iloc[0]
        best_result = next(result for result in results if result.name == best_row['model'])

        self.logger.info('Best model selected %s', best_result.name)
        best_bundle = self._save_best_model(best_result, artifacts, split)
        self._persist_training_metrics(results)

        diagnostic_paths = self.evaluator.save_model_diagnostics(best_result, split, artifacts)
        feature_importance_csv, feature_importance_png = self.evaluator.save_feature_importance(artifacts.feature_names, best_bundle['trained_model'], artifacts.preprocessor.transform(split.X_test), split.y_test)
        comparison_chart = self.evaluator.save_model_comparison_chart(comparison_table)
        training_time_chart = self.evaluator.save_training_time_chart(comparison_table)

        shap_paths = self.explainer.generate_shap_plots(best_result, artifacts, split)
        self._write_reports(comparison_table, best_result, {**diagnostic_paths, 'model_comparison_chart': comparison_chart, 'training_time_chart': training_time_chart, 'feature_importance_png': feature_importance_png}, shap_paths)

        summary = {
            'models_trained': [result.name for result in results if result.trained],
            'models_skipped': [result.name for result in results if result.skipped and result.error is not None],
            'best_model': best_result.name,
            'best_model_metrics': {
                'mae': best_result.val_mae,
                'rmse': best_result.val_rmse,
                'r2': best_result.val_r2,
                'mape': best_result.val_mape,
                'training_time_seconds': best_result.training_time_seconds,
                'prediction_time_seconds': best_result.prediction_time_seconds,
            },
            'feature_count': len(artifacts.feature_names),
            'leakage_review': leakage_review,
            'artifacts': {
                'preprocessor': str(self.paths.preprocessing_dir / 'preprocessor.pkl'),
                'encoder': str(self.paths.preprocessing_dir / 'encoder.pkl'),
                'scaler': str(self.paths.preprocessing_dir / 'scaler.pkl'),
                'feature_names': str(self.paths.preprocessing_dir / 'feature_names.json'),
                'best_model': str(self.paths.saved_models_dir / 'best_model.pkl'),
                'model_metadata': str(self.paths.saved_models_dir / 'model_metadata.json'),
                'training_metrics': str(self.paths.saved_models_dir / 'training_metrics.json'),
                'comparison_table': str(self.paths.comparison_dir / 'comparison_table.csv'),
                'comparison_report': str(self.paths.comparison_dir / 'comparison_report.md'),
                'leaderboard': str(self.paths.comparison_dir / 'leaderboard.json'),
                'feature_importance_csv': feature_importance_csv,
                'feature_importance_png': feature_importance_png,
                'diagnostics': diagnostic_paths,
                'comparison_chart': comparison_chart,
                'training_time_chart': training_time_chart,
                'shap': shap_paths,
            },
            'leaderboard': leaderboard,
        }

        (self.paths.reports_dir / 'PIPELINE_SUMMARY.json').write_text(json.dumps(summary, indent=2), encoding='utf-8')
        (self.paths.reports_dir / 'PIPELINE_STATUS.md').write_text('\n'.join([
            '# Pipeline Status',
            '',
            'Machine Learning Pipeline Completed Successfully',
            '',
            f'- Best model: {best_result.name}',
            f'- Models trained: {len(summary["models_trained"])}',
            f'- Feature count: {len(artifacts.feature_names)}',
        ]) + '\n', encoding='utf-8')
        self.logger.info('Pipeline completed successfully')
        return summary
