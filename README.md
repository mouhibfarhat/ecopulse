# 🌿 EcoPulse

**Smart Environmental Intelligence System for SMEs**

EcoPulse is a comprehensive IoT and AI-driven solution designed to help Small and Medium Enterprises (SMEs) in Tunisia track, predict, and reduce their carbon footprint and pollutant emissions.

---

## 🚀 Prototype Description / How It Works

EcoPulse operates as a closed-loop environmental intelligence system.
1.  **Data Ingestion**: Simulated IoT sensors continuously stream real-time data (CO₂, PM2.5, Energy, Temperature) to a central backend.
2.  **Processing & AI**: The FastAPI backend processes this stream, calculating a dynamic "Green Score" and estimating real-time carbon footprint. A Random Forest AI model analyzes trends to forecast emissions 30 minutes into the future.
3.  **Visualization**: A Streamlit dashboard presents this data to facility managers, highlighting compliance status against Tunisian regulations.
4.  **Action**: When anomalies (like the simulated Gabès pollution spike) are detected, the system alerts the user, who can apply mitigation strategies, instantly seeing the Green Score improve.
5.  **Gamification**: An "Eco-Champions Leaderboard" ranks the facility against other simulated SMEs, encouraging competitive sustainability.

---

## 🛠️ Technology / Tools Used

*   **Backend**: Python, FastAPI (High-performance API), SQLAlchemy (ORM).
*   **Database**: SQLite (Lightweight storage for prototype).
*   **AI/ML**: scikit-learn (Random Forest Regressor), Joblib (Model serialization), Pandas/NumPy (Data processing).
*   **Frontend/Dashboard**: Streamlit (Rapid interactive visualization), Plotly (Dynamic charting).
*   **Simulation**: Custom Python scripts for sensor emulation and event injection (MQTT/HTTP simulation).
*   **DevOps**: Git for version control.

---

## 📦 Installation & Usage

### 1. Setup Environment
```bash
pip install -r requirements.txt
```

### 2. Run the Backend
Open a terminal:
```bash
uvicorn backend.app:app --reload
```

### 3. Run the Sensor Simulator
Open a second terminal:
```bash
python simulator/publish.py
```

### 4. Run the Dashboard
Open a third terminal:
```bash
streamlit run dashboard/dashboard.py
```

---

## 📂 Repository Structure
*   `simulator/`: Scripts to generate and send sensor data.
*   `backend/`: API logic, database models, and AI inference.
*   `model/`: Training notebooks and saved model artifacts.
*   `dashboard/`: User interface code.
*   `docs/`: Documentation and demo scripts.
