import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor
import joblib
import os

def train():
    print("Training model...")
    np.random.seed(42)
    n_samples = 1000
    
    # Synthetic data
    df = pd.DataFrame({
        'co2_level': np.random.normal(420, 10, n_samples),
    })
    
    # Target: Next 30 min CO2
    df['target_co2_30min'] = df['co2_level'] * 1.01 + np.random.normal(0, 5, n_samples)
    
    X = df[['co2_level']]
    y = df['target_co2_30min']
    
    model = RandomForestRegressor(n_estimators=50, random_state=42)
    model.fit(X, y)
    
    output_path = os.path.join(os.path.dirname(__file__), "saved_model.joblib")
    joblib.dump(model, output_path)
    print(f"Model saved to {output_path}")

if __name__ == "__main__":
    train()
