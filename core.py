"""
core.py - all Drishti model logic, with no UI in it.

The maths, thresholds and message strings are the ones from app.py, moved here so
that the Streamlit page and the Flask API (api.py) use the same code.
Nothing in this file imports streamlit.
"""

import os
import re
import json
import io

import joblib
import numpy as np
import pandas as pd
from pypdf import PdfReader

MODEL_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "model")
DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")

CATEGORICAL_COLUMNS = ["Education_Level", "Specialization", "Interests"]

_artifacts = None


def load_artifacts():
    """Load the pickled models once per process (same set as app.py)."""
    global _artifacts
    if _artifacts is not None:
        return _artifacts

    final_knn = joblib.load(os.path.join(MODEL_DIR, "final_knn.pkl"))
    encoder = joblib.load(os.path.join(MODEL_DIR, "encoder.pkl"))
    skill_encoder = joblib.load(os.path.join(MODEL_DIR, "skill_encoder.pkl"))
    feature_columns = joblib.load(os.path.join(MODEL_DIR, "feature_columns.pkl"))

    rf_model = None
    lr_model = None
    role_skill_importance = {}
    esco_matrix = {}

    rf_path = os.path.join(MODEL_DIR, "rf_model.pkl")
    lr_path = os.path.join(MODEL_DIR, "lr_model.pkl")
    imp_path = os.path.join(MODEL_DIR, "role_skill_importance.json")
    esco_path = os.path.join(DATA_DIR, "esco_role_skill_matrix.json")

    if os.path.exists(rf_path):
        rf_model = joblib.load(rf_path)
    if os.path.exists(lr_path):
        lr_model = joblib.load(lr_path)
    if os.path.exists(imp_path):
        with open(imp_path, "r", encoding="utf-8") as f:
            role_skill_importance = json.load(f)
    if os.path.exists(esco_path):
        with open(esco_path, "r", encoding="utf-8") as f:
            esco_matrix = json.load(f)

    _artifacts = {
        "final_knn": final_knn,
        "encoder": encoder,
        "skill_encoder": skill_encoder,
        "feature_columns": feature_columns,
        "rf_model": rf_model,
        "lr_model": lr_model,
        "role_skill_importance": role_skill_importance,
        "esco_matrix": esco_matrix,
    }
    return _artifacts


def get_role_full_profiles():
    prof_path = os.path.join(MODEL_DIR, "role_full_profiles.json")
    ranks_path = os.path.join(MODEL_DIR, "education_ranks.json")
    profiles = {}
    ranks = {}
    if os.path.exists(prof_path):
        with open(prof_path, "r", encoding="utf-8") as f:
            profiles = json.load(f)
    if os.path.exists(ranks_path):
        with open(ranks_path, "r", encoding="utf-8") as f:
            ranks = json.load(f)
    return profiles, ranks


def load_evaluation_metrics():
    met_path = os.path.join(MODEL_DIR, "evaluation_metrics.json")
    if os.path.exists(met_path):
        with open(met_path, "r", encoding="utf-8") as f:
            return json.load(f)
    return None


def options():
    a = load_artifacts()
    encoder = a["encoder"]
    return {
        "education": list(encoder.categories_[0]),
        "specialization": list(encoder.categories_[1]),
        "interest": list(encoder.categories_[2]),
        "skills": sorted(list(a["skill_encoder"].classes_)),
        "roles": sorted(list(a["final_knn"].classes_)),
    }


def prepare_student_input(education, specialization, interest, skills):
    a = load_artifacts()
    categorical_input = pd.DataFrame({
        "Education_Level": [education],
        "Specialization": [specialization],
        "Interests": [interest]
    })
    categorical_encoded = a["encoder"].transform(categorical_input)
    categorical_df = pd.DataFrame(
        categorical_encoded,
        columns=a["encoder"].get_feature_names_out(CATEGORICAL_COLUMNS)
    )

    skills_encoded = a["skill_encoder"].transform([skills])
    skills_df = pd.DataFrame(
        skills_encoded,
        columns=[f"Skill_{skill}" for skill in a["skill_encoder"].classes_]
    )

    student_encoded = pd.concat([categorical_df, skills_df], axis=1)
    student_encoded = student_encoded.reindex(columns=a["feature_columns"], fill_value=0)
    return student_encoded


def get_top3_recommendations(model, student_input):
    probabilities = model.predict_proba(student_input)[0]
    top3_indices = np.argsort(probabilities)[-3:][::-1]
    careers = model.classes_[top3_indices]
    scores = probabilities[top3_indices]
    return list(zip(careers, scores))


def extract_text_from_upload(filename, raw_bytes):
    """Same behaviour as extract_text_from_file in app.py, but from bytes."""
    text = ""
    try:
        if filename.endswith(".pdf"):
            pdf = PdfReader(io.BytesIO(raw_bytes))
            for page in pdf.pages:
                extracted = page.extract_text()
                if extracted:
                    text += extracted + "\n"
        else:
            text = raw_bytes.decode("utf-8", errors="ignore")
    except Exception as exc:
        raise ValueError(f"Error reading file: {exc}")
    return text


