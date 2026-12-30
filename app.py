import os
from functools import wraps
from flask import Flask, render_template, jsonify, request, session, redirect, url_for
from modules.auth import register_user, verify_user
from modules.data_processor import load_incidents, get_dashboard_summary
from modules.ai_engine import ask_opsweave_ai

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "opsweave-dev-secret-change-in-prod")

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

@app.route("/api/ai-chat", methods=["POST"])
def api_ai_chat():
    payload = request.get_json(silent=True) or {}
    question = (payload.get("message") or "").strip()
    if not question:
        return jsonify({"reply": "Please enter a question about your incidents or services."}), 400
    rows = load_incidents()
    summary = get_dashboard_summary(rows)
    reply = ask_opsweave_ai(question, summary, rows)
    return jsonify({"reply": reply})


@app.route("/login", methods=["GET", "POST"])
def login():
    if session.get("user"):
        return redirect(url_for("dashboard"))
    error = None
    message = request.args.get("msg")
    if request.method == "POST":
        user = verify_user(request.form.get("email", ""), request.form.get("password", ""))
        if user:
            session["user"] = user
            return redirect(url_for("dashboard"))
        error = "Invalid email or password."
    return render_template("login.html", error=error, message=message, **_ctx("login"))

@app.route("/signup", methods=["GET", "POST"])
def signup():
    if session.get("user"):
        return redirect(url_for("dashboard"))
    error = None
    success = None
    if request.method == "POST":
        ok, msg = register_user(request.form.get("name", ""), request.form.get("email", ""), request.form.get("password", ""))
        if ok:
            success = msg
        else:
            error = msg
    return render_template("signup.html", error=error, success=success, **_ctx("signup"))

@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect(url_for("login", msg="You have been signed out."))

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
