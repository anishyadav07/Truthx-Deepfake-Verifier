import random

def analyze_image(image_path):
    score = random.uniform(0.3, 0.9)

    if score > 0.7:
        result = "Likely AI-Generated Image"
        risk = "High"
    elif score > 0.5:
        result = "Possibly Manipulated"
        risk = "Medium"
    else:
        result = "Likely Authentic Image"
        risk = "Low"

    return {
        "score": round(score * 100, 2),
        "result": result,
        "risk": risk
    }