def parse_resume_content(text):
    edu_opts = options()["education"]
    spec_opts = options()["specialization"]
    int_opts = options()["interest"]
    known_skills = options()["skills"]

    text_lower = text.lower()
    detected_edu = None
    edu_priority = ["phd", "m.tech", "mca", "mba", "m.sc", "m.com", "b.tech", "bca",
                    "b.sc", "bba", "b.com", "ba", "diploma", "12th", "10th"]
    for edu in edu_priority:
        pattern = r'\b' + re.escape(edu) + r'\b'
        if re.search(pattern, text_lower):
            for opt in edu_opts:
                if opt.lower() == edu:
                    detected_edu = opt
                    break
            if detected_edu:
                break

    detected_spec = None
    for spec in spec_opts:
        spec_words = spec.lower().split()
        if all(re.search(r'\b' + re.escape(w) + r'\b', text_lower) for w in spec_words):
            detected_spec = spec
            break

    detected_skills = []
    for skill in known_skills:
        skill_clean = skill.lower()
        if re.search(r'\b' + re.escape(skill_clean) + r'\b', text_lower):
            detected_skills.append(skill)

    detected_interest = None
    for interest in int_opts:
        if re.search(r'\b' + re.escape(interest.lower()) + r'\b', text_lower):
            detected_interest = interest
            break

    return detected_edu, detected_spec, detected_interest, detected_skills


def evaluate(user_education, user_specialization, user_interest, user_skills, target_role):
    """Tab 1. Same thresholds and same wording as the Streamlit page."""
    a = load_artifacts()
    known_skills = options()["skills"]

    if not user_skills:
        return {"warning": "Please select or upload at least one skill to compute your readiness profile."}

    student_input = prepare_student_input(user_education, user_specialization, user_interest, user_skills)

    target_class_idx = list(a["final_knn"].classes_).index(target_role)
    if a["lr_model"] is not None:
        lr_probs = a["lr_model"].predict_proba(student_input)[0]
        model_fit_score = lr_probs[target_class_idx]
    else:
        knn_probs = a["final_knn"].predict_proba(student_input)[0]
        model_fit_score = knn_probs[target_class_idx]

    role_profiles, edu_ranks = get_role_full_profiles()
    target_profile = role_profiles.get(target_role, {})
    benchmark_skills = target_profile.get("benchmark_skills", a["role_skill_importance"].get(target_role, []))
    if not benchmark_skills:
        benchmark_skills = known_skills[:8]

    required_edus = target_profile.get("required_education", [])
    typical_specs = target_profile.get("typical_specializations", [])
    min_rank = target_profile.get("min_edu_rank", 4)
    user_rank = edu_ranks.get(user_education, 3)

    is_below_bachelors = user_rank < 4
    edu_gap = user_rank < min_rank

    if is_below_bachelors:
        spec_match = False
        spec_doubt = True
    else:
        spec_match = user_specialization in typical_specs
        spec_doubt = False

    if user_education in required_edus:
        edu_factor = 1.0
    elif user_rank >= min_rank:
        edu_factor = 0.8
    elif user_rank == min_rank - 1:
        edu_factor = 0.5
    else:
        edu_factor = 0.15

    user_skill_set = set(user_skills)
    benchmark_set = set(benchmark_skills)
    matched_skills = list(user_skill_set.intersection(benchmark_set))
    missing_skills = [s for s in benchmark_skills if s not in user_skill_set]

    skill_overlap_ratio = len(matched_skills) / max(len(benchmark_skills), 1)
    raw_fit = (0.50 * skill_overlap_ratio + 0.25 * model_fit_score + 0.25 * edu_factor) * 100

    if edu_gap:
        raw_fit = min(raw_fit, 30.0 if not matched_skills else 45.0)

    final_fit_pct = round(max(min(raw_fit, 98.0), 3.0), 1)

    if final_fit_pct >= 75:
        verdict = {"kind": "success",
                   "text": "🟢 **High Match:** Profile strongly aligns with benchmark standards for this role."}
    elif final_fit_pct >= 45:
        verdict = {"kind": "warning",
                   "text": "🟡 **Moderate Match:** Core foundation is present; critical tool proficiencies are still needed."}
    else:
        verdict = {"kind": "error",
                   "text": "🔴 **Low Match:** Significant divergence in formal academic requirements or technical competencies."}

    diagnostics = None
    if edu_gap or not spec_match or spec_doubt:
        if edu_gap:
            degree = {"kind": "error",
                      "text": f"**Degree Upgrade Required:**\n\nCurrent: **{user_education}** | Industry Minimum: **{', '.join(required_edus)}**"}
        else:
            degree = {"kind": "success", "text": "Degree level satisfies the minimum role requirement."}

        if spec_doubt:
            spec = {"kind": "warning",
                    "text": f"**Pre-College Major:**\n\n**{user_specialization}** under **{user_education}** does not fulfill the undergraduate degree requirement (**{', '.join(typical_specs) if typical_specs else 'Engineering / Computing'}**)."}
        elif not spec_match and typical_specs:
            spec = {"kind": "info",
                    "text": f"**Specialization Alignment:**\n\nCurrent: **{user_specialization}** | Common Majors: **{', '.join(typical_specs)}**"}
        else:
            spec = {"kind": "success", "text": "Specialization is aligned with industry benchmarks."}

        diagnostics = {"degree": degree, "specialization": spec}

    has_severe_academic_gap = edu_gap and spec_doubt
    prerequisite_notice = None
    if has_severe_academic_gap:
        prerequisite_notice = {
            "kind": "info",
            "text": ("🛑 **Prerequisite Notice:** Because your current qualification level is pre-collegiate, "
                     f"you must first complete an accredited undergraduate program (such as {', '.join(required_edus)}) "
                     "before technical gap analysis can be evaluated.")
        }

    upskilling = None
    if missing_skills and not has_severe_academic_gap:
        p1 = missing_skills[:2]
        p2 = missing_skills[2:4] if len(missing_skills) > 2 else []
        phases = [{"label": "Phase 1 (Months 1–2)",
                   "text": f"Focus on hands-on project implementation covering: **{', '.join(p1)}**."}]
        if p2:
            phases.append({"label": "Phase 2 (Months 3–4)",
                           "text": f"Build production-ready workflows with: **{', '.join(p2)}**."})
        upskilling = phases

    # Top 3 roles the profile fits best, per the KNN classifier — reported for every
    # evaluation, including targets blocked by an academic prerequisite.
    fallback_recs = get_top3_recommendations(a["final_knn"], student_input)
    ranks = ["Primary Match", "Secondary Match", "Tertiary Match"]
    alternatives = [{"label": ranks[i], "role": role, "match": round(float(score) * 100, 1)}
                    for i, (role, score) in enumerate(fallback_recs)]

    return {
        "score": final_fit_pct,
        "verdict": verdict,
        "target_role": target_role,
        "diagnostics": diagnostics,
        "prerequisite_notice": prerequisite_notice,
        "skills": {
            "matched": matched_skills,
            "missing": missing_skills,
            "other": [s for s in user_skills if s not in benchmark_set],
            "benchmark": list(benchmark_skills),
            "overlap_pct": round(skill_overlap_ratio * 100, 1),
        },
        "upskilling": upskilling,
        "alternatives": alternatives,
        "breakdown": {
            "skill_overlap_pct": round(skill_overlap_ratio * 100, 1),
            "model_fit_pct": round(float(model_fit_score) * 100, 1),
            "degree_factor_pct": round(float(edu_factor) * 100, 1),
            "weights": {"skills": 50, "model": 25, "degree": 25},
        },
    }


