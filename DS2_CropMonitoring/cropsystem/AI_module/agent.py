def get_recommendation(data_point: dict, confidence: float) -> dict:
    """
    Applique les règles métier pour générer une recommandation et une explication.
    Les règles sont basées sur les données brutes et la confiance du modèle ML.
    """
    action = "Monitor closely."
    explanation = f"Anomaly detected. Model confidence: {confidence:.2f}."
    severity = 'Low'
    moisture = data_point.get('moisture', 0.0)
    temperature = data_point.get('temperature', 0.0)
    if moisture < 40.0 and confidence > 0.8:
        action = "CHECK IRRIGATION SYSTEM IMMEDIATELY. Increase water supply."
        explanation = f"CRITICAL. Soil moisture ({moisture}%) is well below the seuil critique. Potential leak or pump failure."
        severity = 'High'

    elif temperature > 32.0 and confidence > 0.6:
        action = "Implement heat stress mitigation (increase shade or irrigation frequency)."
        explanation = f"HIGH TEMP. Sustained temperature ({temperature}°C). Risk of heat stress."
        severity = 'Medium'
        
    elif confidence < 0.6:
        action = "Monitor closely; verify reading with manual inspection."
        explanation = f"Anomaly detected, but model confidence is low. May be a sensor spike or noise."
        severity = 'Low'

    return {
        'recommended_action': action,
        'explanation_text': explanation,
        'severity': severity
    }