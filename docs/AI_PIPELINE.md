# AI Pipeline Design

## Overview

The ParkSense AI pipeline is organized as a deterministic flow from raw context to prediction and recommendation outputs. The pipeline is modular so each stage can evolve independently.

## Pipeline Stages

### 1. Raw Data Collection

Inputs are collected from the user session and external context:

- Destination selection
- Current GPS or geolocation
- ETA and route context
- Nearby parking lots and slots
- Historical occupancy
- Traffic conditions
- Weather conditions
- Nearby event density
- Road constraints
- User preferences

### 2. Cleaning

Rules:

- Remove duplicates.
- Normalize timestamps.
- Standardize units.
- Clamp impossible values.
- Validate zone identifiers and lot identifiers.

### 3. Missing Value Handling

Rules:

- Use explicit null handling for optional context.
- Impute by temporal neighborhood where appropriate.
- Use safe defaults for derived score inputs.
- Never silently fabricate core spatial identifiers.

### 4. Encoding

Rules:

- Encode categorical values such as parking type and weather condition.
- Preserve ordinal relationships where meaningful.
- Version encoders together with model artifacts.

### 5. Scaling

Rules:

- Scale numeric features consistently across training and inference.
- Keep scaling strategy versioned.
- Avoid scaling features that are intentionally ordinal or already normalized.

### 6. Feature Engineering

The feature set is defined in [FEATURE_ENGINEERING.md](FEATURE_ENGINEERING.md).

### 7. Model Input

The model input is a structured vector or tensor assembled from:

- Contextual features
- Spatial features
- Temporal features
- Preference features
- Historical signal features

### 8. Prediction

The prediction engine outputs:

- Parking Probability Score
- Parking Risk Score
- Prediction Confidence
- Supporting diagnostics for downstream recommendation

### 9. Confidence Calculation

Confidence is calculated later from a blend of:

- Input completeness
- Historical prediction reliability
- Feature stability
- Model uncertainty
- External signal volatility

### 10. Prediction API Boundary

The prediction API returns the scores and metadata only. It does not expose raw model internals.

## Pipeline Diagram

```mermaid
flowchart TD
  A[Raw Data] --> B[Cleaning]
  B --> C[Missing Value Handling]
  C --> D[Encoding]
  D --> E[Scaling]
  E --> F[Feature Engineering]
  F --> G[Model Input]
  G --> H[Prediction]
  H --> I[Confidence Calculation]
  I --> J[Prediction API]
```

## Operational Notes

- The pipeline should be versioned by feature set and model family.
- Inference must be reproducible from the same input snapshot.
- Score outputs should retain a traceable explanation payload.
