# Smart Parking Management System (ParkWise)
### An AI-Based Intelligent Parking Allocation and Dynamic Path Optimization System

**Bachelor of Technology in Computer Science & Engineering**  
**Madanapalle Institute of Technology & Science (MITS)**  
(UGC – Autonomous, Affiliated to JNTUA, Ananthapuramu)  
Academic Year: 2026–2027

---

## Project Authors & Supervision
- **G. ESWAR** – 24691A05B3
- **P. GANESH** – 24691A05C4
- **T. GANESH** – 24691A05C5
- **V. GANESH** – 24691A05C6
- **Project In-Charge / Guide:** **Mrs. M. Sri Lakshmi Preethi**, Assistant Professor, Dept. of CSE
- **Head of the Department:** **Dr. M. Sreedevi**, Professor & Head, Dept. of CSE

---

## 1. Project Overview & Abstract
The **Smart Parking Management System (ParkWise)** is an intelligent web-based parking allocation and navigation platform designed for organized facilities such as university campuses, hospitals, shopping centers, offices, and airports. 

Unlike conventional systems that merely indicate slot availability, ParkWise incorporates:
1. **Knowledge-Based Decision Engine**: Evaluates vehicle physical dimensions (length, width, height), vehicle types (Car, SUV, Bike, Truck), EV charging support, and accessibility requirements.
2. **Intelligent Slot Scoring**: Evaluates candidate slots using multi-factor weighted scoring (compatibility, accessibility, low congestion, and destination proximity) as defined in Section 4.4 Listing 4.1.
3. **BFS Reachability Verification**: Employs Breadth-First Search (`collections.deque`) on graph topology to verify continuous physical path reachability from the facility entrance to the candidate slot (Listing 4.2).
4. **A* Path Planning**: Computes the optimal, lowest-cost route using the evaluation function $f(n) = g(n) + h(n)$ via a priority queue (`heapq`) (Listing 4.3).
5. **Dynamic Route Recalculation**: Adaptively detects blocked nodes/edges (aisle blockages or temporary maintenance) and immediately recalculates alternative routes in real-time.
6. **Administrative Management**: Provides facility oversight, slot status overrides, and navigation graph maintenance.

---

## 2. System Architecture & Modules

```mermaid
flowchart TD
    U[Driver / User] -->|1. Vehicle & Requirements| UI[React & Tailwind Frontend]
    UI -->|2. REST API / JWT Auth| API[FastAPI Backend Gateway]
    API -->|3. Knowledge Validation| KB[Knowledge-Based Decision Engine]
    KB -->|4. Multi-Factor Scoring| SCORE[Intelligent Slot Scoring Engine]
    SCORE -->|5. Verify Reachability| BFS[BFS Reachability Module]
    BFS -->|6. Calculate Path| ASTAR[A* Path Planning Engine]
    ASTAR -->|7. Dynamic Obstacle Check| RECALC[Dynamic Route Recalculator]
    API -->|8. Relational Storage| DB[(PostgreSQL / SQLite Database)]
```

### Functional Modules:
- **Module 3.1.1: User Authentication Module** (JWT-based secure authentication & role-based access).
- **Module 3.1.2: Vehicle Registration Module** (Dimensions, type, EV requirements).
- **Module 3.1.3: Parking Slot Management Module** (Slot dimensions, types, availability).
- **Module 3.1.4: Knowledge-Based Decision Engine** (Classifies slots into Suitable, Partially Suitable, Not Suitable).
- **Module 3.1.5: Intelligent Slot Scoring Module** (Ranks eligible spaces based on suitability weights).
- **Module 3.1.6: BFS Reachability Verification Module** (Graph traversal from Entrance to Slot).
- **Module 3.1.7: A* Path Planning Module** ($f(n) = g(n) + h(n)$).
- **Module 3.1.8: Dynamic Route Recalculation Module** (Real-time path updates for blocked aisles).
- **Module 3.1.9: Parking Booking Module** (Slot reservations & confirmation generation).
- **Module 3.1.10: Administrative Management Module** (Facility & graph oversight).

---

## 3. Technology Stack
- **Backend Framework**: Python 3.10+ / FastAPI
- **Frontend Framework**: React.js 18, Tailwind CSS, Lucide Icons, Framer Motion
- **Interactive Web App**: Streamlit (Alternative visual analytics interface)
- **Database**: PostgreSQL (Production) / SQLite (Zero-configuration embedded) via SQLAlchemy ORM
- **Security**: JSON Web Tokens (JWT) & bcrypt password hashing
- **Testing Framework**: pytest 9.2.0

---

## 4. How to Run the Application

