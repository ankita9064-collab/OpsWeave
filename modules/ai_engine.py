import json
import os
import urllib.request
import urllib.error

def ask_opsweave_ai(question: str, summary: dict, incidents: list[dict]) -> str:
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        return (
            "Real-time AI is ready, but GEMINI_API_KEY is not set yet. "
            "In your Codespace terminal, run: export GEMINI_API_KEY='your_key_here' "
            "and restart app.py."
        )

    context = (
        f"Current OpsWeave AI Telemetry:\n"
        f"- System Health: {summary['system_health']}%\n"
        f"- Open Incidents: {summary['open_incidents']}\n"
        f"- Avg Resolution Time: {summary['avg_resolution_min']} min\n"
        f"- Prediction Risk: {summary['prediction_risk']}%\n"
        f"- Categories: {json.dumps(summary['category_counts'])}\n"
        f"- Recent Incidents: {json.dumps(incidents[:5])}\n\n"
        "You are OpsWeave AI, an IT operations assistant. Answer concisely and ground "
        "your advice in the telemetry above. Do not claim unverified root causes."
    )

    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}"
    payload = {
        "system_instruction": {"parts": [{"text": context}]},
        "contents": [{"parts": [{"text": question}]}],
    }

    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            return data["candidates"][0]["content"]["parts"][0]["text"]
    except urllib.error.HTTPError as e:
        return f"AI API Error ({e.code}): Check your GEMINI_API_KEY and quota."
    except Exception as e:
        return f"Could not reach Gemini API: {e}"
