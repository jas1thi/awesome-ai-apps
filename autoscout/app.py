"""
AutoScout Web Dashboard - Beautiful intelligence visualization.
Inspired by sdan's polished web apps (GeoVLM, WikWok, etc.)
"""
import json
import threading
from flask import Flask, render_template, jsonify, request
from pathlib import Path

from config import (
    TEMPLATES_DIR, STATIC_DIR, DATA_DIR, REPORTS_DIR,
    PROGRAM_FILE, USER_PROFILE, SCORING_WEIGHTS,
)
from engine import ResearchEngine

app = Flask(
    __name__,
    template_folder=str(TEMPLATES_DIR),
    static_folder=str(STATIC_DIR),
)

engine = ResearchEngine()


@app.route("/")
def dashboard():
    return render_template("dashboard.html")


@app.route("/api/dashboard")
def api_dashboard():
    """Get all dashboard data."""
    return jsonify(engine.get_dashboard_data())


@app.route("/api/run-cycle", methods=["POST"])
def api_run_cycle():
    """Trigger a manual research cycle."""
    metrics = engine.run_cycle()
    return jsonify({"status": "ok", "metrics": metrics})


@app.route("/api/signals")
def api_signals():
    """Get raw signals."""
    signal_type = request.args.get("type")
    if signal_type:
        signals = engine.collector.get_by_type(signal_type)
    else:
        signals = engine.collector.signals
    return jsonify([s.to_dict() for s in signals[-100:]])


@app.route("/api/results")
def api_results():
    """Get scored results."""
    signal_type = request.args.get("type")
    limit = int(request.args.get("limit", 50))
    results = engine.scorer.get_top_results(signal_type, limit)
    return jsonify([r.to_dict() for r in results])


@app.route("/api/reports")
def api_reports():
    """Get all reports."""
    return jsonify(engine.reporter.get_all_reports()[:20])


@app.route("/api/metrics")
def api_metrics():
    """Get engine metrics."""
    return jsonify(engine.metrics[-100:])


@app.route("/api/program", methods=["GET", "POST"])
def api_program():
    """Get or update research directive."""
    if request.method == "POST":
        content = request.json.get("content", "")
        PROGRAM_FILE.write_text(content)
        return jsonify({"status": "ok"})
    return jsonify({"content": engine.read_program()})


@app.route("/api/profile")
def api_profile():
    """Get user profile."""
    return jsonify(USER_PROFILE)


@app.route("/api/config")
def api_config():
    """Get scoring configuration."""
    return jsonify(SCORING_WEIGHTS)


@app.route("/api/companies")
def api_companies():
    """Get company profiles."""
    return jsonify([p.to_dict() for p in engine.company_intel.get_top_companies(30)])


@app.route("/api/trends")
def api_trends():
    """Get trend analysis data."""
    return jsonify(engine.trend_tracker.get_dashboard_data())


@app.route("/reports")
def reports_page():
    return render_template("reports.html")


@app.route("/program")
def program_page():
    return render_template("program.html")


if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("  AutoScout - Autonomous Research Intelligence Platform")
    print("  Inspired by Karpathy's autoresearch & sdan.io")
    print("=" * 60)
    print(f"\n  Dashboard: http://localhost:5050")
    print(f"  API:       http://localhost:5050/api/dashboard")
    print(f"  Program:   http://localhost:5050/program")
    print(f"\n  Press Ctrl+C to stop\n")

    app.run(host="0.0.0.0", port=5050, debug=True)
