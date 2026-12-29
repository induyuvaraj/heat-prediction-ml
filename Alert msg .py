def get_alert(prediction, vulnerability):
    if vulnerability > 0.7:
        return "Severe heat alert", "High Risk"
    if vulnerability > 0.4:
        return "Moderate heat warning", "Moderate Risk"
    return "Conditions appear normal", "Low Risk"