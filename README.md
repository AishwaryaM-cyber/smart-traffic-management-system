# 🚀 Smart Traffic Management & AI Stable Route Guidance System

An end-to-end, AI-powered city traffic management platform and stable navigation system. Built with **FastAPI (Python)**, **React + Tailwind CSS**, **PostgreSQL**, **Socket.IO**, and an **AI Traffic Load-Balancing Engine**.

---

## 🌟 Key Features

### 1. Centralized Traffic Management Dashboard (City Operations Center)
- **Live Vehicle Map:** Interactive map displaying live GPS positions of 10–20+ active connected vehicles.
- **Traffic Density Color Coding:** 
  - 🟢 **Green:** Free Flow (>45 km/h)
  - 🟡 **Yellow:** Moderate Density (25 - 45 km/h)
  - 🔴 **Red:** Heavy Congestion (<25 km/h)
  - ⬛ **Black / Warning:** Incident / Road Closure / Accident
- **Incident & Emergency Injector:** Interactively add road blocks, traffic jams, or vehicle accidents and watch the AI system respond in real time.
- **Traffic Signal Status:** Monitor and manage smart traffic light signals across key intersections.
- **Real-Time Analytics:** System metrics including average speed, congestion ratio, route stability score, and total active trips.

### 2. User Mobile Application Simulator (Driver Navigation App)
- **User Authentication:** Login and registration interface.
- **Origin & Destination Selection:** Pick points on the city map to calculate stable optimal routes.
- **Turn-by-Turn Navigation:** Live navigation cards showing speed, upcoming maneuvers, and remaining distance.
- **Route Stability Enforcement:** Eliminates "route jitter" common in traditional apps. The route is **locked** and recalculates **only during true emergencies** (accidents, road closures, severe unexpected jams).
- **Emergency Rerouting Notifications:** Instant alerts when an emergency forces an automated route update.

### 3. Centralized AI Routing & Dynamic Load-Balancing Engine
- **Social Optimum Routing:** Prevents selfish routing bottlenecks (where all drivers take the single "shortest" path and create a gridlock).
- **Multi-Objective Cost Model:**
  $$\text{Cost}(e) = \text{Length}(e) \times \left(1 + \alpha \cdot \frac{\text{Vehicles}(e)}{\text{Capacity}(e)}\right) + \text{IncidentDelay}(e) + \text{SignalDelay}(e)$$
- **Emergency Threshold Lock:** Reroutes only when cost penalty delta $\Delta > \tau_{\text{emergency}}$.
- **Traffic Prediction:** Machine learning regression & speed decay models predicting bottleneck formation 15 minutes ahead.

---

## 🏗️ Technology Stack

- **Frontend:** React, Tailwind CSS, Leaflet / Google Maps API Layer, Socket.IO Client, Lucide Icons
- **Backend:** FastAPI (Python 3.10+), Python-SocketIO, Uvicorn, Pydantic v2
- **Database:** PostgreSQL (SQLAlchemy async engine / asyncpg) + PostgreSQL schema (`schema.sql`)
- **AI & Graph Algorithms:** NetworkX / Custom Dijkstra & Multi-Objective Load Balancer, NumPy
- **Real-Time Communication:** WebSockets via Socket.IO
- **Containerization:** Docker & Docker Compose

---

## ⚡ Quick Start Guide

### Option 1: Docker Compose (Recommended)

```bash
# Clone and enter directory
cd smart_traffic_system

# Copy environment file
cp .env.example .env

# Build and start all services (Frontend, Backend, PostgreSQL)
docker-compose up --build
```
Access the application at:
- **Frontend Dashboard & Mobile Simulator:** `http://localhost:3000`
- **FastAPI Documentation:** `http://localhost:8000/docs`

---

### Option 2: Local Execution without Docker

#### 1. Backend Setup (FastAPI)

```bash
cd backend

# Create virtual environment
python -m venv venv
# On Windows:
venv\Scripts\activate
# On Linux/macOS:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run backend server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

#### 2. Frontend Setup (React)

```bash
cd frontend

# Install packages
npm install

# Start Vite dev server
npm run dev
```

Open `http://localhost:5173` (or `http://localhost:8000` if serving directly via FastAPI).

---

## 📂 Project Structure

```
smart_traffic_system/
├── backend/
│   ├── app/
│   │   ├── main.py                # FastAPI entry point & Socket.IO server setup
│   │   ├── config.py              # Configuration & settings
│   │   ├── database.py            # PostgreSQL connection & ORM engine
│   │   ├── models.py              # SQLAlchemy models
│   │   ├── schema.sql             # Raw PostgreSQL DDL schema definition
│   │   ├── ai_engine.py           # AI Routing & Load Balancer Engine
│   │   ├── traffic_prediction.py  # Machine Learning prediction model
│   │   ├── simulation.py          # Real-time multi-vehicle GPS movement simulator
│   │   └── routers/
│   │       ├── auth.py            # Login & user registration endpoints
│   │       ├── routes.py          # AI route calculation & reroute endpoints
│   │       ├── vehicles.py        # GPS coordinates & active vehicle state
│   │       ├── incidents.py       # Accidents, closures & traffic jams
│   │       └── analytics.py       # Traffic flow metrics & summary stats
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
│   ├── public/
│   │   └── index.html
│   ├── src/
│   │   ├── components/
│   │   │   ├── DashboardView.jsx     # Traffic Management Operations Dashboard
│   │   │   ├── DriverAppView.jsx     # Mobile App Simulator for Drivers
│   │   │   ├── AIInspectorView.jsx   # AI Load Balancing vs Selfish Router inspector
│   │   │   ├── MapView.jsx           # Interactive Leaflet/Google Maps map component
│   │   │   └── SimulationControls.jsx# Incident injector & speed controls
│   │   ├── App.jsx                   # Main layout with tab switcher
│   │   ├── index.css                 # Tailwind CSS styles & map styling
│   │   └── main.jsx                  # React application root
│   ├── package.json
│   ├── vite.config.js
│   ├── tailwind.config.js
│   └── Dockerfile
├── .env.example
├── docker-compose.yml
└── README.md
```

---

## 🛡️ License
MIT License. Built for Smart City AI Traffic Management.
