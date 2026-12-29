import csv
from pathlib import Path
from collections import Counter

REQUIRED_COLUMNS = [
    "incident_id", "timestamp", "service", "category",
    "severity", "status", "resolution_min", "description"
]

def load_incidents(csv_path: str = "data/synthetic/sample_incidents.csv") -> list[dict]:
    path = Path(csv_path)
    if not path.exists():
        raise FileNotFoundError(f"Dataset not found at {csv_path}")
    with path.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        missing = [col for col in REQUIRED_COLUMNS if col not in (reader.fieldnames or [])]
        if missing:
            raise ValueError(f"Missing required columns: {missing}")
        rows = list(reader)
    for r in rows:
        r["resolution_min"] = float(r["resolution_min"])
    return rows

def get_dashboard_summary(rows: list[dict]) -> dict:
    total = len(rows)
    open_rows = [r for r in rows if r["status"] == "Open"]
    open_count = len(open_rows)
    avg_res = round(sum(r["resolution_min"] for r in rows) / total, 1) if total > 0 else 0
    health_score = round(max(0.0, 100.0 - (open_count * 1.3)), 1)
    risk_score = min(100, open_count * 4)
    category_counts = dict(Counter(r["category"] for r in rows))
    recent = sorted(rows, key=lambda r: r["timestamp"], reverse=True)[:5]
    return {
        "system_health": health_score,
        "open_incidents": open_count,
        "avg_resolution_min": avg_res,
        "prediction_risk": risk_score,
        "total_incidents": total,
        "category_counts": category_counts,
        "recent_incidents": recent,
    }
