# ParkSense AI Dataset Engineering

This folder contains the synthetic dataset generation system for ParkSense AI.

The goal is to produce realistic parking records that reflect urban demand patterns and are suitable for future machine learning training.

## Folder Structure

```text
dataset/
├── raw/
├── processed/
├── synthetic/
├── external/
├── metadata/
├── generators/
├── validation/
└── README.md
```

## Included Artifacts

- Synthetic dataset generator
- Validation scripts
- Column metadata
- Dataset design documentation
- Sample 10,000-row synthetic dataset

## Supported Dataset Sizes

- 10K
- 50K
- 100K
- 500K

## How to Generate Data

```bash
python dataset/generators/parking_dataset_generator.py --rows 10000 --output dataset/synthetic/parksense_synthetic_10k.csv
```

Supported row counts are `10000`, `50000`, `100000`, and `500000`.

## Validation

```bash
python dataset/validation/validate_dataset.py --input dataset/synthetic/parksense_synthetic_10k.csv
```

## Notes

- The generator is synthetic and correlation-aware.
- No machine learning models are trained here.
- No backend or frontend code is modified by this phase.