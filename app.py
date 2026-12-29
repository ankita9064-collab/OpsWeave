from flask import Flask, render_template, jsonify
from modules.data_processor import load_incidents, get_dashboard_summary

app = Flask(__name__)

def _ctx(active_page):
    incidents = load_incidents()
    summary = get_dashboard_summary(incidents)
    return {"summary": summary, "incidents": incidents, "active_page": active_page}

@app.route("/")
@app.route("/dashboard")
def dashboard():
    return render_template("dashboard.html", **_ctx("dashboard"))

@app.route("/incidents")
def incidents():
    return render_template("incidents.html", **_ctx("incidents"))

@app.route("/anomalies")
def anomalies():
    return render_template("anomalies.html", **_ctx("anomalies"))

@app.route("/predictions")
def predictions():
    return render_template("predictions.html", **_ctx("predictions"))

@app.route("/graph")
def graph():
    return render_template("graph.html", **_ctx("graph"))

@app.route("/explainability")
def explainability():
    return render_template("explainability.html", **_ctx("explainability"))

@app.route("/reports")
def reports():
    return render_template("reports.html", **_ctx("reports"))

@app.route("/settings")
def settings():
    return render_template("settings.html", **_ctx("settings"))

@app.route("/api/summary")
def api_summary():
    incidents_data = load_incidents()
    return jsonify(get_dashboard_summary(incidents_data))

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
