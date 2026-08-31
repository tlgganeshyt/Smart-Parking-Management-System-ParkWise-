# Pipeline Guide

## Directories
- `ml/preprocessing/` for fitted preprocessing objects
- `ml/comparison/` for model leaderboards and charts
- `ml/evaluation/` for diagnostic plots and feature importance
- `ml/explainability/` for SHAP outputs when available
- `ml/saved_models/` for the winning model and metadata

## Operational Notes
- Optional model libraries are skipped without failing the pipeline.
- Any model error is logged and the remaining models continue training.
- The best model is refit on train+validation before being saved.

- Best model: GradientBoostingRegressor
- Trained models: 7
