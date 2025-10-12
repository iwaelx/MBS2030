import math

def mean_rr_from_hr(hr: float) -> float:
    return 60000.0 / hr if hr and hr > 0 else float("nan")

def nhrv_from_rmssd_rr(rmssd_ms: float, mean_rr_ms: float) -> float:
    if rmssd_ms and mean_rr_ms and rmssd_ms > 0 and mean_rr_ms > 0:
        return rmssd_ms / math.sqrt(mean_rr_ms)
    return float("nan")

def phys_age_from_nhrv(nhrv: float, A: float = 39.9, B: float = -52.24, min_age: float = 18, max_age: float = 90) -> float:
    if not nhrv or nhrv <= 0:
        return float("nan")
    raw = A + B * math.log(nhrv)
    return max(min_age, min(max_age, raw))

def bmi_from_kg_cm(weight_kg: float, height_cm: float) -> float:
    if not weight_kg or not height_cm or weight_kg <= 0 or height_cm <= 0:
        return float("nan")
    h_m = height_cm / 100.0
    return weight_kg / (h_m * h_m)