import joblib
import numpy as np
import os

MODEL_PATH = os.path.join(os.path.dirname(__file__), "../model/saved_model.joblib")

class ModelHandler:
    def __init__(self):
        self.model = None
        self.load_model()

    def load_model(self):
        if os.path.exists(MODEL_PATH):
            try:
                self.model = joblib.load(MODEL_PATH)
                print("Model loaded successfully.")
            except Exception as e:
                print(f"Error loading model: {e}")
        else:
            print("Model file not found. Using fallback logic.")

    def predict_horizons(self, current_co2):
        # Default confidence interval width (heuristic)
        margin_10 = 5.0
        margin_30 = 10.0
        margin_60 = 20.0

        if self.model:
            try:
                # Model predicts 30 min ahead
                pred_30 = self.model.predict([[current_co2]])[0]
                
                # Interpolate/Extrapolate for 10 and 60 min
                delta = pred_30 - current_co2
                pred_10 = current_co2 + (delta * 0.33)
                pred_60 = current_co2 + (delta * 2.0)
                
                return {
                    "min_10": {"val": pred_10, "low": pred_10 - margin_10, "high": pred_10 + margin_10},
                    "min_30": {"val": pred_30, "low": pred_30 - margin_30, "high": pred_30 + margin_30},
                    "min_60": {"val": pred_60, "low": pred_60 - margin_60, "high": pred_60 + margin_60}
                }
            except:
                pass # Fall through

        # Fallback
        return {
            "min_10": {"val": current_co2 * 1.01, "low": current_co2 - 5, "high": current_co2 + 10},
            "min_30": {"val": current_co2 * 1.02, "low": current_co2 - 10, "high": current_co2 + 20},
            "min_60": {"val": current_co2 * 1.05, "low": current_co2 - 20, "high": current_co2 + 40}
        }

model_handler = ModelHandler()
