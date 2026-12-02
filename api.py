"""
api.py - the Flask API for the React frontend (frontend/).

Run it with:  python api.py           (listens on 127.0.0.1:5000)
The React dev server (npm run dev) proxies /api here, so no CORS setup is
needed in the browser.

Deployed (Render / Railway / any PaaS): the platform sets PORT and runs the
app with gunicorn (see render.yaml). Bind address and the list of browser
origins allowed to call this API come from the environment:
  PORT           port to listen on when started with `python api.py`
  CORS_ORIGINS   comma-separated origins of the deployed frontend, e.g.
                 https://drishti.vercel.app  (default: "*" — this API only
                 serves model predictions, it has no login and no cookies).
                 A wildcard host is allowed too: https://*.vercel.app

Endpoints
  GET  /                           service is up (also the deploy health check)
  GET  /api/health                 is the model loaded?
  GET  /api/meta                   education / specialization / interest / skills / roles
  POST /api/parse                  resume file (multipart "file") -> detected profile
  POST /api/evaluate               Tab 1 readiness score + diagnostics
  POST /api/discover               Tab 2 KNN recommendations
  GET  /api/esco?q=                Tab 3 occupation search
  GET  /api/esco/<name>            Tab 3 one occupation
  GET  /api/metrics                Tab 4 benchmarks and feature importances
"""

import os
import re

from flask import Flask, request, jsonify
from flask_cors import CORS

import core

app = Flask(__name__)

# Local development goes through the Vite proxy (same origin), so the only
# origins that ever need CORS are the dev server and, once deployed, the
# static host that serves frontend/dist.
_dev_origins = [r"http://localhost:[0-9]+", r"http://127.0.0.1:[0-9]+"]


def _origin_patterns(raw):
    """Turn CORS_ORIGINS entries into patterns flask-cors can actually match.

    flask-cors treats every entry as a *regular expression*: a plain wildcard
    host such as https://*.vercel.app is read as "http:/ then zero or more /"
    and matches nothing at all, so the browser gets no CORS header and the
    frontend silently fails. Entries containing * are rewritten into a real
    regex; exact https:// URLs (the normal case) are passed through unchanged.
    """
    patterns = []
    for origin in raw:
        if "*" in origin:
            patterns.append("^" + re.escape(origin).replace(r"\*", "[a-z0-9.-]+") + "$")
        else:
            patterns.append(origin)
    return patterns


_allowed = [o.strip() for o in os.environ.get("CORS_ORIGINS", "").split(",") if o.strip()]
CORS(app, origins=_origin_patterns(_allowed) or _dev_origins + ["*"])


@app.get("/")
def index():
    return jsonify({"service": "Drishti API", "endpoints": "/api/health, /api/meta, /api/evaluate, /api/discover, /api/metrics"})


@app.get("/api/health")
def health():
    try:
        core.load_artifacts()
        return jsonify({"status": "ok"})
    except Exception as exc:
        return jsonify({"status": "error", "error": str(exc)}), 500


@app.get("/api/meta")
def meta():
    opts = core.options()
    return jsonify({
        "education_options": opts["education"],
        "specialization_options": opts["specialization"],
        "interest_options": opts["interest"],
        "known_skills": opts["skills"],
        "available_roles": opts["roles"],
        "engine_specifications": [
            {"key": "Instance Matching", "val": "K-Nearest Neighbors"},
            {"key": "Readiness Calibration", "val": "Logistic Regression"},
            {"key": "Skill Benchmarks", "val": "Random Forest Ensemble"},
            {"key": "Taxonomy Standard", "val": "European Commission ESCO"},
        ],
    })


@app.post("/api/parse")
def parse():
    upload = request.files.get("file")
    if upload is None or not upload.filename:
        return jsonify({"error": "No file received."}), 400
    if not upload.filename.lower().endswith((".pdf", ".txt")):
        return jsonify({"error": "Only PDF and TXT files are accepted."}), 400

    try:
        text = core.extract_text_from_upload(upload.filename, upload.read())
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400
    if not text:
        return jsonify({"error": "No text could be read from that file."}), 400

    d_edu, d_spec, d_int, d_skills = core.parse_resume_content(text)
    return jsonify({
        "education": d_edu,
        "specialization": d_spec,
        "interest": d_int,
        "skills": d_skills,
        "message": f"Resume parsed: {len(d_skills)} skills & {d_edu or 'degree'} detected.",
    })


def _profile(payload):
    return (
        payload.get("education") or "",
        payload.get("specialization") or "",
        payload.get("interest") or "",
        list(payload.get("skills") or []),
    )


@app.post("/api/evaluate")
def evaluate():
    payload = request.get_json(silent=True) or {}
    role = payload.get("target_role")
    if role not in core.options()["roles"]:
        return jsonify({"error": "Unknown target role."}), 400
    education, specialization, interest, skills = _profile(payload)
    return jsonify(core.evaluate(education, specialization, interest, skills, role))


@app.post("/api/discover")
def discover():
    payload = request.get_json(silent=True) or {}
    education, specialization, interest, skills = _profile(payload)
    return jsonify(core.discover(education, specialization, interest, skills))


@app.get("/api/esco")
def esco():
    return jsonify(core.esco_search(request.args.get("q", "")))


@app.get("/api/esco/<path:name>")
def esco_one(name):
    detail = core.esco_detail(name)
    if not detail.get("essential_skills") and detail.get("description") == "N/A":
        return jsonify({"error": "Occupation not found."}), 404
    return jsonify(detail)


@app.get("/api/metrics")
def metrics():
    data = core.metrics()
    if data is None:
        return jsonify({"error": "evaluation_metrics.json is missing."}), 404
    return jsonify(data)


if __name__ == "__main__":
    # On a PaaS the platform injects PORT; locally this stays 127.0.0.1:5000.
    hosted = "PORT" in os.environ
    host = "0.0.0.0" if hosted else "127.0.0.1"
    port = int(os.environ.get("PORT", 5000))
    print(f"Drishti API -> http://{host}:{port}")
    app.run(host=host, port=port, debug=False)
