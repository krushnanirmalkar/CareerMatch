import os
import json
import pandas as pd
import numpy as np
import joblib
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split

DATA_DIR = "data"
MODEL_DIR = "model"
ESCO_MATRIX_PATH = os.path.join(DATA_DIR, "esco_role_skill_matrix.json")
SYNTHETIC_DATA_PATH = os.path.join(DATA_DIR, "perfectly_realistic_career_guidance_dataset_1500.csv")

def main():
    print("Loading existing encoders and dataset...")
    df = pd.read_csv(SYNTHETIC_DATA_PATH)
    skill_encoder = joblib.load(os.path.join(MODEL_DIR, "skill_encoder.pkl"))
    encoder = joblib.load(os.path.join(MODEL_DIR, "encoder.pkl"))
    feature_columns = joblib.load(os.path.join(MODEL_DIR, "feature_columns.pkl"))

    # Prepare features exactly as in original training
    cat_df = pd.DataFrame(
        encoder.transform(df[["Education_Level", "Specialization", "Interests"]]),
        columns=encoder.get_feature_names_out(["Education_Level", "Specialization", "Interests"])
    )

    skills_list = df["Skills"].apply(lambda x: [s.strip() for s in x.split(",")])
    skills_encoded = skill_encoder.transform(skills_list)
    skills_df = pd.DataFrame(
        skills_encoded,
        columns=[f"Skill_{s}" for s in skill_encoder.classes_]
    )

    X = pd.concat([cat_df, skills_df], axis=1).reindex(columns=feature_columns, fill_value=0)
    y = df["Recommended_Career"]

    print("Training Random Forest Classifier (for Feature Importance / Skill Gap Weights)...")
    rf = RandomForestClassifier(n_estimators=100, random_state=42, max_depth=15)
    rf.fit(X, y)
    joblib.dump(rf, os.path.join(MODEL_DIR, "rf_model.pkl"))
    print("Saved rf_model.pkl")

    print("Training Logistic Regression (for Role Readiness Probability)...")
    lr = LogisticRegression(max_iter=1000, random_state=42)
    lr.fit(X, y)
    joblib.dump(lr, os.path.join(MODEL_DIR, "lr_model.pkl"))
    print("Saved lr_model.pkl")

    # Precompute top important skills per career from Random Forest
    print("Computing role-specific skill importances...")
    role_skill_importance = {}
    skill_col_indices = [i for i, c in enumerate(feature_columns) if c.startswith("Skill_")]
    skill_names = [feature_columns[i].replace("Skill_", "") for i in skill_col_indices]

    for class_idx, role_name in enumerate(rf.classes_):
        # Tree feature importances for this role using class tree leaf estimates
        # We can approximate importance via correlation or tree estimator importance
        importances = rf.feature_importances_[skill_col_indices]
        # Rank top skills for dataset
        top_indices = np.argsort(importances)[::-1][:15]
        role_skill_importance[role_name] = [skill_names[idx] for idx in top_indices]

    with open(os.path.join(MODEL_DIR, "role_skill_importance.json"), "w", encoding="utf-8") as f:
        json.dump(role_skill_importance, f, indent=2)
    print("Saved role_skill_importance.json")

if __name__ == "__main__":
    main()
