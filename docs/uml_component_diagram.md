# UML Component Diagram

```mermaid
flowchart TB
  FE[Frontend Dashboard]
  API[API Contracts Layer]
  PS[Prediction Service]
  RS[Recommendation Service]
  TS[Traffic Service]
  WS[Weather Service]
  ES[Event Service]
  PMS[Parking Service]
  AS[Analytics Service]
  ETAS[ETA Service]
  UPS[User Preference Service]
  FEAT[Feature Engineering Pipeline]
  XAI[Explainable AI Layer]
  DB[(Domain Data Store)]
  OBS[Observability]

  FE --> API
  API --> PS
  API --> RS
  API --> TS
  API --> WS
  API --> ES
  API --> PMS
  API --> AS
  API --> ETAS
  API --> UPS
  TS --> FEAT
  WS --> FEAT
  ES --> FEAT
  PMS --> FEAT
  ETAS --> FEAT
  UPS --> FEAT
  FEAT --> PS
  PS --> RS
  RS --> XAI
  PS --> DB
  RS --> DB
  AS --> DB
  OBS --- PS
  OBS --- RS
  OBS --- API
```
