# AI_module/services.py

import joblib
import os
import numpy as np
from django.conf import settings
from .agent import get_recommendation 


ASSETS_DIR = os.path.join(settings.BASE_DIR, 'AI_module', 'assets')
MODEL_PATH = os.path.join(ASSETS_DIR, 'model.pkl')
SCALER_PATH = os.path.join(ASSETS_DIR, 'scaler.pkl')

MODEL = None
SCALER = None

def load_ai_models():
    """Charge les modèles ML et le scaler au démarrage de l'application."""
    global MODEL, SCALER
    try:
        SCALER = joblib.load(SCALER_PATH)
        MODEL = joblib.load(MODEL_PATH)
    except FileNotFoundError as e:
        print(f"ERROR: Assets manquants : {e}. Assurez-vous que model.pkl et scaler.pkl sont dans AI_module/assets/")
        raise EnvironmentError("Impossible de démarrer sans les modèles AI.")
    except Exception as e:
        print(f"ERROR: Erreur de chargement des modèles: {e}")
        raise


def process_sensor_reading(data_point: dict) -> dict:
    """
    Exécute le pipeline ML (Prétraitement -> Prédiction) et appelle l'Agent si une anomalie est trouvée.
    Cette fonction sera appelée par la vue POST du Backend.
    """
    if MODEL is None or SCALER is None:
        return {'is_anomaly': False, 'model_confidence': 0.0, 'recommended_action': "System Error", 'explanation_text': "AI Model not loaded."}

    
    try:
        features = np.array([[
            data_point['moisture'], 
            data_point['temperature'], 
            data_point['humidity']
        ]])
    except KeyError:
        return {'is_anomaly': False, 'model_confidence': 0.0, 'recommended_action': "Data Error", 'explanation_text': "Missing required sensor data (moisture, temperature, humidity)."}

    
    scaled_features = SCALER.transform(features)

    prediction = MODEL.predict(scaled_features)[0]
    is_anomaly = (prediction == -1)

    confidence = 0.85 if is_anomaly else 1.0

    result = {
        'is_anomaly': is_anomaly,
        'model_confidence': confidence,
    }

    if is_anomaly:

        recommendation_data = get_recommendation(data_point, confidence)
        result.update(recommendation_data)

    return result