from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from ml.pipeline.config import DEFAULT_CONFIG, DEFAULT_PATHS
from ml.pipeline.pipeline_types import DatasetSplit, PreprocessingArtifacts


@dataclass
class PreprocessingResult:
    split: DatasetSplit
    artifacts: PreprocessingArtifacts


class DataPreprocessor:
    def __init__(self, paths=DEFAULT_PATHS, config=DEFAULT_CONFIG) -> None:
        self.paths = paths
        self.config = config

    def _prepare_frame(self, dataframe: pd.DataFrame) -> pd.DataFrame:
        frame = dataframe.copy()
        if 'timestamp' in frame.columns:
            frame['timestamp_year'] = frame['timestamp'].dt.year
            frame['timestamp_month'] = frame['timestamp'].dt.month
            frame['timestamp_day'] = frame['timestamp'].dt.day
            frame['timestamp_hour'] = frame['timestamp'].dt.hour
            frame['timestamp_dayofweek'] = frame['timestamp'].dt.dayofweek
            frame = frame.drop(columns=['timestamp'])
        return frame

    def _split(self, dataframe: pd.DataFrame) -> DatasetSplit:
        prepared = self._prepare_frame(dataframe)
        y = prepared[self.config.target]
        X = prepared.drop(columns=[self.config.target])
        X = X.drop(columns=[column for column in self.config.leakage_columns if column in X.columns], errors='ignore')

        X_train_val, X_test, y_train_val, y_test = train_test_split(
            X,
            y,
            test_size=self.config.test_size,
            random_state=self.config.random_state,
        )
        val_fraction = self.config.val_size / (self.config.train_size + self.config.val_size)
        X_train, X_val, y_train, y_val = train_test_split(
            X_train_val,
            y_train_val,
            test_size=val_fraction,
            random_state=self.config.random_state,
        )
        return DatasetSplit(X_train=X_train, X_val=X_val, X_test=X_test, y_train=y_train, y_val=y_val, y_test=y_test)

    def _detect_columns(self, dataframe: pd.DataFrame) -> tuple[list[str], list[str], list[str]]:
        numeric_columns = dataframe.select_dtypes(include=['number']).columns.tolist()
        categorical_columns = dataframe.select_dtypes(include=['object', 'string', 'category', 'bool']).columns.tolist()
        datetime_columns = dataframe.select_dtypes(include=['datetime64[ns]', 'datetime64[ns, UTC]']).columns.tolist()
        for column in datetime_columns:
            if column in numeric_columns:
                numeric_columns.remove(column)
            if column in categorical_columns:
                categorical_columns.remove(column)
        return numeric_columns, categorical_columns, datetime_columns

    def fit_transform(self, dataframe: pd.DataFrame) -> PreprocessingResult:
        split = self._split(dataframe)
        numeric_columns, categorical_columns, _ = self._detect_columns(split.X_train)

        numeric_pipeline = Pipeline([
            ('imputer', SimpleImputer(strategy=self.config.numeric_fill_strategy)),
            ('scaler', StandardScaler()),
        ])
        categorical_pipeline = Pipeline([
            ('imputer', SimpleImputer(strategy=self.config.categorical_fill_strategy)),
            ('encoder', OneHotEncoder(handle_unknown='ignore', sparse_output=False)),
        ])
        preprocessor = ColumnTransformer([
            ('numeric', numeric_pipeline, numeric_columns),
            ('categorical', categorical_pipeline, categorical_columns),
        ], remainder='drop')

        preprocessor.fit(split.X_train)
        transformed_train = preprocessor.transform(split.X_train)
        feature_names = list(preprocessor.get_feature_names_out())

        encoder = preprocessor.named_transformers_['categorical'].named_steps['encoder'] if categorical_columns else None
        scaler = preprocessor.named_transformers_['numeric'].named_steps['scaler'] if numeric_columns else None

        joblib.dump(preprocessor, self.paths.preprocessing_dir / 'preprocessor.pkl')
        if encoder is not None:
            joblib.dump(encoder, self.paths.preprocessing_dir / 'encoder.pkl')
        if scaler is not None:
            joblib.dump(scaler, self.paths.preprocessing_dir / 'scaler.pkl')
        (self.paths.preprocessing_dir / 'feature_names.json').write_text(json.dumps(feature_names, indent=2), encoding='utf-8')

        artifacts = PreprocessingArtifacts(
            preprocessor=preprocessor,
            encoder=encoder,
            scaler=scaler,
            feature_names=feature_names,
            feature_columns=split.X_train.columns.tolist(),
            categorical_columns=categorical_columns,
            numerical_columns=numeric_columns,
        )
        return PreprocessingResult(split=split, artifacts=artifacts)

    def transform_split(self, preprocessor: ColumnTransformer, split: DatasetSplit) -> tuple[Any, Any, Any]:
        return preprocessor.transform(split.X_train), preprocessor.transform(split.X_val), preprocessor.transform(split.X_test)
