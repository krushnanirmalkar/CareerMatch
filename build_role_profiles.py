import os
import json
import pandas as pd
import numpy as np
import joblib

DATA_DIR = "data"
MODEL_DIR = "model"
SYNTHETIC_DATA_PATH = os.path.join(DATA_DIR, "perfectly_realistic_career_guidance_dataset_1500.csv")

# Standard hierarchical degree rank to evaluate qualification gaps
EDUCATION_RANKS = {
    "10th": 1,
    "12th": 2,
    "Diploma": 3,
    "B.Com": 4,
    "BA": 4,
    "B.Sc": 4,
    "BBA": 4,
    "BCA": 4,
    "B.Ed": 4,
    "B.Des": 4,
    "B.Tech": 4,
    "MBBS": 5,
    "M.Com": 5,
    "MA": 5,
    "M.Sc": 5,
    "MBA": 5,
    "MCA": 5,
    "M.Ed": 5,
    "M.Tech": 5,
    "PhD": 6
}

def main():
    print("Extracting full role profiles (Education + Specialization + Skills)...")
    df = pd.read_csv(SYNTHETIC_DATA_PATH)
    
    role_profiles = {}
    all_roles = df["Recommended_Career"].unique()

    for role in all_roles:
        role_df = df[df["Recommended_Career"] == role]
        
        # 1. Education levels for this role
        edu_counts = role_df["Education_Level"].value_counts().to_dict()
        top_edus = sorted(edu_counts.keys(), key=lambda k: edu_counts[k], reverse=True)
        min_rank = min([EDUCATION_RANKS.get(e, 4) for e in top_edus])

        # 2. Specializations
        spec_counts = role_df["Specialization"].value_counts().to_dict()
        top_specs = sorted(spec_counts.keys(), key=lambda k: spec_counts[k], reverse=True)

        # 3. Skills
        skill_counts = {}
        for skill_list in role_df["Skills"].apply(lambda x: [s.strip() for s in x.split(",")]):
            for s in skill_list:
                skill_counts[s] = skill_counts.get(s, 0) + 1
        sorted_skills = sorted(skill_counts.keys(), key=lambda k: skill_counts[k], reverse=True)

        role_profiles[role] = {
            "required_education": top_edus,
            "min_edu_rank": min_rank,
            "typical_specializations": top_specs[:3],
            "benchmark_skills": sorted_skills
        }

    with open(os.path.join(MODEL_DIR, "role_full_profiles.json"), "w", encoding="utf-8") as f:
        json.dump(role_profiles, f, indent=2)
    print("Saved role_full_profiles.json")

    # Also save ranks dictionary
    with open(os.path.join(MODEL_DIR, "education_ranks.json"), "w", encoding="utf-8") as f:
        json.dump(EDUCATION_RANKS, f, indent=2)
    print("Saved education_ranks.json")

if __name__ == "__main__":
    main()
