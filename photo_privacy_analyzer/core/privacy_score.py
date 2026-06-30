def compute_privacy_score(data):
    score = 0
    reason_keys = []

    if data.get("has_gps"):
        score += 40
        reason_keys.append("reason_gps")

    if data.get("camera_model") not in (None, "—"):
        score += 20
        reason_keys.append("reason_device")

    if data.get("software") not in (None, "—"):
        score += 15
        reason_keys.append("reason_software")

    score = max(0, min(score, 100))

    if score >= 60:
        status = "HIGH"
    elif score >= 30:
        status = "MEDIUM"
    else:
        status = "SAFE"

    return {"score": score, "status": status, "reason_keys": reason_keys}
