from __future__ import annotations

import importlib.util
from pathlib import Path
from typing import Any

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from ml.pipeline.config import DEFAULT_CONFIG, DEFAULT_PATHS
from ml.pipeline.pipeline_types import ModelResult, PreprocessingArtifacts, DatasetSplit


class ExplainabilityManager:
    def __init__(self, paths=DEFAULT_PATHS, config=DEFAULT_CONFIG) -> None:
        self.paths = paths
        self.config = config

    def _save_fig(self, figure: plt.Figure, path: Path) -> str:
        figure.tight_layout()
        figure.savefig(path, bbox_inches='tight')
        plt.close(figure)
        return str(path)

    def _available(self, module_name: str) -> bool:
        return importlib.util.find_spec(module_name) is not None

    def generate_shap_plots(self, result: ModelResult, artifacts: PreprocessingArtifacts, split: DatasetSplit) -> dict[str, str]:
        if not self._available('shap'):
            return {}

        import shap

        X_reference = artifacts.preprocessor.transform(split.X_test)
        sample_size = min(len(split.X_test), self.config.max_samples_for_explainability)
        sample = X_reference[:sample_size]

        try:
            explainer = shap.Explainer(result.estimator, sample)
            shap_values = explainer(sample)
            shap.summary_plot(shap_values, sample, feature_names=artifacts.feature_names, show=False)
            summary_path = self._save_fig(plt.gcf(), self.paths.explainability_dir / 'shap_summary_plot.png')
            plt.clf()
            shap.plots.bar(shap_values, show=False)
            bar_path = self._save_fig(plt.gcf(), self.paths.explainability_dir / 'shap_bar_plot.png')
            plt.clf()
            return {'shap_summary_plot': summary_path, 'shap_bar_plot': bar_path}
        except Exception:
            return {}

    def build_explainability_report(self, shap_paths: dict[str, str]) -> str:
        lines = ['# Explainability Report', '', '## SHAP Outputs']
        if shap_paths:
            for label, path in shap_paths.items():
                lines.append(f'- {label}: {Path(path).as_posix()}')
        else:
            lines.append('- SHAP is unavailable or failed during generation, so explainability plots were skipped gracefully.')
        report = '\n'.join(lines) + '\n'
        (self.paths.explainability_dir / 'explainability_report.md').write_text(report, encoding='utf-8')
        return report
