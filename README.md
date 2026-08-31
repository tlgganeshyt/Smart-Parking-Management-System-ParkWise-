# ParkSense AI: Intelligent Real-Time Parking Prediction and Smart Space Recommendation System

ParkSense AI is an advanced, AI-driven smart parking decision-support system. Instead of simply listing current parking space utilization, ParkSense AI predicts **future parking availability at the user's estimated time of arrival (ETA)** by combining a machine learning pipeline, live parking occupancy sensors, real-time traffic/weather telemetry data, and user personalization contexts.

---

## Team Members & Academic Information

- **Avradeep Ghosh** (Reg No: 23BCS10155) – Team Lead
- **Suparna Deb Burman** (Reg No: 23BCS10993) – Team Member
- **Academic Institution**: Course Project / Academic Submission (2026)

---

## 1. Project Overview

ParkSense AI is structured as a modern multi-service web application composed of:
1. **React Frontend**: A responsive dashboard styling high-fidelity visuals using Tailwind CSS, Framer Motion animations, and Lucide icons.
2. **FastAPI Backend**: A highly modular Python REST API that manages users, auth, database actions, websocket connections, and ML model inference.
3. **Machine Learning Pipeline**: A data science pipeline that trains regression models (e.g., Gradient Boosting) to forecast future parking availability.
4. **PostgreSQL Database**: A relational database layer using SQLAlchemy ORM and Alembic migrations.

---

## 2. Problem Statement

Drivers in urban areas spend a significant amount of time searching for available parking. This causes traffic congestion, increases fuel consumption, and raises carbon emissions. Traditional systems only display the *current* state of parking lots. However, by the time a driver arrives at their destination (their ETA), those slots may already be occupied. There is a need for a predictive system that projects availability at the arrival time and recommends the optimal space.

---

## 3. Objectives

- **Predict Future Availability**: Train high-accuracy machine learning models to forecast availability rates based on dynamic (traffic, weather, ETA, temporal events) and static attributes.
- **Rank and Recommend Spaces**: Implement a multi-criteria ranking algorithm that calculates a Parking Probability Score (PPS) and recommends the best parking location.
- **Minimize Arrival Risk**: Provide a Parking Risk Score (PRS) that alerts users of potential parking failures prior to arrival.
- **Provide Real-Time Synchronization**: Connect frontend components via WebSockets to broadcast live allocation updates and prediction changes.

---

## 4. Key Features

- **Predictive Analytics Engine**: Employs Gradient Boosting to predict parking probability.
- **Smart Recommendation Engine**: Tailors top-N parking recommendations using user-defined cost and distance preferences.
- **Interactive Parking Map**: Visualizes parking lot coordinates, routes, and occupancy states on Google Maps.
- **City Digital Twin**: Renders hierarchical system telemetry (Zones $\rightarrow$ Lots $\rightarrow$ Slots) representing live parking states across a city.
- **Stateless Authentication**: Uses JWT tokens and securely hashed passwords for user profile registration and preference management.
- **Live Websocket Notifications**: Emits reactive alerts to update the dashboard instantly when allocations are modified.

---

## 5. System Architecture

The core backend follows a Clean Architecture layout, keeping business logic independent of external databases and framework layers:

```text
backend/app/
├── models/            # SQLAlchemy Database Entities (User, Lot, Zone, Slot, Allocation)
├── schemas/           # Pydantic Request/Response validation models
├── repositories/      # Database Access Object (DAO) Abstractions (CRUD actions)
├── services/          # Business logic coordinators (Recommendation, Prediction, Traffic, Weather)
├── api/               # API endpoint definitions (endpoints/ and predictions.py)
├── database/          # Session management, migrations, and database seeding
└── core/              # Shared settings, config validation, and security utilities
```

### Core Runtime Flow

