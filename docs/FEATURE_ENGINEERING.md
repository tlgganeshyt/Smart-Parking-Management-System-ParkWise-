# Feature Engineering Design

## Objective

Convert contextual, spatial, behavioral, and environmental signals into model-ready features for prediction and recommendation.

## Feature Catalog

### Time Features

- Hour
- Minute
- Day of week
- Weekend flag
- Holiday flag
- Season
- Peak hour flag
- Time since last occupancy change

### Spatial Features

- Distance to destination
- Walking distance
- Parking lot distance
- Parking zone identifier
- Nearby zone density
- Route proximity

### Capacity and Occupancy Features

- Parking capacity
- Current occupancy
- Available capacity
- Occupancy rate
- Historical average occupancy
- Hourly occupancy mean
- Peak occupancy
- Variance in occupancy

### Traffic Features

- Traffic density
- Road speed
- Travel time
- Congestion level
- Route delay
- Distance-adjusted congestion

### Weather Features

- Temperature
- Rain intensity
- Wind speed
- Weather condition category
- Adverse weather flag

### Event Features

- Nearby event count
- Event distance
- Attendance estimate
- Event intensity score
- Event time overlap

### Pricing Features

- Parking price
- Price band
- Price relative to zone average
- Price delta against alternatives

### Parking Type Features

- Parking type
- Slot type
- EV availability
- Accessibility availability
- Reservation availability

### User Preference Features

- Preferred parking type
- Max walk minutes
- Max price
- Prefer EV flag
- Prefer accessible flag
- Avoid street parking flag

## Feature Classification

### Numerical

- Hour
- Minute
- Temperature
- Rain intensity
- Traffic density
- Road speed
- Travel time
- Capacity
- Current occupancy
- Historical average occupancy
- Distance
- Walking distance
- Price
- Event attendance

### Categorical

- Weekday name
- Parking type
- Slot type
- Weather condition
- Congestion level
- Season
- Parking zone

### Boolean

- Weekend flag
- Holiday flag
- Peak hour flag
- EV available
- Accessible available
- Reservation available
- Avoid street parking

### Derived Features

- Occupancy delta from average
- Price delta from zone average
- Distance-adjusted availability
- Event pressure score
- Weather pressure score
- Route pressure score

### Time Features

- Hour
- Minute
- Day of week
- Weekend
- Holiday
- Peak hour

## Engineering Rules

- All features must be computed identically in training and inference.
- Feature generation must be deterministic for the same input snapshot.
- Derived features must be documented and versioned.
- Missing optional context should never break the pipeline.
- Features that encode user preference must not leak protected attributes.

## Future ML Usage

- These features are intended for classical models, tree-based models, neural models, and hybrid scoring systems.
- Feature importance may later feed explainability output.

## Feature Flow Diagram

```mermaid
flowchart LR
  A[Raw Context] --> B[Time Features]
  A --> C[Spatial Features]
  A --> D[Occupancy Features]
  A --> E[Traffic Features]
  A --> F[Weather Features]
  A --> G[Event Features]
  A --> H[Price Features]
  A --> I[User Preference Features]
  B --> J[Feature Vector]
  C --> J
  D --> J
  E --> J
  F --> J
  G --> J
  H --> J
  I --> J
```
