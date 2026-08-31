# ParkSense AI System Architecture

## Vision

ParkSense AI evolves the product from a parking application into an AI decision platform. The system is designed to ingest spatial, temporal, environmental, and user-preference signals and turn them into prediction, ranking, and explainable recommendation outputs.

This phase defines the architecture only. It does not implement machine learning code, FastAPI endpoints, authentication, or database tables.

## Architectural Principles

- Separate raw data ingestion from feature engineering.
- Keep prediction and recommendation as independent services.
- Make explainability a first-class output, not an afterthought.
- Keep the backend modular so model upgrades do not require API redesign.
- Store the source of truth in domain contracts, not in model code.

## Target Backend Architecture

```text
backend/app/
├── models/            # Domain entities and reference contracts
├── schemas/           # Request/response schemas
├── repositories/      # Data access abstractions
├── services/          # Application services and orchestration
├── ml/                # Feature engineering and model interfaces
├── prediction/        # Prediction pipeline boundaries
├── recommendation/    # Ranking and explanation boundaries
├── analytics/         # Metrics and insight generation
├── routes/             # API route contracts
└── core/              # Configuration and shared utilities
```

## Core Runtime Flow

1. The user selects a destination.
2. The platform resolves current location and ETA.
3. Nearby parking lots and zones are loaded.
4. Contextual signals are retrieved from traffic, weather, road, and event sources.
5. Feature engineering transforms raw inputs into model-ready vectors.
6. Prediction services estimate parking availability and related scores.
7. Recommendation services rank candidate parking options and explain the result.
8. The frontend renders the output as a decision dashboard.

## Service Boundaries

- Prediction Service: availability forecasting and score generation.
- Recommendation Service: candidate ranking, alternative generation, and explanation.
- Traffic Service: traffic density, road speed, congestion, and travel-time inputs.
- Weather Service: current and forecasted weather context.
- Event Service: nearby event intensity and parking-pressure inputs.
- Parking Service: lots, zones, slots, and occupancy context.
- Analytics Service: trend analysis, retrospectives, and performance insight.
- ETA Service: route time and walking-time estimates.
- Notification Service: alerting when predictions or risk levels change.
- User Preference Service: favorite zones, tolerance settings, and behavior constraints.

## Data Contracts

The system should treat every domain model as a contract with explicit validation rules, versioning strategy, and future ML utility. See [DOMAIN_MODEL.md](DOMAIN_MODEL.md) for the full contract definitions.

## Diagram

```mermaid
flowchart LR
  U[User] --> FE[Frontend Dashboard]
  FE --> API[Architecture Contracts Layer]
  API --> PS[Prediction Service]
  API --> RS[Recommendation Service]
  API --> TS[Traffic Service]
  API --> WS[Weather Service]
  API --> ES[Event Service]
  API --> PMS[Parking Service]
  API --> AS[Analytics Service]
  API --> ETAS[ETA Service]
  API --> UPS[User Preference Service]
  TS --> FEAT[Feature Engineering]
  WS --> FEAT
  ES --> FEAT
  PMS --> FEAT
  ETAS --> FEAT
  UPS --> FEAT
  FEAT --> PRED[Prediction Engine]
  PRED --> SCORE[Parking Probability + Risk Scores]
  SCORE --> RS
  RS --> XAI[Explainable AI Layer]
  XAI --> FE
```
