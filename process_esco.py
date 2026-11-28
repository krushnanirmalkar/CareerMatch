import csv
import json
import os
import re

DATA_DIR = "data"
OCCUPATIONS_CSV = os.path.join(DATA_DIR, "esco_occupations.csv")
SKILLS_CSV = os.path.join(DATA_DIR, "esco_skills.csv")
RELATIONS_CSV = os.path.join(DATA_DIR, "esco_occupation_skill_relations.csv")
OUTPUT_JSON = os.path.join(DATA_DIR, "esco_role_skill_matrix.json")

def clean_label(text):
    if not text:
        return ""
    text = text.strip()
    return text

def main():
    print("Loading Skills...")
    skill_lookup = {}
    with open(SKILLS_CSV, mode="r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            s_id = row.get("ID")
            label = clean_label(row.get("PREFERREDLABEL"))
            if s_id and label:
                skill_lookup[s_id] = label

    print(f"Loaded {len(skill_lookup)} skills.")

    print("Loading Occupations...")
    occupation_lookup = {}
    with open(OCCUPATIONS_CSV, mode="r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            o_id = row.get("ID")
            label = clean_label(row.get("PREFERREDLABEL"))
            desc = row.get("DESCRIPTION", "")
            isco = row.get("ISCOGROUPCODE", "")
            if o_id and label:
                occupation_lookup[o_id] = {
                    "title": label,
                    "description": desc,
                    "isco": isco,
                    "essential_skills": [],
                    "optional_skills": []
                }

    print(f"Loaded {len(occupation_lookup)} occupations.")

    print("Loading Relations...")
    rel_count = 0
    with open(RELATIONS_CSV, mode="r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            o_id = row.get("OCCUPATIONID")
            s_id = row.get("SKILLID")
            rel_type = row.get("RELATIONTYPE", "").lower()
            if o_id in occupation_lookup and s_id in skill_lookup:
                skill_name = skill_lookup[s_id]
                if rel_type == "essential":
                    occupation_lookup[o_id]["essential_skills"].append(skill_name)
                    rel_count += 1
                elif rel_type == "optional":
                    occupation_lookup[o_id]["optional_skills"].append(skill_name)
                    rel_count += 1

    print(f"Linked {rel_count} relations.")

    # Filter out occupations with no skills mapped
    final_matrix = {}
    for o_id, data in occupation_lookup.items():
        if len(data["essential_skills"]) >= 2:
            # Dedup and sort
            data["essential_skills"] = sorted(list(set(data["essential_skills"])))
            data["optional_skills"] = sorted(list(set(data["optional_skills"])))
            final_matrix[data["title"]] = {
                "description": data["description"][:250] + "..." if len(data["description"]) > 250 else data["description"],
                "essential_skills": data["essential_skills"],
                "optional_skills": data["optional_skills"]
            }

    print(f"Total structured roles created: {len(final_matrix)}")

    with open(OUTPUT_JSON, "w", encoding="utf-8") as f:
        json.dump(final_matrix, f, indent=2, ensure_ascii=False)

    print(f"Saved to {OUTPUT_JSON}")

if __name__ == "__main__":
    main()
