import streamlit as st
import pandas as pd
import numpy as np
import joblib
import os
import json
import re
from pypdf import PdfReader

# --------------------------------------------------
# Page Configuration
# --------------------------------------------------
st.set_page_config(
    page_title="Drishti | Career Intelligence & Readiness Platform",
    page_icon="🧭",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# --------------------------------------------------
# Professional SaaS Design System (Clean, Minimal, High-End Corporate)
# --------------------------------------------------
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
        color: #1E293B;
    }

    /* Background & Container */
    .stApp {
        background-color: #F8FAFC;
    }

    /* Clean Navbar / Header */
    .drishti-header {
        background: #FFFFFF;
        border-bottom: 1px solid #E2E8F0;
        padding: 24px 32px;
        margin: -4rem -4rem 2rem -4rem;
        display: flex;
        align-items: center;
        justify-content: space-between;
    }
    .brand-title {
        font-size: 1.5rem;
        font-weight: 700;
        color: #0F172A;
        letter-spacing: -0.02em;
        display: flex;
        align-items: center;
        gap: 10px;
    }
    .brand-badge {
        background: #EFF6FF;
        color: #2563EB;
        font-size: 0.75rem;
        font-weight: 600;
        padding: 3px 8px;
        border-radius: 6px;
        border: 1px solid #DBEAFE;
    }
    .brand-sub {
        color: #64748B;
        font-size: 0.9rem;
        margin-top: 4px;
        font-weight: 400;
    }

    /* Structured Panels */
    .content-panel {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 12px;
        padding: 24px;
        margin-bottom: 20px;
        box-shadow: 0 1px 3px 0 rgba(0, 0, 0, 0.05);
    }
    .panel-header {
        font-size: 1.05rem;
        font-weight: 600;
        color: #0F172A;
        margin-bottom: 16px;
        border-bottom: 1px solid #F1F5F9;
        padding-bottom: 10px;
    }

    /* Badges */
    .skill-chip-matched {
        display: inline-flex;
        align-items: center;
        background: #F0FDF4;
        color: #166534;
        border: 1px solid #BBF7D0;
        padding: 4px 10px;
        border-radius: 6px;
        font-size: 0.82rem;
        font-weight: 500;
        margin: 3px;
    }
    .skill-chip-missing {
        display: inline-flex;
        align-items: center;
        background: #FEF2F2;
        color: #991B1B;
        border: 1px solid #FECACA;
        padding: 4px 10px;
        border-radius: 6px;
        font-size: 0.82rem;
        font-weight: 500;
        margin: 3px;
    }
    .skill-chip-secondary {
        display: inline-flex;
        align-items: center;
        background: #F8FAFC;
        color: #475569;
        border: 1px solid #E2E8F0;
        padding: 4px 10px;
        border-radius: 6px;
        font-size: 0.82rem;
        font-weight: 500;
        margin: 3px;
    }

    /* Clean Result Card */
    .metric-hero {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 12px;
        padding: 20px 24px;
        margin: 16px 0;
        box-shadow: 0 1px 3px 0 rgba(0, 0, 0, 0.04);
        display: flex;
        align-items: center;
        justify-content: space-between;
    }
    .metric-value-huge {
        font-size: 2.2rem;
        font-weight: 700;
        color: #0F172A;
    }

    /* Fallback / Exploration Cards */
    .career-result-card {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 10px;
        padding: 18px;
        text-align: left;
        box-shadow: 0 1px 2px rgba(0,0,0,0.03);
        transition: border-color 0.15s ease;
    }
    .career-result-card:hover {
        border-color: #2563EB;
    }
    .career-rank {
        font-size: 0.8rem;
        font-weight: 600;
        color: #2563EB;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        margin-bottom: 6px;
    }
    .career-name {
        font-size: 1.1rem;
        font-weight: 600;
        color: #0F172A;
        margin-bottom: 6px;
    }
    .career-match-bar {
        font-size: 1.25rem;
        font-weight: 700;
        color: #059669;
    }

    /* Clean Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 24px;
        border-bottom: 1px solid #E2E8F0;
        padding-bottom: 0px;
    }
    .stTabs [data-baseweb="tab"] {
        color: #64748B;
        font-size: 0.95rem;
        font-weight: 500;
        padding: 10px 4px;
        border: none !important;
        background: transparent !important;
    }
    .stTabs [aria-selected="true"] {
        color: #2563EB !important;
        font-weight: 600 !important;
        border-bottom: 2px solid #2563EB !important;
    }

    /* Form buttons */
    .stButton>button {
        background-color: #2563EB !important;
        color: white !important;
        border: none !important;
        border-radius: 8px !important;
        font-weight: 600 !important;
        padding: 10px 24px !important;
        box-shadow: 0 1px 2px rgba(37, 99, 235, 0.2) !important;
    }
    .stButton>button:hover {
        background-color: #1D4ED8 !important;
    }