```mermaid
flowchart TD
  U[User App] -->|1. Destination & ETA| FE[React Dashboard]
  FE -->|2. Request Recommendations| API[FastAPI Gateway]
  API -->|3. Read database state| DB[(PostgreSQL)]
  API -->|4. Get traffic/weather signals| PROXY[Proxy Services]
  PROXY -->|Google Maps & OpenWeather API| EXT[External APIs / Mocks]
  API -->|5. Predict Availability| MLE[ML Prediction Engine]
  MLE -->|Loads best_model.pkl| GBR[Gradient Boosting Regressor]
  GBR -->|Output: Future P_ML| REC[Recommendation Service]
  REC -->|6. Calculate PPS / PRS| REC_ENG[Multi-Criteria Ranking]
  REC_ENG -->|7. Return Top Ranked Lots| FE
  FE -->|8. Visualizes Map & Route| MAP[Google Maps JS SDK]
```

*For more details, see the dedicated [docs/SYSTEM_ARCHITECTURE.md](file:///c:/Users/AVRADEEP/OneDrive/Desktop/ParkSense-AI/docs/SYSTEM_ARCHITECTURE.md).*

---

## 6. Technology Stack

### Frontend
- **React 18** with **TypeScript** & **Vite**
- **Tailwind CSS** (for styling and layouts)
- **Framer Motion** (for smooth micro-animations)
- **Axios** (for centralized API consumption)
- **React Router Dom** (for page navigation)

### Backend
- **FastAPI** (ASGI web framework)
- **Uvicorn** (production server)
- **Pydantic v2** (input validation and settings management)
- **SQLAlchemy** (async ORM layer)
- **Alembic** (database migrations)
- **Bcrypt & PyJWT** (authentication and hashing)

### Machine Learning
- **Pandas** & **NumPy** (data wrangling)
- **Scikit-learn** (preprocessing and modeling)
- **Joblib** (model serialization)
- **CatBoost**, **XGBoost**, **LightGBM** (model comparison)
- **SHAP** (model explainability and feature importance)

---

## 7. Project Structure

The project repository is structured as follows:

```text
ParkSense-AI/
├── backend/                  # FastAPI Application, Pytest suite, Dockerfile
│   ├── alembic/              # Database migration history
│   ├── app/                  # Main source package (API, services, models)
│   └── tests/                # Async endpoint tests
├── frontend/                 # React Application, Vite setup, Dockerfile
│   ├── src/                  # Components, contexts, pages, hooks, services
│   └── public/               # Static assets
├── ml/                       # Machine Learning codebase
│   ├── preprocessing/        # Custom transformers, scalers, and encoders (.pkl)
│   ├── saved_models/         # Serialized ML model and metadata files (.pkl, .json)
│   ├── training/             # Trainer scripts
│   ├── evaluation/           # Performance charts and reports
│   └── reports/              # Detailed Markdown analytical documents
├── dataset/                  # Synthetic dataset generator and metadata
├── docs/                     # Architectural documents and UML designs
├── documentation/            # Deployment and production guides
├── docker-compose.prod.yml   # Docker Compose file for multi-service stack
├── .gitignore                # Optimized git ignore patterns
├── .env.example              # Consolidated environment configuration file
└── LICENSE                   # MIT License
```

---

## 8. Machine Learning Component & Prediction System

The prediction service forecasts the probability that a parking lot will have vacant spaces when the driver arrives at their destination.

- **Model Selection**: GradientBoostingRegressor
- **Target Variable**: `availability_probability` (clamped to $[0.0, 1.0]$)
- **Features Used (87 in total)**:
  - *Static attributes*: capacity, parking cost, covered parking, security rating, accessibility, EV charging.
  - *Dynamic attributes*: ETA, distance, walking distance, traffic density, road congestion, average speed.
  - *Environmental attributes*: temperature, humidity, rainfall, weather condition (clear, cloudy, rainy, windy, stormy, foggy).
  - *Temporal attributes*: hour, day of week, season, weekend, holiday, peak hour, nearby event, expected crowd.

### Model Evaluation Metrics
The model was validated using a train/test split. The performance metrics logged in the metadata are:

| Metric | Validation Set | Test Set |
| :--- | :--- | :--- |
| **$R^2$ Score** | **0.8541** | **0.8521** |
| **Mean Absolute Error (MAE)** | **0.0415** | **0.0423** |
| **Root Mean Squared Error (RMSE)** | **0.0522** | **0.0528** |
| **MAPE** | **13.03%** | **13.50%** |

*Model assets (best_model.pkl, preprocessor.pkl, model_metadata.json) are loaded dynamically on backend startup via the `PredictionService`.*

---

## 9. Prediction & Ranking Algorithms

### Parking Probability Score (PPS)
The system calculates a composite Parking Probability Score (PPS) that balances future ML forecasts with real-time sensor observations:

$$PPS = 0.7 \times P_{ML} + 0.3 \times P_{Live}$$

Where:
- $P_{ML}$: The ML model's forecasted availability probability at the user's ETA (expressed as a percentage).
- $P_{Live}$: The current live sensor vacancy rate of the parking lot ($\frac{\text{Vacant Slots}}{\text{Total Slots}}$).

### Parking Risk Score (PRS)
The risk of arrival failure is categorized based on the forecasted probability:
- **Low Risk**: $PPS \ge 75\%$
- **Medium Risk**: $50\% \le PPS < 75\%$
- **High Risk**: $25\% \le PPS < 50\%$
- **Very High Risk**: $10\% \le PPS < 25\%$
- **Critical Risk**: $PPS < 10\%$

### Smart Recommendation Engine
Ranks available lots using user preference tolerances:
- **Filter**: Removes parking lots exceeding the user's maximum walking distance preference.
- **Rank**: Ranks candidates based on a weighted sum of PPS, travel cost, and walking distance.

---

## 10. Real-Time Modules & Map Integrations

### Live Parking & WebSocket Sync
The backend provides WebSocket endpoints (`/api/v1/parking/ws`) allowing the frontend to subscribe to real-time events.
- Broadcasts `prediction_updated` when new predictions are generated.
- Broadcasts `allocation_created` and `allocation_released` to synchronize parking slot status across active dashboards instantly without page reloading.

### Interactive Parking Map
The React map component uses `@react-google-maps/api` to:
- Render active parking lot locations.
- Display routes from the user's simulated location to the selected parking lot.
- Incorporate live weather and traffic status overlays.

*Note: In local development, if external API keys are omitted, the backend proxies gracefully fall back to mock traffic and weather data pipelines, ensuring fully functional offline runs.*

### City Digital Twin
Provides a hierarchical overview of the parking grid:
- **City Level**: Aggregated metrics (total capacity, active occupancies, system utilization).
- **Zone Level**: Renders priority levels and average pricing.
- **Lot/Slot Level**: Live grid layout displaying which slots are occupied/vacant and mapping their sensor states.

---

## 11. Authentication & Personalization

- **JWT Authentication**: Secure stateless authentication using JWT access tokens.
- **User Personalization**: Stores user-specific profiles and preferences (preferred travel mode, max walking distance, price sensitivity, and vehicle details like EV capability).
- **Favorites**: Allows users to star their favorite parking lots for fast dashboard access.

---

## 12. Local Setup & Installation

### Requirements
- **Python**: 3.12+
- **Node.js**: 18+ (with npm)
- **PostgreSQL**: 15+ (local or Dockerized)

### Step 1: Clone and Configure Environment
Copy the environment variables template and configure your values:

```bash
# In the project root directory
cp .env.example backend/.env
cp .env.example frontend/.env
```

Edit `backend/.env` and `frontend/.env` to configure your specific PostgreSQL connection and API keys.

### Step 2: Set Up Backend
Initialize a virtual environment, install dependencies, run migrations, and seed sample data:

```bash
cd backend
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -r requirements.txt

# Run migrations and seed database (automatically handled on first startup)
python run.py
```

### Step 3: Set Up Frontend
Install node modules and launch the Vite development server:

```bash
cd ../frontend
npm install
npm run dev
```

### Step 4: Machine Learning Setup (Optional)
If you want to train new models or compare different regressors:

```bash
# Activate your backend virtual environment
# Run the pipeline orchestrator
python ml/pipeline/run_pipeline.py
```

---

## 13. API Usage Examples

The FastAPI backend exposes interactive Swagger documentation at `http://localhost:8000/docs`.

### Generate Parking Prediction
**Request**:
```bash
curl -X 'POST' \
  'http://localhost:8000/api/v1/predictions' \
  -H 'Content-Type: application/json' \
  -d '{
    "lot_id": "lot_mall_east",
    "zone_id": "zone_mall_district",
    "temporal_info": {
      "timestamp": "2026-08-31T15:30:00Z",
      "hour": 15,
      "minute": 30,
      "day": 31,
      "week": 35,
      "month": 8,
      "season": "summer",
      "weekend": false,
      "holiday": false,
      "peak_hour": true
    },
    "traffic_info": {
      "traffic_density": 0.45,
      "average_speed": 42.5,
      "road_congestion": 0.52
    },
    "weather_info": {
      "temperature": 28.5,
      "humidity": 65.0,
      "rainfall": 0.0,
      "wind_speed": 12.0,
      "weather_condition": "clear"
    },
    "event_info": {
      "nearby_event": false,
      "event_type": "none",
      "expected_crowd": 0,
      "event_distance": 999.0
    },
    "user_context": {
      "eta": 20.0,
      "distance": 8.5,
      "walking_distance": 150.0,
      "preferred_distance": 500.0,
      "preferred_cost": 2.5,
      "vehicle_type": "four-wheeler",
      "ev_vehicle": false
    }
  }'
```

**Response snippet**:
```json
{
  "request_id": "pred_req_20260831131500",
  "lot_id": "lot_mall_east",
  "parking_probability_score": 0.8145,
  "parking_risk_score": "low",
  "prediction_confidence": "High",
  "confidence_value": 0.854,
  "model_version": "pps-GBR-v1"
}
```

---

## 14. Screenshots & Demo
*(Screenshots will be uploaded directly to the repository during staging. Below are the registered view templates)*:

- **01-landing-page.png**: Interactive entrance page introducing ParkSense AI.
- **02-login.png**: Glassmorphism overlay for secure user sign-in.
- **03-dashboard.png**: System telemetry cards, predictive insights, and recent alerts.
- **04-live-parking.png**: Grid layout showcasing slot vacancy and real-time status.
- **05-smart-recommendation.png**: Ranked parking candidates tailored to search parameters.
- **06-parking-map.png**: Geolocation markers, active routes, and traffic/weather overlays.
- **07-prediction-analytics.png**: Feature importance bars and detailed model score breakdowns.
- **08-city-digital-twin.png**: Hierarchical navigation of zones, lots, and slots.

---

## 15. Limitations & Future Scope

### Current Limitations
- **API Keys**: Dynamic Google Maps routes and OpenWeatherMap metrics require personal API credentials. If omitted, mock proxies inject synthesized data.
- **Simulated Sensors**: Live slots and allocations simulate physical occupancy sensors.
- **Model Training**: The predictive model is trained on a high-fidelity correlation-aware synthetic dataset.

### Future Scope
- **Real-Time Video Ingestion**: Integrating computer vision pipelines to analyze CCTV cameras and count vehicles dynamically.
- **Edge Deployment**: Compiling the predictive model into lightweight binaries for deployment on local parking controllers.
- **Cross-City Routing**: Optimizing travel paths across multiple transport zones and parking centers.

---

## 16. Academic Project Information & Disclaimer

*Disclaimer: This repository is part of an academic submission. Please consult university guidelines and plagiarism policies before reproducing or submitting this project for other coursework.*

---

## 17. License
This project is licensed under the MIT License - see the [LICENSE](file:///c:/Users/AVRADEEP/OneDrive/Desktop/ParkSense-AI/LICENSE) file for details.