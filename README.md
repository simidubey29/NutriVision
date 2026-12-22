# 🥗 NutriVision AI — Version 2.0

An AI-powered nutrition diary and wellness analytics app built with Streamlit, Gemini, Pandas, Plotly and SQLAlchemy. It supports local SQLite development and PostgreSQL hosting on Render.

## Features

- **Accounts & privacy:** registration, sign-in, sign-out and salted PBKDF2 password hashing. Meal, water, weight and goal records are scoped to the signed-in user.
- **AI food photo analysis:** Gemini Vision identifies visible foods and estimates portion sizes and nutrients. Users can review and edit estimates before saving.
- **Manual food logging:** add foods from the built-in reference catalog when Gemini is unavailable.
- **Dashboard:** daily calorie/macronutrient/hydration summary, progress indicators and seven-day calorie trend.
- **Meal calendar:** browse meals by date, review food details and delete entries.
- **Hydration tracker:** add and remove water entries and monitor the configured daily target.
- **Nutrition analytics:** 7-, 30-, 90-day or custom-period calorie and macronutrient charts, with CSV export.
- **AI meal planner:** generate meal suggestions from available ingredients, preferences and ingredients to avoid.
- **AI nutrition assistant:** general food and nutrition Q&A with safety guardrails.
- **Weight tracker:** optional dated weight log and progress chart.
- **PDF reports:** export a date-range nutrition summary.
- **Personal goals:** configure calorie, protein, carbohydrate, fat and water targets.
- **Database selection:** SQLite by default; PostgreSQL automatically when `DATABASE_URL` is provided.

## 1. Requirements

- Python 3.10 or newer (Python 3.11 is a good choice for deployment compatibility).
- A Gemini API key for AI-powered features. Manual food logging and tracking work without it.
- Git for GitHub deployment (optional for local use).

## 2. Run on Windows PowerShell

Open PowerShell in the folder containing `app.py`.

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```

Open `.env` and add your key:

```env
GEMINI_API_KEY=PASTE_YOUR_GEMINI_API_KEY_HERE
```

Do not add quotation marks around the key and never commit `.env` to GitHub.

Run the application:

```powershell
python -m streamlit run app.py
```

Open the local URL shown in the terminal (normally `http://localhost:8501`). Create an account from the **Create account** tab, then sign in.

### If PowerShell blocks virtual-environment activation

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

### Run without Gemini

Leave `GEMINI_API_KEY` empty. Registration, manual food logging, water tracking, analytics and reports will still work. Photo analysis, meal generation and the AI assistant need the API key.

## 3. Deploy on Render

1. Push this project to a GitHub repository.
2. In Render, choose **New → Blueprint** and select the repository containing `render.yaml`, or create a Web Service manually.
3. The Blueprint defines a Python web service and a PostgreSQL database. Review the database plan and pricing in Render before creating it.
4. Set `GEMINI_API_KEY` in the Render service's Environment settings. Keep it secret.
5. Deploy. The service start command is:

```bash
streamlit run app.py --server.port $PORT --server.address 0.0.0.0
```

The `DATABASE_URL` value is supplied by the Render PostgreSQL database in the Blueprint. For a manually created database, add its **Internal Database URL** as `DATABASE_URL` to the web service. The app converts standard `postgresql://` URLs to the psycopg driver automatically.

**Persistence note:** Render's web-service filesystem can be ephemeral. Use PostgreSQL for hosted user data; do not rely on the local SQLite file for production. Check the selected PostgreSQL plan's retention, backup and pricing terms before deployment.

## 4. GitHub commands

For a brand-new empty repository:

```powershell
git init
git add .
git commit -m "Build NutriVision AI 2.0"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPOSITORY.git
git push -u origin main
```

For an existing repository that is already connected:

```powershell
git add .
git commit -m "Upgrade NutriVision AI with accounts and analytics"
git push origin main
```

If Git reports that the remote contains work you do not have locally, fetch/pull and reconcile the changes rather than force-pushing blindly.

## 5. Environment variables

| Variable | Required | Purpose |
|---|---|---|
| `GEMINI_API_KEY` | For AI features | Gemini API access |
| `GEMINI_MODEL` | No | Defaults to `gemini-3.8-flash`; can be changed if model access differs |
| `DATABASE_URL` | No locally; yes for Render | PostgreSQL connection string; omitted means local SQLite |

## 6. Privacy, security and accuracy notes

- Passwords are stored as salted PBKDF2-HMAC-SHA256 hashes, not plaintext.
- Queries for meals, hydration, weight and settings include the authenticated user's ID.
- Use HTTPS and environment-managed secrets in production. For a larger public service, add email verification, password reset, login throttling, secure session management and a privacy/terms page before launch.
- Food recognition, portion sizes and nutrient values are approximate. Review estimates before saving. Photos cannot reveal all ingredients, cooking oil or exact serving weight.
- This app is for general food awareness, not medical advice, diagnosis, allergy verification or disease-specific diet planning.

## Technology stack

Python · Streamlit · Google Gemini API · Pandas · Plotly · SQLAlchemy · SQLite · PostgreSQL · ReportLab · Render
