from flask import Flask, render_template, request, jsonify
import sqlite3
import os
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
DB_PATH = os.path.join(DATA_DIR, "risk_checks.db")
os.makedirs(DATA_DIR, exist_ok=True)
app = Flask(__name__)

# Educational demo assumptions only; not medically validated probabilities.
DEFAULT_PRIORS = {
    "pollen": 0.20,
    "dust": 0.25,
    "food": 0.10,
    "pet": 0.15,
    "none": 0.30
}
SYMPTOMS = {
    "sneezing": {"pollen": 0.70, "dust": 0.65, "food": 0.08, "pet": 0.60, "none": 0.08},
    "itchy_eyes": {"pollen": 0.65, "dust": 0.45, "food": 0.05, "pet": 0.40, "none": 0.06},
    "skin_rash": {"pollen": 0.08, "dust": 0.12, "food": 0.65, "pet": 0.10, "none": 0.08},
    "breathing": {"pollen": 0.20, "dust": 0.25, "food": 0.15, "pet": 0.18, "none": 0.04},
    "stomach": {"pollen": 0.03, "dust": 0.03, "food": 0.60, "pet": 0.02, "none": 0.08}
}
ALLERGEN_LABELS = {
    "pollen": "Pollen",
    "dust": "Dust mites",
    "food": "Food",
    "pet": "Pet dander",
    "none": "No allergy pattern"
}

def init_db():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS checks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                age_group TEXT NOT NULL,
                symptoms TEXT NOT NULL,
                top_pattern TEXT NOT NULL,
                probability REAL NOT NULL,
                checked_at TEXT NOT NULL
            )
        """)

def bayesian_update(selected):
    """Naive-Bayes-style illustration using independent symptom likelihoods."""
    scores = {}
    for allergen, prior in DEFAULT_PRIORS.items():
        score = prior
        for symptom in SYMPTOMS:
            likelihood = SYMPTOMS[symptom][allergen]
            score *= likelihood if symptom in selected else (1 - likelihood)
        scores[allergen] = score
    total = sum(scores.values())
    if total <= 0:
        return {key: 0 for key in scores}
    return {key: value / total for key, value in scores.items()}

@app.route("/")
def index():
    return render_template("index.html")

@app.post("/api/predict")
def predict():
    data = request.get_json(silent=True) or {}
    age_group = (data.get("age_group") or "").strip()
    selected = data.get("symptoms") or []
    valid_symptoms = set(SYMPTOMS.keys())
    if age_group not in {"child", "teen", "adult", "senior"}:
        return jsonify(ok=False, message="Choose an age group."), 400
    if not isinstance(selected, list) or any(item not in valid_symptoms for item in selected):
        return jsonify(ok=False, message="Invalid symptom selection."), 400

    posterior = bayesian_update(set(selected))
    sorted_results = sorted(posterior.items(), key=lambda item: item[1], reverse=True)
    top_key, top_probability = sorted_results[0]
    results = [{"key": key, "label": ALLERGEN_LABELS[key], "probability": round(value * 100, 1)}
               for key, value in sorted_results]
    symptom_text = ", ".join(selected) if selected else "none selected"
    checked_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            INSERT INTO checks(age_group, symptoms, top_pattern, probability, checked_at)
            VALUES (?, ?, ?, ?, ?)
        """, (age_group, symptom_text, ALLERGEN_LABELS[top_key], round(top_probability * 100, 1), checked_at))

    return jsonify(
        ok=True,
        results=results,
        top_label=ALLERGEN_LABELS[top_key],
        top_probability=round(top_probability * 100, 1),
        checked_at=checked_at,
        disclaimer="Illustrative Bayesian pattern only. It is not a diagnosis and these probabilities are not clinically validated."
    )

@app.get("/api/history")
def history():
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute("""
            SELECT age_group, symptoms, top_pattern, probability, checked_at
            FROM checks ORDER BY id DESC LIMIT 20
        """).fetchall()
    return jsonify([dict(row) for row in rows])

@app.post("/api/clear")
def clear_history():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("DELETE FROM checks")
    return jsonify(ok=True)

if __name__ == "__main__":
    init_db()
    print("Allergy Risk Prediction demo running at http://127.0.0.1:5000")
    app.run(debug=True)
