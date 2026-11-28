import os
import json
import pandas as pd
import numpy as np
import joblib
from sklearn.neighbors import KNeighborsClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score

DATA_DIR = "data"
MODEL_DIR = "model"
SYNTHETIC_DATA_PATH = os.path.join(DATA_DIR, "perfectly_realistic_career_guidance_dataset_1500.csv")

def compute_top3_coverage(model, X_test, y_test):
    probs = model.predict_proba(X_test)
    classes = model.classes_
    hits = 0
    y_test_list = list(y_test)
    for i in range(len(y_test_list)):
        actual = y_test_list[i]
        top3_idx = np.argsort(probs[i])[-3:]
        top3_classes = classes[top3_idx]
        if actual in top3_classes:
            hits += 1
    return hits / len(y_test_list)

def main():
    print("Computing Capstone Benchmark Metrics...")
    df = pd.read_csv(SYNTHETIC_DATA_PATH)
    encoder = joblib.load(os.path.join(MODEL_DIR, "encoder.pkl"))
    skill_encoder = joblib.load(os.path.join(MODEL_DIR, "skill_encoder.pkl"))
    feature_columns = joblib.load(os.path.join(MODEL_DIR, "feature_columns.pkl"))

    # Features
    cat_df = pd.DataFrame(
        encoder.transform(df[["Education_Level", "Specialization", "Interests"]]),
        columns=encoder.get_feature_names_out(["Education_Level", "Specialization", "Interests"])
    )
    skills_series = df["Skills"].apply(lambda x: [s.strip() for s in x.split(",")])
    skills_encoded = skill_encoder.transform(skills_series)
    skills_df = pd.DataFrame(
        skills_encoded,
        columns=[f"Skill_{s}" for s in skill_encoder.classes_]
    )
    X = pd.concat([cat_df, skills_df], axis=1).reindex(columns=feature_columns, fill_value=0)
    y = df["Recommended_Career"]

    # Train / Test split 80/20 with fixed seed
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.20, random_state=42, stratify=y
    )

    # Models
    models = {
        "K-Nearest Neighbors (KNN)": KNeighborsClassifier(n_neighbors=5, weights='distance'),
        "Logistic Regression": LogisticRegression(max_iter=1000, random_state=42),
        "Random Forest Classifier": RandomForestClassifier(n_estimators=100, random_state=42, max_depth=15)
    }

    results = []

    for name, model in models.items():
        print(f"Evaluating {name}...")
        model.fit(X_train, y_train)
        y_pred = model.predict(X_test)
        
        acc = accuracy_score(y_test, y_pred)
        top3 = compute_top3_coverage(model, X_test, y_test)
        prec = precision_score(y_test, y_pred, average="weighted", zero_division=0)
        rec = recall_score(y_test, y_pred, average="weighted", zero_division=0)
        f1 = f1_score(y_test, y_pred, average="weighted", zero_division=0)

        results.append({
            "Algorithm": name,
            "Accuracy": f"{acc * 100:.2f}%",
            "Top-3 Coverage": f"{top3 * 100:.2f}%",
            "Precision (Weighted)": f"{prec * 100:.2f}%",
            "Recall (Weighted)": f"{rec * 100:.2f}%",
            "F1-Score (Weighted)": f"{f1 * 100:.2f}%",
            "raw_acc": round(acc * 100, 2),
            "raw_top3": round(top3 * 100, 2),
            "raw_f1": round(f1 * 100, 2)
        })

    # Top feature importances from Random Forest
    rf = models["Random Forest Classifier"]
    skill_cols = [c for c in feature_columns if c.startswith("Skill_")]
    importances = rf.feature_importances_
    feat_imp = pd.DataFrame({
        "Feature": feature_columns,
        "Importance": importances
    }).sort_values("Importance", ascending=False)
    
    top_skills = feat_imp[feat_imp["Feature"].str.startswith("Skill_")].head(10).copy()
    top_skills["Skill"] = top_skills["Feature"].str.replace("Skill_", "")
    top_skills_list = [
        {"skill": row["Skill"], "importance": round(float(row["Importance"]) * 100, 2)}
        for _, row in top_skills.iterrows()
    ]

    metrics_payload = {
        "benchmark_table": results,
        "top_features": top_skills_list,
        "test_size": len(y_test),
        "total_classes": len(np.unique(y))
    }

    with open(os.path.join(MODEL_DIR, "evaluation_metrics.json"), "w", encoding="utf-8") as f:
        json.dump(metrics_payload, f, indent=2)

    print("Saved evaluation_metrics.json successfully!")

if __name__ == "__main__":
    main()
