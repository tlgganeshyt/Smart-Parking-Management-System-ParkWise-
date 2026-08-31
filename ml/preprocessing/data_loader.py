from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from ml.pipeline.config import DEFAULT_CONFIG, DEFAULT_PATHS


class DatasetLoader:
    def __init__(self, dataset_path: Path = DEFAULT_PATHS.dataset_path, metadata_path: Path = DEFAULT_PATHS.metadata_path) -> None:
        self.dataset_path = dataset_path
        self.metadata_path = metadata_path

    def load(self) -> tuple[pd.DataFrame, list[dict[str, object]]]:
        dataframe = pd.read_csv(self.dataset_path)
        if 'timestamp' in dataframe.columns:
            dataframe['timestamp'] = pd.to_datetime(dataframe['timestamp'], utc=True, errors='coerce')
        metadata = json.loads(self.metadata_path.read_text(encoding='utf-8'))
        return dataframe, metadata

    def detect_feature_columns(self, dataframe: pd.DataFrame) -> list[str]:
        excluded = set(DEFAULT_CONFIG.leakage_columns + [DEFAULT_CONFIG.target])
        return [column for column in dataframe.columns if column not in excluded]
