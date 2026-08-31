from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pandas as pd

from ml.pipeline.config import DEFAULT_CONFIG, DEFAULT_PATHS
from ml.pipeline.pipeline_types import ModelResult


class ModelComparator:
    def __init__(self, paths=DEFAULT_PATHS, config=DEFAULT_CONFIG) -> None:
        self.paths = paths
        self.config = config

    def build_table(self, results: list[ModelResult]) -> pd.DataFrame:
        rows = []
        for result in results:
            if result.skipped or not result.trained:
                continue
            rows.append({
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
            })
        table = pd.DataFrame(rows)
        if table.empty:
            raise RuntimeError('No model results were produced.')
        table = table.sort_values(by=['val_r2', 'val_rmse', 'val_mae'], ascending=[False, True, True]).reset_index(drop=True)
        table['rank'] = range(1, len(table) + 1)
        table.to_csv(self.paths.comparison_dir / 'comparison_table.csv', index=False)
        return table

    def build_leaderboard(self, comparison_table: pd.DataFrame) -> dict[str, Any]:
        leaderboard = {
            'ranking_metric': {
                'primary': 'val_r2',
                'secondary': 'val_rmse',
                'tertiary': 'val_mae',
            },
            'models': comparison_table.to_dict(orient='records'),
        }
        (self.paths.comparison_dir / 'leaderboard.json').write_text(json.dumps(leaderboard, indent=2), encoding='utf-8')
        return leaderboard

    def build_report(self, comparison_table: pd.DataFrame, best_model: ModelResult, diagnostics: dict[str, str]) -> str:
        lines = [
            '# Model Comparison Report',
            '',
            '## Leaderboard',
            comparison_table[['rank', 'model', 'val_r2', 'val_rmse', 'val_mae', 'training_time_seconds', 'prediction_time_seconds']].to_markdown(index=False),
            '',
            '## Best Model',
            f'- Model: {best_model.name}',
            f'- Validation R²: {best_model.val_r2:.6f}',
            f'- Validation RMSE: {best_model.val_rmse:.6f}',
            f'- Validation MAE: {best_model.val_mae:.6f}',
            '',
            '## Diagnostics',
        ]
        for label, path in diagnostics.items():
            lines.append(f'- {label}: {Path(path).as_posix()}')
        lines.append('')
        lines.append('## Selection Rule')
        lines.append('- Highest validation R² wins. Ties are broken by lower RMSE and then lower MAE.')
        report = '\n'.join(lines) + '\n'
        (self.paths.comparison_dir / 'comparison_report.md').write_text(report, encoding='utf-8')
        return report
