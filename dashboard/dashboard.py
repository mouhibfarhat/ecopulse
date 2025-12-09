import streamlit as st
import pandas as pd
import plotly.express as px
import requests
import time
import os

# Configuration
API_URL = "http://localhost:8000"
SPIKE_FILE = os.path.join(os.path.dirname(__file__), "../sample_data/spike_trigger.txt")

st.set_page_config(page_title="EcoPulse Dashboard", layout="wide", page_icon="🌿")

# Custom CSS
st.markdown("""
    <style>
    .metric-card {
        background-color: #f0f2f6;
        padding: 20px;
        border-radius: 10px;
        border-left: 5px solid #4CAF50;
    }
    .stButton>button {
        width: 100%;
    }
    </style>
    """, unsafe_allow_html=True)

st.title("🌿 EcoPulse: Industrial Environmental Intelligence")
st.markdown("Real-time monitoring, AI prediction, and compliance tracking for SMEs.")

# Sidebar
st.sidebar.header("Control Panel")
st.sidebar.subheader("Simulation Controls")

if st.sidebar.button("🔥 Trigger Emission Spike"):
    with open(SPIKE_FILE, "w") as f:
        f.write("ACTIVE")
    st.sidebar.error("⚠️ Spike Event Triggered!")

if st.sidebar.button("✅ Apply Mitigation"):
    if os.path.exists(SPIKE_FILE):
        os.remove(SPIKE_FILE)
    st.sidebar.success("Mitigation Applied. Systems normalizing.")

st.sidebar.markdown("---")
st.sidebar.subheader("Tools")

# Audit Report Button
if st.sidebar.button("📄 Generate Audit Report"):
    try:
        res = requests.get(f"{API_URL}/report")
        if res.status_code == 200:
            st.sidebar.download_button(
                label="⬇️ Download PDF",
                data=res.content,
                file_name="EcoPulse_Audit_Report.pdf",
                mime="application/pdf"
            )
            st.sidebar.success("Report Generated!")
        else:
            st.sidebar.error("Could not generate report. (No data?)")
    except Exception as e:
        st.sidebar.error(f"Error: {e}")

st.sidebar.markdown("---")
st.sidebar.info("EcoPulse Prototype v1.0\nHerotopia Challenge")

# Main Layout
col1, col2, col3, col4 = st.columns(4)

# Fetch Data
try:
    # Get Stats
    stats_res = requests.get(f"{API_URL}/stats")
    stats = stats_res.json()
    
    # Get Prediction
    pred_res = requests.get(f"{API_URL}/predict")
    pred = pred_res.json()
    
    # Get History
    hist_res = requests.get(f"{API_URL}/history")
    history = hist_res.json()
    df = pd.DataFrame(history)
    if not df.empty:
        df['timestamp'] = pd.to_datetime(df['timestamp'])

    # Metrics
    with col1:
        st.metric("Green Score", f"{stats['green_score']}/100", delta=None)
    with col2:
        st.metric("Current CO₂", f"{pred['current_co2']:.0f} ppm", delta=f"{pred['predicted_30min']['val'] - pred['current_co2']:.0f} (30m pred)", delta_color="inverse")
    with col3:
        st.metric("Compliance", stats['compliance_status'], f"{stats['compliance_percent']}%")
    with col4:
        st.metric("Est. Carbon Footprint", f"{stats['carbon_footprint_kg']} kgCO₂/h")

    # Charts
    st.subheader("Real-time Sensor Data")
    
    if not df.empty:
        chart_col1, chart_col2 = st.columns(2)
        
        with chart_col1:
            fig_co2 = px.line(df, x='timestamp', y='co2_level', title='CO₂ Levels (ppm)', markers=True)
            # Add threshold line
            fig_co2.add_hline(y=1000, line_dash="dash", line_color="red", annotation_text="Limit")
            st.plotly_chart(fig_co2, use_container_width=True)
            
        with chart_col2:
            fig_energy = px.line(df, x='timestamp', y='energy_consumption', title='Energy Consumption (kW)', markers=True)
            st.plotly_chart(fig_energy, use_container_width=True)

    # Prediction & Insights
    st.subheader("AI Insights & Recommendations")
    insight_col1, insight_col2 = st.columns(2)
    
    with insight_col1:
        st.markdown("#### 🔮 Future Outlook")
        st.info(f"Trend: **{pred['status'].upper()}**")
        
        # Forecast Data
        forecast_data = pd.DataFrame({
            "Time": ["+10 min", "+30 min", "+60 min"],
            "Predicted CO₂": [
                f"{pred['predicted_10min']['val']:.1f}", 
                f"{pred['predicted_30min']['val']:.1f}", 
                f"{pred['predicted_60min']['val']:.1f}"
            ],
            "Confidence Interval": [
                f"{pred['predicted_10min']['low']:.1f} - {pred['predicted_10min']['high']:.1f}",
                f"{pred['predicted_30min']['low']:.1f} - {pred['predicted_30min']['high']:.1f}",
                f"{pred['predicted_60min']['low']:.1f} - {pred['predicted_60min']['high']:.1f}"
            ]
        })
        st.table(forecast_data)
        
    with insight_col2:
        st.markdown("#### 📋 Recommendations")
        if stats['recommendations']:
            for rec in stats['recommendations']:
                st.warning(f"• {rec}")
        else:
            st.success("System operating optimally.")

    # Leaderboard Section
    st.markdown("---")
    st.subheader("🏆 Eco-Champions Leaderboard")
    
    leaderboard_res = requests.get(f"{API_URL}/leaderboard")
    if leaderboard_res.status_code == 200:
        lb_data = leaderboard_res.json()
        lb_df = pd.DataFrame(lb_data)
        lb_df = lb_df[["rank", "name", "score", "trend"]] # Reorder
        st.dataframe(lb_df, use_container_width=True)

except Exception as e:
    st.error(f"Connection Error: Could not connect to Backend. Ensure 'app.py' is running. ({e})")

# Auto-refresh
time.sleep(2)
st.rerun()
