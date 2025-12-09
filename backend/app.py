from fastapi import FastAPI, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel
from datetime import datetime, timedelta
import pandas as pd
import numpy as np
import random
import os

from .db import get_db, SensorReading, init_db
from .model_loader import model_handler
from .report_generator import generate_audit_report

app = FastAPI(title="EcoPulse API", description="Backend for EcoPulse Environmental System")

# Initialize DB on startup
@app.on_event("startup")
def on_startup():
    init_db()

# Pydantic Models
class SensorData(BaseModel):
    co2_level: float
    pm25: float
    energy_consumption: float
    temperature: float
    humidity: float
    timestamp: Optional[datetime] = None

class PredictionItem(BaseModel):
    val: float
    low: float
    high: float

class PredictionResponse(BaseModel):
    current_co2: float
    predicted_10min: PredictionItem
    predicted_30min: PredictionItem
    predicted_60min: PredictionItem
    status: str

class StatsResponse(BaseModel):
    green_score: float
    carbon_footprint_kg: float
    compliance_status: str
    compliance_percent: float
    recommendations: List[str]

# Constants for Tunisia/Standards
CO2_LIMIT = 1000.0
PM25_LIMIT = 35.0 # 24h standard roughly
GRID_EMISSION_FACTOR = 0.480 # kgCO2/kWh (Approx for Tunisia)

@app.post("/ingest")
def ingest_data(data: SensorData, db: Session = Depends(get_db)):
    # Determine status
    status = "normal"
    if data.co2_level > CO2_LIMIT or data.pm25 > PM25_LIMIT:
        status = "warning"
    if data.co2_level > CO2_LIMIT * 1.5:
        status = "critical"

    db_reading = SensorReading(
        co2_level=data.co2_level,
        pm25=data.pm25,
        energy_consumption=data.energy_consumption,
        temperature=data.temperature,
        humidity=data.humidity,
        status=status,
        timestamp=data.timestamp or datetime.utcnow()
    )
    db.add(db_reading)
    db.commit()
    db.refresh(db_reading)
    return {"message": "Data received", "id": db_reading.id, "status": status}

@app.get("/history")
def get_history(limit: int = 100, db: Session = Depends(get_db)):
    readings = db.query(SensorReading).order_by(SensorReading.timestamp.desc()).limit(limit).all()
    return readings

@app.get("/predict")
def get_prediction(db: Session = Depends(get_db)):
    latest = db.query(SensorReading).order_by(SensorReading.timestamp.desc()).first()
    if not latest:
        raise HTTPException(status_code=404, detail="No data available")
    
    preds = model_handler.predict_horizons(latest.co2_level)
    
    status = "stable"
    if preds["min_30"]["val"] > latest.co2_level * 1.1:
        status = "rising"
    elif preds["min_30"]["val"] < latest.co2_level * 0.9:
        status = "falling"

    return PredictionResponse(
        current_co2=latest.co2_level,
        predicted_10min=preds["min_10"],
        predicted_30min=preds["min_30"],
        predicted_60min=preds["min_60"],
        status=status
    )

@app.get("/stats")
def get_stats(db: Session = Depends(get_db)):
    # Get last hour of data
    one_hour_ago = datetime.utcnow() - timedelta(hours=1)
    readings = db.query(SensorReading).filter(SensorReading.timestamp >= one_hour_ago).all()
    
    if not readings:
        return StatsResponse(
            green_score=0, carbon_footprint_kg=0, 
            compliance_status="No Data", compliance_percent=0, recommendations=[]
        )

    df = pd.DataFrame([r.__dict__ for r in readings])
    
    # 1. Carbon Footprint (Hourly estimate)
    # Sum of energy * factor
    total_energy = df['energy_consumption'].sum() / 60.0 # Assuming readings are roughly per minute or we average. 
    # Actually, if readings are instantaneous kW, Energy (kWh) = Avg Power (kW) * Time (h)
    avg_power = df['energy_consumption'].mean()
    carbon_footprint = avg_power * 1.0 * GRID_EMISSION_FACTOR # for 1 hour
    
    # 2. Compliance
    # Check % of readings within limits
    compliant_readings = df[
        (df['co2_level'] <= CO2_LIMIT) & 
        (df['pm25'] <= PM25_LIMIT)
    ]
    compliance_pct = (len(compliant_readings) / len(df)) * 100
    
    compliance_status = "Good"
    if compliance_pct < 80: compliance_status = "Needs Improvement"
    if compliance_pct < 50: compliance_status = "Non-Compliant"

    # 3. Green Score (0-100)
    # Simple heuristic
    score = compliance_pct * 0.6 + (100 - min(carbon_footprint * 10, 100)) * 0.4
    
    # 4. Recommendations
    recs = []
    if df['co2_level'].mean() > 800:
        recs.append("Improve ventilation immediately.")
    if df['energy_consumption'].mean() > 50: # Arbitrary threshold
        recs.append("High energy usage detected. Check machinery efficiency.")
    if compliance_pct < 100:
        recs.append("Emissions exceed regulatory limits. Schedule maintenance.")

    return StatsResponse(
        green_score=round(score, 1),
        carbon_footprint_kg=round(carbon_footprint, 3),
        compliance_status=compliance_status,
        compliance_percent=round(compliance_pct, 1),
        recommendations=recs
    )