### Option A: One-Click Launch (Unified Mode)
Double-click `start.bat` or run:
```bash
python run.py
```
This automatically starts the unified FastAPI server and hosts the React application at:
- **Application UI**: [http://127.0.0.1:8000](http://127.0.0.1:8000)
- **Interactive Swagger Docs**: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
- **Capstone Listing 4.4 Endpoint**: [http://127.0.0.1:8000/recommendations](http://127.0.0.1:8000/recommendations)

### Option B: Separate Frontend & Backend Development Mode
**Backend:**
```bash
cd backend
python -m uvicorn app.main:app --reload --port 8000
```

**Frontend:**
```bash
cd frontend
npm run dev
```

---

## 5. Streamlit Application & Cloud Deployment

In addition to the React/FastAPI stack, the repository includes a standalone interactive **Streamlit** dashboard (`streamlit_app.py`) for live demonstrations and cloud deployment.

### A. Run Streamlit Locally
1. Double-click `start_streamlit.bat`, or run:
   ```bash
   python -m streamlit run streamlit_app.py
   ```
2. Open your browser at: [http://localhost:8501](http://localhost:8501)

### B. Deploy on Streamlit Community Cloud (Free Public URL)
To deploy this project to the web without needing a dedicated server:
1. Go to [share.streamlit.io](https://share.streamlit.io) and sign in with your GitHub account.
2. Click **"New app"** (or **"Create app"**).
3. Fill in the repository details:
   - **Repository**: `tlgganeshyt/Smart-Parking-Management-System-ParkWise-`
   - **Branch**: `main`
   - **Main file path**: `streamlit_app.py`
4. Click **"Deploy!"**.
5. Streamlit Cloud automatically reads the root `requirements.txt`, installs dependencies, and provides a public link (e.g. `https://smart-parking-parkwise.streamlit.app`) accessible from any browser or mobile phone.

### Streamlit Dashboard Features:
- 🎯 **AI Intelligent Slot Allocation**: Vehicle dimension inputs, EV charging, accessibility filters, and preference weight sliders ($S = \sum w_i \cdot s_i$).
- 🗺️ **A* Dynamic Path Planning**: Real-time optimal route planning ($f(n) = g(n) + h(n)$) with dynamic obstacle toggles and 2D route graph visualization.
- 🌐 **BFS Reachability Verification**: Interactive queue-based reachability check from Entrance to target slot.
- 📊 **Live Database View**: Live view of parking slots, facilities, bookings, and vehicle records.
- 📈 **ML Availability Predictor**: ETA-based parking occupancy probability and Parking Risk Score (PRS) prediction.

---

## 6. Demo Accounts for Presentation
The system comes pre-seeded with accounts and initial demo data:
1. **Driver / User Account**:
   - Email: `alex.morgan@example.com`
   - Password: `password123`
   - Vehicles: `Toyota Corolla` (Car), `Nissan Leaf` (EV with charging requirement)
2. **Administrator Account**:
   - Email: `admin@mits.ac.in`
   - Password: `admin123`

---

## 7. Verification & Automated Testing
To run the automated test suite covering all test cases from Chapter 5 (FT01–FT10, AT01–AT10, IT01–IT08, ST01–ST08):
```bash
cd backend
python -m pytest tests/test_smart_parking_capstone.py -v
```
All 12 automated test cases pass with a 100% success rate.

---

## 8. Database Inspection & Verification

### Option A: Terminal CLI Inspector
To quickly inspect tables directly from the command line:
```bash
python scripts/show_database.py
```
This queries the active database (PostgreSQL on `localhost:5432/smart_parking` or SQLite `smart_parking.db`) and displays formatted tables and record counts.

### Option B: Visual Inspection via pgAdmin 4
1. Open **pgAdmin 4** from your Start Menu.
2. Enter your master password (e.g., `admin123`).
3. In the left browser tree, expand:
   `Servers` $\rightarrow$ `PostgreSQL 19` $\rightarrow$ `Databases` $\rightarrow$ `smart_parking` $\rightarrow$ `Schemas` $\rightarrow$ `public` $\rightarrow$ `Tables`.
4. Tables visible:
   - `bookings`
   - `parking_edges`
   - `parking_facilities`
   - `parking_nodes`
   - `parking_slots`
   - `users`
   - `vehicles`
5. Right-click on any table (e.g. `parking_slots`) $\rightarrow$ **View/Edit Data** $\rightarrow$ **All Rows**.

---

## 9. Repository Structure

```
ParkSense-AI/
├── backend/                  # FastAPI backend source code
│   ├── app/                  # Application core, API routes, models, AI engine
│   │   ├── ai_engine/        # A* planner, BFS, scoring, decision engine
│   │   ├── api/endpoints/    # REST API endpoints (auth, slots, navigation, etc.)
│   │   ├── database/         # SQLAlchemy session, init, and seed scripts
│   │   └── models/           # Relational ORM models
│   ├── tests/                # Automated pytest test suites
│   ├── pytest.ini            # Pytest configuration
│   └── requirements.txt      # Backend Python dependencies
├── frontend/                 # React 18 + Tailwind CSS application
│   ├── src/                  # Components, pages, routing, contexts
│   └── dist/                 # Pre-compiled production bundle
├── ml/                       # Machine Learning models & analysis reports
│   └── saved_models/         # Trained model weights (best_model.pkl)
├── scripts/                  # Helper CLI utilities (show_database.py)
├── requirements.txt          # Root dependencies for Streamlit Cloud
├── streamlit_app.py          # Interactive Streamlit application
├── start_streamlit.bat       # Local one-click Streamlit launcher
├── run.py                    # Unified FastAPI + React launcher
├── start.bat                 # Windows one-click application launcher
├── smart_parking.db          # Embedded zero-config SQLite database
└── README.md                 # Project documentation
```
