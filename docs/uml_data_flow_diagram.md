# UML Data Flow Diagram

```mermaid
flowchart TD
  U[User Input] --> D[Destination Selection]
  D --> L[Current Location]
  L --> E[ETA Calculation]
  E --> P[Nearby Parking Fetch]
  P --> H[Historical Occupancy Fetch]
  H --> T[Traffic Fetch]
  T --> W[Weather Fetch]
  W --> EV[Event Fetch]
  EV --> F[Feature Engineering]
  F --> PR[Prediction Engine]
  PR --> PPS[Parking Probability Score]
  PR --> PRS[Parking Risk Score]
  PPS --> R[Recommendation Engine]
  PRS --> R
  R --> X[Explainable AI]
  X --> FND[Frontend Dashboard]
```