class LeaderboardEntry(BaseModel):
    rank: int
    name: str
    score: float
    trend: str

@app.get("/leaderboard", response_model=List[LeaderboardEntry])
def get_leaderboard(db: Session = Depends(get_db)):
    # 1. Calculate Current User Score
    one_hour_ago = datetime.utcnow() - timedelta(hours=1)
    readings = db.query(SensorReading).filter(SensorReading.timestamp >= one_hour_ago).all()
    
    my_score = 0
    if readings:
        df = pd.DataFrame([r.__dict__ for r in readings])
        avg_power = df['energy_consumption'].mean()
        carbon_footprint = avg_power * 1.0 * GRID_EMISSION_FACTOR
        
        compliant_readings = df[(df['co2_level'] <= CO2_LIMIT) & (df['pm25'] <= PM25_LIMIT)]
        compliance_pct = (len(compliant_readings) / len(df)) * 100
        
        my_score = compliance_pct * 0.6 + (100 - min(carbon_footprint * 10, 100)) * 0.4
        my_score = round(my_score, 1)
    
    # 2. Generate Competitor Scores
    competitors = [
        {"name": "Tunis Textiles", "base": 85},
        {"name": "Sfax Olive Oil", "base": 92},
        {"name": "Gabes Chem", "base": 65},
        {"name": "Bizerte Tech", "base": 78}
    ]
    
    leaderboard = []
    # Add competitors with some random fluctuation
    for comp in competitors:
        score = comp["base"] + random.uniform(-2, 2)
        leaderboard.append({
            "name": comp["name"],
            "score": round(min(max(score, 0), 100), 1),
            "trend": random.choice(["stable", "up", "down"])
        })
    
    # Add current user
    leaderboard.append({
        "name": "My Facility (You)",
        "score": my_score,
        "trend": "stable"
    })
    
    # Sort by score descending
    leaderboard.sort(key=lambda x: x["score"], reverse=True)
    
    # Assign ranks
    result = []
    for i, entry in enumerate(leaderboard):
        result.append(LeaderboardEntry(
            rank=i+1,
            name=entry["name"],
            score=entry["score"],
            trend=entry["trend"]
        ))
        
    return result

@app.get("/report")
def get_report(db: Session = Depends(get_db)):
    # Reuse logic from get_stats (simplified)
    one_hour_ago = datetime.utcnow() - timedelta(hours=1)
    readings = db.query(SensorReading).filter(SensorReading.timestamp >= one_hour_ago).all()
    
    if not readings:
        raise HTTPException(status_code=404, detail="Not enough data to generate report")

    df = pd.DataFrame([r.__dict__ for r in readings])
    
    # Stats
    avg_power = df['energy_consumption'].mean()
    carbon_footprint = avg_power * 1.0 * GRID_EMISSION_FACTOR
    compliant_readings = df[(df['co2_level'] <= CO2_LIMIT) & (df['pm25'] <= PM25_LIMIT)]
    compliance_pct = (len(compliant_readings) / len(df)) * 100
    
    compliance_status = "Good"
    if compliance_pct < 80: compliance_status = "Needs Improvement"
    if compliance_pct < 50: compliance_status = "Non-Compliant"

    score = compliance_pct * 0.6 + (100 - min(carbon_footprint * 10, 100)) * 0.4
    
    recs = []
    if df['co2_level'].mean() > 800: recs.append("Improve ventilation immediately.")
    if df['energy_consumption'].mean() > 50: recs.append("High energy usage detected.")
    if compliance_pct < 100: recs.append("Emissions exceed regulatory limits.")

    stats = {
        "green_score": round(score, 1),
        "compliance_status": compliance_status,
        "compliance_percent": round(compliance_pct, 1),
        "carbon_footprint_kg": round(carbon_footprint, 3),
        "recommendations": recs
    }
    
    history_summary = {
        "avg_co2": df['co2_level'].mean(),
        "max_co2": df['co2_level'].max(),
        "avg_energy": df['energy_consumption'].mean()
    }
    
    # Generate PDF
    pdf_path = generate_audit_report(stats, history_summary)
    
    return FileResponse(pdf_path, media_type='application/pdf', filename="EcoPulse_Audit_Report.pdf")
