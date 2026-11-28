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
- **Frontend Framework**: React.js 18, Tailwind CSS, Lucide Icons
- **Database**: SQLite (default zero-configuration runtime) / PostgreSQL (via SQLAlchemy ORM)
- **Security**: JSON Web Tokens (JWT) & bcrypt password hashing
- **Testing Framework**: pytest 9.2.0

---

## 4. How to Run the Application

### Option A: One-Click Launch (Windows)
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
python run.py
```

**Frontend:**
```bash
cd frontend
npm run dev
```

---

## 5. Demo Accounts for Presentation
The system comes pre-seeded with accounts and initial demo data:
1. **Driver / User Account**:
   - Email: `alex.morgan@example.com`
   - Password: `password123`
   - Vehicles: `Toyota Corolla` (Car), `Nissan Leaf` (EV with charging requirement)
2. **Administrator Account**:
   - Email: `admin@mits.ac.in`
   - Password: `admin123`

---

## 6. Verification & Automated Testing
To run the automated test suite covering all test cases from Chapter 5 (FT01–FT10, AT01–AT10, IT01–IT08, ST01–ST08):
```bash
cd backend
python -m pytest tests/test_smart_parking_capstone.py -v
```
All 12 automated test cases pass with 100% success rate.

## 7. DataBase verification
In pgAdmin 4 (Visual UI)
Open pgAdmin 4 from your Windows Start Menu.

Enter your master password: admin123.
In the left browser tree, expand: Servers 
→
→ PostgreSQL 19 
→
→ Databases 
→
→ smart_parking 
→
→ Schemas 
→
→ public 
→
→ Tables.
You will see:
bookings
parking_edges
parking_facilities
parking_nodes
parking_slots
users
vehicles
Right-click on any table (e.g. parking_slots) 
→
→ View/Edit Data 
→
→ All Rows.
