# Allergy Risk Prediction using Bayesian Reasoning

A local Flask web app demonstrating how Bayes-style updating combines prior assumptions with symptom likelihoods. Includes an interactive symptom form, probability visualization, and SQLite history.

## Important medical limitation
This is a student/educational demonstration only. The priors and symptom likelihoods in `app.py` are illustrative values, not clinically validated data. The displayed percentages must not be interpreted as a person's real allergy risk or used for diagnosis or treatment. A clinician should assess suspected allergies. Severe breathing difficulty, throat/tongue swelling, fainting, or a rapidly worsening reaction requires emergency medical help.

## Features
- Responsive dashboard UI
- Age group selection and symptom checkboxes
- Naive-Bayes-style posterior calculation
- Normalized probability bars for example allergy patterns
- Recent demo-check history stored in SQLite
- Clear history action

## Run in VS Code (Windows)
1. Extract the ZIP and open the `Allergy_Risk_Prediction_Bayesian` folder in VS Code.
2. Open **Terminal → New Terminal**.
3. Create and activate a virtual environment:
   ```powershell
   py -m venv .venv
   .venv\Scripts\Activate.ps1
   ```
   If PowerShell blocks activation, use Command Prompt and run `.venv\Scripts\activate.bat`.
4. Install dependencies:
   ```powershell
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   ```
5. Run:
   ```powershell
   python app.py
   ```
6. Open `http://127.0.0.1:5000` in your browser.

## Bayesian reasoning used
For each example pattern H and observed symptom evidence E:

`P(H | E) ∝ P(H) × P(E | H)`

The app multiplies a prior by the likelihood for each selected symptom, and by `(1 - likelihood)` for each symptom not selected. It then normalizes the scores so all displayed values add to 100%. This uses a simplifying conditional-independence assumption and is not a validated medical model.

## Project structure
```text
Allergy_Risk_Prediction_Bayesian/
├── app.py
├── requirements.txt
├── README.md
├── templates/
│   └── index.html
├── static/
│   ├── app.js
│   └── style.css
└── data/  (created automatically on first run)
```
