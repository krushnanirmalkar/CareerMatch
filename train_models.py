import os
import json
import pandas as pd
import numpy as np
import joblib
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression

DATA_DIR = "data"
MODEL_DIR = "model"
SYNTHETIC_DATA_PATH = os.path.join(DATA_DIR, "perfectly_realistic_career_guidance_dataset_1500.csv")

def main():
    print("Loading dataset and encoders...")
    df = pd.read_csv(SYNTHETIC_DATA_PATH)
    skill_encoder = joblib.load(os.path.join(MODEL_DIR, "skill_encoder.pkl"))
    encoder = joblib.load(os.path.join(MODEL_DIR, "encoder.pkl"))
    feature_columns = joblib.load(os.path.join(MODEL_DIR, "feature_columns.pkl"))

    # Convert comma-separated skills to lists
    skills_series = df["Skills"].apply(lambda x: [s.strip() for s in x.split(",")])

    # 1. Compute TRUE Role-Specific Skill Frequencies
    print("Extracting authentic skills for each specific career role...")
    role_skill_importance = {}
    all_roles = df["Recommended_Career"].unique()

    for role in all_roles:
        role_df = df[df["Recommended_Career"] == role]
        # Count frequency of each skill for THIS role only
        skill_counts = {}
        for skill_list in role_df["Skills"].apply(lambda x: [s.strip() for s in x.split(",")]):
            for s in skill_list:
                skill_counts[s] = skill_counts.get(s, 0) + 1
        
        # Sort by frequency descending
        sorted_skills = sorted(skill_counts.keys(), key=lambda k: skill_counts[k], reverse=True)
        role_skill_importance[role] = sorted_skills

    with open(os.path.join(MODEL_DIR, "role_skill_importance.json"), "w", encoding="utf-8") as f:
        json.dump(role_skill_importance, f, indent=2)
    print("Saved true role-specific skills to role_skill_importance.json")

    # 2. Retrain RF and Logistic Regression
    cat_df = pd.DataFrame(
        encoder.transform(df[["Education_Level", "Specialization", "Interests"]]),
        columns=encoder.get_feature_names_out(["Education_Level", "Specialization", "Interests"])
    )

    skills_encoded = skill_encoder.transform(skills_series)
    skills_df = pd.DataFrame(
        skills_encoded,
        columns=[f"Skill_{s}" for s in skill_encoder.classes_]
    )

    X = pd.concat([cat_df, skills_df], axis=1).reindex(columns=feature_columns, fill_value=0)
    y = df["Recommended_Career"]

    print("Training Random Forest Classifier...")
    rf = RandomForestClassifier(n_estimators=100, random_state=42, max_depth=15)
    rf.fit(X, y)
    joblib.dump(rf, os.path.join(MODEL_DIR, "rf_model.pkl"))

    print("Training Logistic Regression...")
    lr = LogisticRegression(max_iter=1000, random_state=42)
    lr.fit(X, y)
    joblib.dump(lr, os.path.join(MODEL_DIR, "lr_model.pkl"))
    print("Done! All models and role skills properly synchronized.")

if __name__ == "__main__":
    main()
