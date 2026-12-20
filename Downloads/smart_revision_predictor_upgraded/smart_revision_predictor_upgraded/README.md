# Smart Revision Predictor

A Streamlit study planner that estimates a revision interval from study duration, topic difficulty, revision count, days since last study, self-test score and confidence.

## Features
- Enter any number of study hours plus 0–59 extra minutes (no fixed total-hours cap).
- No preset maximum for revision count.
- Memory/retention estimate and next revision date.
- Study routine suggestions.
- SQLite study history.
- Topic-wise analytics and progress charts.
- CSV export of saved history.
- Responsive Streamlit dashboard.

## Run locally on Windows PowerShell

```powershell
cd path\to\smart_revision_predictor_upgraded
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run app.py
```

Open `http://localhost:8501`.

If activation is blocked:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

## Update existing Render deployment without changing its URL

1. Extract this project.
2. Replace the files in the existing GitHub repository with the contents of this upgraded project. Keep the repository's `.git` folder when updating your existing local clone.
3. Commit and push to the same branch connected to the existing Render service.
4. Render will build and deploy the new commit. The service URL normally stays the same.

Example commands from the existing local repository folder:
```powershell
git status
git add .
git commit -m "Upgrade Smart Revision Predictor"
git pull --rebase origin main
git push origin main
```
If Render is connected to another branch, push to that branch instead. Do not create a new Render service if you want to keep the existing URL.

## Limitations
The memory percentage is an explainable heuristic for an educational project, not a clinically validated memory measurement. The sample CSV is small and is not used to claim robust predictive accuracy. SQLite data on Render's ephemeral filesystem can be lost during redeploy/restart. Configure a persistent disk or managed database for durable cloud history.
