# API Design

## Design Rules

- API versioning must use `/api/v1`.
- Endpoints should return typed contracts.
- Requests and responses must be stable and explicit.
- The architecture document defines endpoints only; no implementation is included here.

## Endpoint Catalog

### Parking

| Method | Endpoint | Request | Response | Purpose |
|---|---|---|---|---|
| GET | `/api/v1/parking/lots` | Query filters | List of parking lots | Fetch nearby or filtered parking lots |
| GET | `/api/v1/parking/lots/{lot_id}` | Path lot_id | Parking lot detail | Get one lot |
| GET | `/api/v1/parking/zones` | Query filters | List of zones | Fetch parking zones |
| GET | `/api/v1/parking/zones/{zone_id}` | Path zone_id | Parking zone detail | Get one zone |
| GET | `/api/v1/parking/occupancy` | Query filters | Occupancy snapshots | Fetch current or historical occupancy |

### Prediction

| Method | Endpoint | Request | Response | Purpose |
|---|---|---|---|---|
| POST | `/api/v1/predictions` | Prediction Request | Prediction Result | Generate parking prediction |
| GET | `/api/v1/predictions/{request_id}` | Path request_id | Prediction Result | Fetch a previous prediction |
| GET | `/api/v1/predictions/{request_id}/confidence` | Path request_id | Confidence payload | Fetch confidence detail |

### Recommendation

| Method | Endpoint | Request | Response | Purpose |
|---|---|---|---|---|
| POST | `/api/v1/recommendations` | Recommendation Request | Recommendation Result | Generate ranked parking options |
| GET | `/api/v1/recommendations/{request_id}` | Path request_id | Recommendation Result | Fetch one recommendation set |
| GET | `/api/v1/recommendations/{request_id}/explanations` | Path request_id | XAI payload | Fetch explanation details |

### Traffic

| Method | Endpoint | Request | Response | Purpose |
|---|---|---|---|---|
| GET | `/api/v1/traffic/current` | Query route/destination | Traffic Data | Fetch current traffic context |
| GET | `/api/v1/traffic/history` | Query route/time window | Traffic series | Fetch historical traffic |

### Weather

| Method | Endpoint | Request | Response | Purpose |
|---|---|---|---|---|
| GET | `/api/v1/weather/current` | Query location | Weather Data | Fetch current weather |
| GET | `/api/v1/weather/history` | Query location/time window | Weather series | Fetch historical weather |

### Events

| Method | Endpoint | Request | Response | Purpose |
|---|---|---|---|---|
| GET | `/api/v1/events/nearby` | Query location/radius | Nearby events | Fetch nearby event pressure |

### ETA

| Method | Endpoint | Request | Response | Purpose |
|---|---|---|---|---|
| POST | `/api/v1/eta/calculate` | Origin/destination | ETA Information | Compute travel and walk ETA |

### Preferences

| Method | Endpoint | Request | Response | Purpose |
|---|---|---|---|---|
| GET | `/api/v1/users/{user_id}/preferences` | Path user_id | User Preferences | Load user preference profile |
| PUT | `/api/v1/users/{user_id}/preferences` | User Preferences | Updated preferences | Update user preferences |

### Analytics

| Method | Endpoint | Request | Response | Purpose |
|---|---|---|---|---|
| GET | `/api/v1/analytics/dashboard` | Query filters | Analytics summary | Populate dashboard KPIs |
| GET | `/api/v1/analytics/trends` | Query filters | Trend series | Fetch trend analysis |

### Notifications

| Method | Endpoint | Request | Response | Purpose |
|---|---|---|---|---|
| POST | `/api/v1/notifications/subscribe` | Subscription payload | Subscription status | Register notification preference |
| GET | `/api/v1/notifications/history` | Query user_id | Notification history | Review past notifications |

## Response Design Notes

- Prediction and recommendation responses should include model metadata, source timestamps, and explanation metadata.
- Error payloads should include a code, message, and traceable request ID.

## API Flow Diagram

```mermaid
sequenceDiagram
  participant U as User
  participant F as Frontend
  participant P as Prediction Service
  participant R as Recommendation Service
  participant X as Explainable AI

  U->>F: Select destination
  F->>P: Send prediction request
  P-->>F: Prediction Result
  F->>R: Send recommendation request
  R-->>X: Request explanation payload
  X-->>R: Ranked explanation data
  R-->>F: Recommendation Result
  F-->>U: Show best parking choices
```
