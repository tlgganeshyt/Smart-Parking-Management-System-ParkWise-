# UML Sequence Diagram

```mermaid
sequenceDiagram
  participant User
  participant Frontend
  participant ETA as ETA Service
  participant Parking as Parking Service
  participant Traffic as Traffic Service
  participant Weather as Weather Service
  participant Event as Event Service
  participant FEAT as Feature Engine
  participant Pred as Prediction Service
  participant Rec as Recommendation Service
  participant XAI as Explainable AI

  User->>Frontend: Select destination
  Frontend->>ETA: Request travel and walk ETA
  ETA-->>Frontend: ETA Information
  Frontend->>Parking: Fetch nearby parking lots and slots
  Parking-->>Frontend: Parking context
  Frontend->>Traffic: Fetch traffic context
  Traffic-->>Frontend: Traffic Data
  Frontend->>Weather: Fetch weather context
  Weather-->>Frontend: Weather Data
  Frontend->>Event: Fetch nearby events
  Event-->>Frontend: Nearby Event Data
  Frontend->>FEAT: Build feature set
  FEAT-->>Pred: Model-ready feature vector
  Pred-->>Frontend: Prediction Result
  Frontend->>Rec: Request ranked recommendation
  Rec->>XAI: Generate explanation
  XAI-->>Rec: Explainability payload
  Rec-->>Frontend: Recommendation Result
  Frontend-->>User: Show best parking options
```