def discover(education, specialization, interest, skills):
    """Tab 2."""
    a = load_artifacts()
    if not skills:
        return {"warning": "Please select at least one skill."}
    s_input = prepare_student_input(education, specialization, interest, skills)
    recs = get_top3_recommendations(a["final_knn"], s_input)
    ranks = ["Top Recommendation", "Runner-Up Match", "Alternative Match"]
    return {
        "recommendations": [{"label": ranks[i], "role": role, "match": round(float(score) * 100, 1)}
                            for i, (role, score) in enumerate(recs)]
    }


def esco_search(query, limit=60):
    """Tab 3 list."""
    matrix = load_artifacts()["esco_matrix"]
    if not matrix:
        return {"indexed": False, "total": 0, "matches": 0, "options": []}
    q = (query or "").lower()
    filtered = [r for r in matrix.keys() if q in r.lower()]
    return {"indexed": True, "total": len(matrix), "matches": len(filtered),
            "options": filtered[:limit], "selected": filtered[0] if filtered else None}


def esco_detail(role_name):
    matrix = load_artifacts()["esco_matrix"]
    role_data = matrix.get(role_name, {})
    return {
        "role": role_name,
        "description": role_data.get("description", "N/A"),
        "essential_skills": role_data.get("essential_skills", [])[:14],
        "optional_skills": role_data.get("optional_skills", [])[:14],
    }


def metrics():
    """Tab 4."""
    data = load_evaluation_metrics()
    if not data:
        return None
    return {
        "headline": [
            {"label": "KNN Top-3 Coverage", "value": "67.33%",
             "note": "Baseline instance-based recommendation coverage."},
            {"label": "Logistic Regression Top-3", "value": "98.67%", "delta": "+31.34%",
             "note": "Calibrated probability ranking coverage."},
            {"label": "Random Forest Top-3", "value": "99.33%", "delta": "+32.00%",
             "note": "Ensemble decision tree top 3 coverage."},
        ],
        "benchmark_table": data["benchmark_table"],
        "top_features": data["top_features"],
        "test_size": data.get("test_size"),
        "total_classes": data.get("total_classes"),
    }