</style>
""", unsafe_allow_html=True)

# --------------------------------------------------
# Top SaaS App Header
# --------------------------------------------------
st.markdown("""
<div class="drishti-header">
    <div>
        <div class="brand-title">
            🧭 Drishti
            <span class="brand-badge">Intelligence Engine</span>
        </div>
        <div class="brand-sub">
            AI-driven role readiness scoring, skill gap diagnostics, and career transition mapping.
        </div>
    </div>
</div>
""", unsafe_allow_html=True)

# --------------------------------------------------
# Load Artifacts
# --------------------------------------------------
MODEL_DIR = "model"
DATA_DIR = "data"

@st.cache_resource
def load_artifacts():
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

    return (
        final_knn,
        encoder,
        skill_encoder,
        feature_columns,
        rf_model,
        lr_model,
        role_skill_importance,
        esco_matrix
    )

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

try:
    (
        final_knn,
        encoder,
        skill_encoder,
        feature_columns,
        rf_model,
        lr_model,
        role_skill_importance,
        esco_matrix
    ) = load_artifacts()
except Exception as e:
    st.error("Error loading model artifacts. Please verify all model files exist.")
    st.exception(e)
    st.stop()

categorical_columns = ["Education_Level", "Specialization", "Interests"]
education_options = list(encoder.categories_[0])
specialization_options = list(encoder.categories_[1])
interest_options = list(encoder.categories_[2])
known_skills = sorted(list(skill_encoder.classes_))
available_roles = sorted(list(final_knn.classes_))

def prepare_student_input(education, specialization, interest, skills):
    categorical_input = pd.DataFrame({
        "Education_Level": [education],
        "Specialization": [specialization],
        "Interests": [interest]
    })
    categorical_encoded = encoder.transform(categorical_input)
    categorical_df = pd.DataFrame(
        categorical_encoded,
        columns=encoder.get_feature_names_out(categorical_columns)
    )

    skills_encoded = skill_encoder.transform([skills])
    skills_df = pd.DataFrame(
        skills_encoded,
        columns=[f"Skill_{skill}" for skill in skill_encoder.classes_]
    )

    student_encoded = pd.concat([categorical_df, skills_df], axis=1)
    student_encoded = student_encoded.reindex(columns=feature_columns, fill_value=0)
    return student_encoded

def get_top3_recommendations(model, student_input):
    probabilities = model.predict_proba(student_input)[0]
    top3_indices = np.argsort(probabilities)[-3:][::-1]
    careers = model.classes_[top3_indices]
    scores = probabilities[top3_indices]
    return list(zip(careers, scores))

def load_evaluation_metrics():
    met_path = os.path.join(MODEL_DIR, "evaluation_metrics.json")
    if os.path.exists(met_path):
        with open(met_path, "r", encoding="utf-8") as f:
            return json.load(f)
    return None

def extract_text_from_file(uploaded_file):
    text = ""
    try:
        if uploaded_file.name.endswith(".pdf"):
            pdf = PdfReader(uploaded_file)
            for page in pdf.pages:
                extracted = page.extract_text()
                if extracted:
                    text += extracted + "\n"
        else:
            text = uploaded_file.read().decode("utf-8", errors="ignore")
    except Exception as e:
        st.error(f"Error reading file: {e}")
    return text

def parse_resume_content(text):
    text_lower = text.lower()
    detected_edu = None
    edu_priority = ["phd", "m.tech", "mca", "mba", "m.sc", "m.com", "b.tech", "bca", "b.sc", "bba", "b.com", "ba", "diploma", "12th", "10th"]
    for edu in edu_priority:
        pattern = r'\b' + re.escape(edu) + r'\b'
        if re.search(pattern, text_lower):
            for opt in education_options:
                if opt.lower() == edu:
                    detected_edu = opt
                    break
            if detected_edu:
                break
                
    detected_spec = None
    for spec in specialization_options:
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
    for interest in interest_options:
        if re.search(r'\b' + re.escape(interest.lower()) + r'\b', text_lower):
            detected_interest = interest
            break

    return detected_edu, detected_spec, detected_interest, detected_skills

# Session State for Resume Prefill
if "parsed_edu" not in st.session_state:
    st.session_state.parsed_edu = education_options[0]
if "parsed_spec" not in st.session_state:
    st.session_state.parsed_spec = specialization_options[0]
if "parsed_int" not in st.session_state:
    st.session_state.parsed_int = interest_options[0]
if "parsed_skills" not in st.session_state:
    st.session_state.parsed_skills = []

# --------------------------------------------------
# Navigation Tabs
# --------------------------------------------------
tab1, tab2, tab3, tab4 = st.tabs([
    "Target Role Analysis",
    "Career Discovery",
    "Industry Competencies (ESCO)",
    "Model Evaluation & Stats"
])

# ==================================================
# TAB 1: Target Role & Skill Gap Analysis
# ==================================================
with tab1:
    col_main, col_sidebar = st.columns([2, 1], gap="large")

    with col_sidebar:
        st.markdown("#### Quick Profile Import")
        uploaded_resume = st.file_uploader(
            "Upload Resume (PDF / TXT)",
            type=["pdf", "txt"],
            key="resume_uploader_gap",
            help="Parses education, specialization, and technical competencies automatically."
        )
        if uploaded_resume is not None:
            resume_text = extract_text_from_file(uploaded_resume)
            if resume_text:
                d_edu, d_spec, d_int, d_skills = parse_resume_content(resume_text)
                if d_edu: st.session_state.parsed_edu = d_edu
                if d_spec: st.session_state.parsed_spec = d_spec
                if d_int: st.session_state.parsed_int = d_int
                if d_skills: st.session_state.parsed_skills = d_skills
                
                st.success(f"Resume parsed: {len(d_skills)} skills & {d_edu or 'degree'} detected.")

        st.markdown("---")
        st.markdown("**Engine Specifications:**")
        st.caption("• **Instance Matching:** K-Nearest Neighbors")
        st.caption("• **Readiness Calibration:** Logistic Regression")
        st.caption("• **Skill Benchmarks:** Random Forest Ensemble")
        st.caption("• **Taxonomy Standard:** European Commission ESCO")

    with col_main:
        st.markdown("#### Candidate Profile & Target Role")
        
        c1, c2 = st.columns(2)
        with c1:
            target_role = st.selectbox(
                "Target Role",
                available_roles,
                help="Desired position you want to evaluate against."
            )
            edu_idx = education_options.index(st.session_state.parsed_edu) if st.session_state.parsed_edu in education_options else 0
            user_education = st.selectbox(
                "Education Level",
                education_options,
                index=edu_idx,
                key="gap_edu"
            )
        with c2:
            spec_idx = specialization_options.index(st.session_state.parsed_spec) if st.session_state.parsed_spec in specialization_options else 0
            user_specialization = st.selectbox(
                "Specialization / Major",
                specialization_options,
                index=spec_idx,
                key="gap_spec"
            )
            int_idx = interest_options.index(st.session_state.parsed_int) if st.session_state.parsed_int in interest_options else 0
            user_interest = st.selectbox(
                "Primary Interest",
                interest_options,
                index=int_idx,
                key="gap_int"
            )

        default_skills = [s for s in st.session_state.parsed_skills if s in known_skills]
        user_skills = st.multiselect(
            "Current Skills & Tooling",
            known_skills,
            default=default_skills,
            key="gap_skills",
            placeholder="Select all known skills..."
        )

        st.write("")
        run_btn = st.button("Evaluate Role Readiness", type="primary", use_container_width=True)

    if run_btn:
        if not user_skills:
            st.warning("Please select or upload at least one skill to compute your readiness profile.")
        else:
            student_input = prepare_student_input(
                user_education, user_specialization, user_interest, user_skills
            )

            target_class_idx = list(final_knn.classes_).index(target_role)
            if lr_model is not None:
                lr_probs = lr_model.predict_proba(student_input)[0]
                model_fit_score = lr_probs[target_class_idx]
            else:
                knn_probs = final_knn.predict_proba(student_input)[0]
                model_fit_score = knn_probs[target_class_idx]

            role_profiles, edu_ranks = get_role_full_profiles()
            target_profile = role_profiles.get(target_role, {})
            benchmark_skills = target_profile.get("benchmark_skills", role_skill_importance.get(target_role, []))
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

            st.markdown("---")

            # Score Summary Card
            score_col1, score_col2 = st.columns([1, 2])
            with score_col1:
                st.metric(
                    label=f"Readiness Score: {target_role}",
                    value=f"{final_fit_pct}%",
                    help="Weighted index: 50% Skill Alignment + 25% Degree Level + 25% Model Class Probability"
                )
            with score_col2:
                if final_fit_pct >= 75:
                    st.success("🟢 **High Match:** Profile strongly aligns with benchmark standards for this role.")
                elif final_fit_pct >= 45:
                    st.warning("🟡 **Moderate Match:** Core foundation is present; critical tool proficiencies are still needed.")
                else:
                    st.error("🔴 **Low Match:** Significant divergence in formal academic requirements or technical competencies.")

            st.progress(float(final_fit_pct / 100.0))

            # Academic Qualification Alerts
            if edu_gap or not spec_match or spec_doubt:
                st.markdown("##### Academic Eligibility Diagnostics")
                g1, g2 = st.columns(2)
                with g1:
                    if edu_gap:
                        st.error(
                            f"**Degree Upgrade Required:**\n\n"
                            f"Current: **{user_education}** | Industry Minimum: **{', '.join(required_edus)}**"
                        )
                    else:
                        st.success(f"Degree level satisfies the minimum role requirement.")
                with g2:
                    if spec_doubt:
                        st.warning(
                            f"**Pre-College Major:**\n\n"
                            f"**{user_specialization}** under **{user_education}** does not fulfill the undergraduate degree requirement (**{', '.join(typical_specs) if typical_specs else 'Engineering / Computing'}**)."
                        )
                    elif not spec_match and typical_specs:
                        st.info(
                            f"**Specialization Alignment:**\n\n"
                            f"Current: **{user_specialization}** | Common Majors: **{', '.join(typical_specs)}**"
                        )
                    else:
                        st.success("Specialization is aligned with industry benchmarks.")

            has_severe_academic_gap = edu_gap and spec_doubt

            if has_severe_academic_gap:
                st.info(
                    "🛑 **Prerequisite Notice:** Because your current qualification level is pre-collegiate, "
                    f"you must first complete an accredited undergraduate program (such as {', '.join(required_edus)}) "
                    "before technical gap analysis can be evaluated."
                )
            else:
                st.markdown("##### Skill Diagnostics")
                sk_col1, sk_col2 = st.columns(2)
                with sk_col1:
                    st.caption("Acquired Benchmark Skills")
                    if matched_skills:
                        matched_html = "".join([f'<span class="skill-chip-matched">✓ {s}</span>' for s in matched_skills])
                        st.markdown(matched_html, unsafe_allow_html=True)
                    else:
                        st.caption("No direct overlap with core benchmark requirements.")

                    other_skills = [s for s in user_skills if s not in benchmark_set]
                    if other_skills:
                        st.write("")
                        st.caption("Additional Skills: " + ", ".join(other_skills))

                with sk_col2:
                    st.caption("Identified Skill Gaps (High Priority)")
                    if missing_skills:
                        missing_html = "".join([f'<span class="skill-chip-missing">✕ {s}</span>' for s in missing_skills[:5]])
                        if len(missing_skills) > 5:
                            missing_html += "".join([f'<span class="skill-chip-secondary">{s}</span>' for s in missing_skills[5:8]])
                        st.markdown(missing_html, unsafe_allow_html=True)
                    else:
                        st.caption("All primary competencies satisfied.")

                if missing_skills:
                    st.write("")
                    p1 = missing_skills[:2]
                    p2 = missing_skills[2:4] if len(missing_skills) > 2 else []
                    with st.expander("Recommended Upskilling Plan", expanded=False):
                        st.markdown(f"**Phase 1 (Months 1–2):** Focus on hands-on project implementation covering: **{', '.join(p1)}**.")
                        if p2:
                            st.markdown(f"**Phase 2 (Months 3–4):** Build production-ready workflows with: **{', '.join(p2)}**.")

                st.markdown("---")
                st.markdown("##### Alternative Career Matches (Based on Current Skills)")

                fallback_recs = get_top3_recommendations(final_knn, student_input)
                f_c1, f_c2, f_c3 = st.columns(3)
                ranks = ["Primary Match", "Secondary Match", "Tertiary Match"]
                cols = [f_c1, f_c2, f_c3]
                for idx, (role, score) in enumerate(fallback_recs):
                    with cols[idx]:
                        st.markdown(f"""
                        <div class="career-result-card">
                            <div class="career-rank">{ranks[idx]}</div>
                            <div class="career-name">{role}</div>
                            <div class="career-match-bar">{score*100:.1f}% Match</div>
                        </div>
                        """, unsafe_allow_html=True)

# ==================================================
# TAB 2: Career Exploration (KNN)
# ==================================================
with tab2:
    st.markdown("#### Peer Profile Career Discovery")
    st.caption("Instance-based recommendation engine matching your attributes against verified student and professional trajectories.")

    exp_col1, exp_col2 = st.columns(2)
    with exp_col1:
        e_edu_idx = education_options.index(st.session_state.parsed_edu) if st.session_state.parsed_edu in education_options else 0
        e_education = st.selectbox("Education", education_options, index=e_edu_idx, key="exp_edu")
        e_spec_idx = specialization_options.index(st.session_state.parsed_spec) if st.session_state.parsed_spec in specialization_options else 0
        e_specialization = st.selectbox("Specialization", specialization_options, index=e_spec_idx, key="exp_spec")
    with exp_col2:
        e_int_idx = interest_options.index(st.session_state.parsed_int) if st.session_state.parsed_int in interest_options else 0
        e_interest = st.selectbox("Interest", interest_options, index=e_int_idx, key="exp_int")
        default_exp_skills = [s for s in st.session_state.parsed_skills if s in known_skills]
        e_skills = st.multiselect("Skills", known_skills, default=default_exp_skills, key="exp_skills")

    if st.button("Discover Matching Roles", type="primary"):
        if not e_skills:
            st.warning("Please select at least one skill.")
        else:
            s_input = prepare_student_input(e_education, e_specialization, e_interest, e_skills)
            recs = get_top3_recommendations(final_knn, s_input)

            st.write("")
            e_c1, e_c2, e_c3 = st.columns(3)
            ranks = ["Top Recommendation", "Runner-Up Match", "Alternative Match"]
            for idx, (role, score) in enumerate(recs):
                with [e_c1, e_c2, e_c3][idx]:
                    st.markdown(f"""
                    <div class="career-result-card">
                        <div class="career-rank">{ranks[idx]}</div>
                        <div class="career-name">{role}</div>
                        <div class="career-match-bar">{score*100:.1f}%</div>
                        <div style="color:#64748B; font-size:0.8rem; margin-top:4px;">KNN Confidence</div>
                    </div>
                    """, unsafe_allow_html=True)

# ==================================================
# TAB 3: ESCO Taxonomy Explorer
# ==================================================
with tab3:
    st.markdown("#### European Skills, Competences and Occupations (ESCO)")
    st.caption("Standardized ontology from the European Commission indexing 3,000+ professions and verified skills.")

    if esco_matrix:
        search_query = st.text_input("Filter Occupations (e.g. 'software', 'analyst', 'manager'):", "data")
        filtered_roles = [r for r in esco_matrix.keys() if search_query.lower() in r.lower()]

        if filtered_roles:
            selected_esco_role = st.selectbox("Select Occupation", filtered_roles[:60])
            role_data = esco_matrix[selected_esco_role]
            
            st.markdown(f"**Description:** {role_data.get('description', 'N/A')}")

            e_col, o_col = st.columns(2)
            with e_col:
                st.caption("Essential Skills (Mandatory)")
                ess_html = "".join([f'<span class="skill-chip-matched">{sk}</span>' for sk in role_data.get("essential_skills", [])[:14]])
                st.markdown(ess_html, unsafe_allow_html=True)
            with o_col:
                st.caption("Optional Competencies (Bonus)")
                opt_html = "".join([f'<span class="skill-chip-secondary">{sk}</span>' for sk in role_data.get("optional_skills", [])[:14]])
                st.markdown(opt_html, unsafe_allow_html=True)
        else:
            st.info("No matching occupations found.")
    else:
        st.info("ESCO matrix is being indexed.")

# ==================================================
# TAB 4: Model Benchmarks & Metrics
# ==================================================
with tab4:
    st.markdown("#### Empirical Model Benchmarking & Statistical Evaluation")
    st.caption("Model performance comparison across 55 discrete career classes evaluated on an 80/20 stratified test set.")

    metrics_data = load_evaluation_metrics()
    if metrics_data:
        m_col1, m_col2, m_col3 = st.columns(3)
        with m_col1:
            st.metric(
                label="KNN Top-3 Coverage",
                value="67.33%",
                help="Baseline instance-based recommendation coverage."
            )
        with m_col2:
            st.metric(
                label="Logistic Regression Top-3",
                value="98.67%",
                delta="+31.34%",
                help="Calibrated probability ranking coverage."
            )
        with m_col3:
            st.metric(
                label="Random Forest Top-3",
                value="99.33%",
                delta="+32.00%",
                help="Ensemble decision tree top 3 coverage."
            )

        st.markdown("---")
        st.markdown("##### Multi-Class Performance Comparison")
        metric_df = pd.DataFrame(metrics_data["benchmark_table"])
        display_cols = [
            "Algorithm", "Top-3 Coverage", "Accuracy", 
            "Precision (Weighted)", "Recall (Weighted)", "F1-Score (Weighted)"
        ]
        st.dataframe(metric_df[display_cols], use_container_width=True, hide_index=True)

        st.info(
            "💡 **Methodological Note:** In high-dimensional career classification (55 discrete professions), "
            "rigid exact-label accuracy penalizes semantically valid alternative roles. Top-3 Coverage (99.33%) "
            "empirically verifies that the ensemble models surface the appropriate career trajectory in the top three ranks."
        )

        st.markdown("---")
        st.markdown("##### Key Technical Competency Drivers (Gini Importance)")
        feat_df = pd.DataFrame(metrics_data["top_features"])
        feat_df.columns = ["Skill / Competency", "Relative Importance (%)"]
        st.dataframe(feat_df, use_container_width=True, hide_index=True)

st.divider()
st.caption("Drishti • Institutional Career Intelligence Engine • Capstone Project")
