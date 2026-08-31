# Validation Guide

## Validation Checks

- Missing values
- Duplicate records
- Field ranges
- Data types
- Invalid coordinates

## Validation Strategy

Validation should fail when:

- Required values are missing.
- Duplicates are detected on parking ID plus timestamp.
- Coordinates fall outside valid bounds.
- Values violate schema constraints.

## Command

```bash
python dataset/validation/validate_dataset.py --input dataset/synthetic/parksense_synthetic_10k.csv
```