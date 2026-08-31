# Dataset Guide

ParkSense AI synthetic datasets are designed to model realistic urban parking behavior.

## Directory Intent

- `raw/`: unprocessed source snapshots or imported raw data.
- `processed/`: transformed datasets for later ML work.
- `synthetic/`: generated parking datasets and samples.
- `external/`: future third-party or public context data.
- `metadata/`: column metadata and schema descriptions.
- `generators/`: synthetic data generation scripts.
- `validation/`: validation scripts and quality checks.

## Sample Output

The project generates a 10,000-row sample dataset by default for validation and inspection.

## Design Goal

The dataset should support future ML tasks such as occupancy prediction, parking ranking, traffic-aware recommendation, and explainable scoring.