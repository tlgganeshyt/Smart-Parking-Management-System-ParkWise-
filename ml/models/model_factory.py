from __future__ import annotations

import importlib.util
from typing import Any

from sklearn.ensemble import ExtraTreesRegressor, GradientBoostingRegressor, HistGradientBoostingRegressor, RandomForestRegressor

from ml.pipeline.config import DEFAULT_CONFIG, load_json_config, DEFAULT_PATHS
from ml.pipeline.pipeline_types import ModelSpec


def _is_available(module_name: str) -> bool:
    return importlib.util.find_spec(module_name) is not None


class ModelFactory:
    def __init__(self, config_path=DEFAULT_PATHS.configs_dir / 'model_config.json', random_state: int = DEFAULT_CONFIG.random_state) -> None:
        self.config_path = config_path
        self.random_state = random_state
        self.model_config = load_json_config(config_path) if config_path.exists() else {}

    def _params(self, model_name: str) -> dict[str, Any]:
        return dict(self.model_config.get('models', {}).get(model_name, {}))

    def _sklearn_models(self) -> list[ModelSpec]:
        params = self._params('RandomForestRegressor')
        rf = RandomForestRegressor(**params)

        params = self._params('ExtraTreesRegressor')
        et = ExtraTreesRegressor(**params)

        params = self._params('GradientBoostingRegressor')
        gbr = GradientBoostingRegressor(**params)

        params = self._params('HistGradientBoostingRegressor')
        hgb = HistGradientBoostingRegressor(**params)

        return [
            ModelSpec(name='RandomForestRegressor', estimator=rf),
            ModelSpec(name='ExtraTreesRegressor', estimator=et),
            ModelSpec(name='GradientBoostingRegressor', estimator=gbr),
            ModelSpec(name='HistGradientBoostingRegressor', estimator=hgb),
        ]

    def _optional_models(self) -> list[ModelSpec]:
        specs: list[ModelSpec] = []
        if _is_available('xgboost'):
            from xgboost import XGBRegressor
            params = self._params('XGBoostRegressor')
            specs.append(ModelSpec(name='XGBoostRegressor', estimator=XGBRegressor(**params), optional=True, source='xgboost'))
        if _is_available('lightgbm'):
            from lightgbm import LGBMRegressor
            params = self._params('LightGBMRegressor')
            specs.append(ModelSpec(name='LightGBMRegressor', estimator=LGBMRegressor(**params), optional=True, source='lightgbm'))
        if _is_available('catboost'):
            from catboost import CatBoostRegressor
            params = self._params('CatBoostRegressor')
            specs.append(ModelSpec(name='CatBoostRegressor', estimator=CatBoostRegressor(**params), optional=True, source='catboost'))
        return specs

    def build_models(self) -> list[ModelSpec]:
        return self._sklearn_models() + self._optional_models()
