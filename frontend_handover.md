# Frontend API Integration Technical Handover
## Project: ParkSense AI
### Objective
Integrate the existing React frontend with the already deployed FastAPI backend without altering the UI, design language, component hierarchy, styling, routing, or backend logic.

---
Priority: Preserve the current visual design pixel-for-pixel. Treat the existing UI as production-approved. Only replace mock/static data with live API integrations and state management. Do not refactor or redesign components unless strictly necessary to connect the backend APIs.

# Current Project Status

## Backend
Status: COMPLETE

The FastAPI backend is fully implemented and production deployed.

Available services include:

- Authentication
- User Profiles
- Parking Zones
- Parking Lots
- Parking Slots
- Parking Allocation
- Parking Recommendation Engine
- ML Prediction Engine
- Weather Proxy
- Traffic Proxy
- Health Monitoring
- Prometheus Metrics

Swagger:

```
http://localhost:8000/docs
```

API Prefix

```
/api/v1
```

---

## Frontend

Status:

UI Complete

Dashboard Complete

Theme Complete

Navigation Complete

Responsive Layout Complete

Component Library Complete

Current limitation:

The frontend is still using placeholder/mock data and does not consume backend APIs.

The dashboard itself explicitly states:

> Foundation only
> Dashboard intentionally disconnected from backend, data and ML services.

No redesign is required.

---

# STRICT REQUIREMENTS

The following MUST NOT be changed.

## DO NOT

- Change UI theme
- Change dark mode styling
- Change typography
- Change spacing
- Change animations
- Change navigation
- Change routing
- Change layout
- Change component hierarchy
- Change icons
- Change responsiveness
- Change Tailwind classes
- Change design language
- Change backend code
- Change API contracts
- Change Docker configuration
- Change database schema
- Change ML logic

Treat the backend as production-ready.

Only connect frontend components to backend APIs.

---

# API Base URL

Development

```
http://localhost:8000/api/v1
```

Production

Use relative proxy routing where applicable.

Avoid hardcoding URLs.

Use environment variables.

Example

```
VITE_API_BASE_URL=http://localhost:8000/api/v1
```

---

# Required Integration

## Authentication

Replace mocked login flow.

Use

POST

```
/auth/token
```

Store JWT securely.

Attach Authorization header automatically.

Example

```
Authorization: Bearer <token>
```

---

## User Profile

Replace mock profile.

Endpoints

GET

```
/users/me
```

PUT

```
/users/me/preferences
```

Favorites

GET

```
/users/me/favorites
```

POST

```
/users/me/favorites/{lot_id}
```

DELETE

```
/users/me/favorites/{lot_id}
```

---

## Dashboard

Remove hardcoded statistics.

Replace cards with backend data wherever possible.

Examples

Parking Lots

Use

```
GET /parking/lots
```

Predictions

Use prediction metadata.

```
GET /predictions/metadata
```

Occupancy

Compute from parking slots and allocations.

Recommendation score

Use recommendation endpoint.

Never use hardcoded values.

---

## Parking Map

Current page already renders Google Maps.

Keep existing implementation.

Replace placeholder markers with backend parking lots.

Endpoints

```
GET /parking/lots
```

```
GET /parking/zones
```

Display

- markers
- occupancy
- lot details

Do not redesign the map.

---

## Live Parking

Use

```
GET /parking/lots
```

```
GET /parking/slots/lot/{id}
```

Display

- available slots
- occupied slots
- occupancy percentage

---

## Smart Recommendation

Replace placeholder recommendation panel.

Endpoint

POST

```
/parking/recommendations
```

Populate

- ranked parking lots
- distance
- walking time
- recommendation score

Maintain current UI.

---

## Prediction Analytics

Replace placeholder prediction widgets.

Use

POST

```
/predictions
```

and

GET

```
/predictions/metadata
```

Render prediction results inside existing cards.

No redesign.

---

## Weather

Use

```
GET /external/weather
```

Display weather status using existing widgets.

---

## Traffic

Use

```
GET /external/traffic
```

Populate traffic information using current UI.

---

## Parking Allocation

Connect parking booking flow.

Endpoints

POST

```
/parking/allocations
```

Release

POST

```
/parking/allocations/{id}/release
```

Display booking status.

---

## CRUD Pages

Where management pages already exist, connect them.

Parking Zones

Parking Lots

Parking Slots

Do not redesign tables.

---

# Networking

Use Axios.

Centralize configuration.

Example

```
src/services/api.ts
```

Create reusable API modules.

Avoid duplicate fetch logic.

---

# State Management

Maintain existing architecture.

If Context already exists, continue using it.

Do not introduce Redux unless already present.

---

# Error Handling

Implement

- loading states
- empty states
- API error handling
- authentication expiry
- graceful fallback

Do not replace UI with browser alerts.

---

# Google Maps

Maintain current component.

Use backend parking lots as marker source.

Do not replace Google Maps library.

---

# Performance

Implement

- request caching where appropriate
- pagination if backend supports it
- lazy loading
- optimistic updates where reasonable

Avoid unnecessary polling.

---

# Backend Contract

Backend APIs are considered stable.

Frontend must adapt to backend.

Backend must NOT be modified.

---

# Acceptance Criteria

The task is complete only if:

✓ No placeholder data remains where backend data exists.

✓ Dashboard consumes backend APIs.

✓ Parking pages consume backend APIs.

✓ Recommendation page consumes backend APIs.

✓ Prediction page consumes backend APIs.

✓ Authentication works.

✓ Favorites work.

✓ User profile works.

✓ Google Maps uses backend parking lots.

✓ Existing UI appearance remains visually identical.

✓ No backend code changed.

✓ No design regressions.

✓ Docker deployment continues working without modification.

---

End of handover.