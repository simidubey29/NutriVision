# NutriVision AI 🥗

An AI-powered food recognition and personal nutrition tracking app built with Python, Streamlit, Gemini Vision, Pandas, Plotly and SQLite.

## Features
- Food photo analysis with Gemini Vision.
- Editable estimates for portions, calories, protein, carbs, fat and fiber.
- Manual food logging from a built-in approximate reference catalog.
- Daily food diary with delete and CSV export.
- Water intake tracker with configurable daily target.
- Customizable calorie and macronutrient goals.
- Overview dashboard with daily progress.
- Nutrition analytics with calorie and macronutrient charts.
- AI meal ideas based on ingredients entered by the user.
- Local SQLite storage.

## Requirements
- Python 3.10+
- Internet connection for Gemini features
- Gemini API key for photo analysis and AI meal ideas (manual logging, diary, water tracker and charts work without it)

## Setup (Windows / PyCharm)
1. Extract the ZIP and open the `NutriVision_AI` folder in PyCharm.
2. Open the terminal in the project folder.
3. Create a virtual environment:

```powershell
py -m venv .venv
```

4. Activate it:

```powershell
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, use Command Prompt:

```cmd
.venv\Scripts\activate.bat
```

5. Install dependencies:

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

6. Get a Gemini API key from https://aistudio.google.com/app/apikey.
7. Copy `.env.example` to `.env`, then set:

```env
GEMINI_API_KEY=your_actual_api_key
```

Never upload `.env` to GitHub. The `.gitignore` file excludes it.

8. Start the application:

```powershell
python -m streamlit run app.py
```

Open the local URL shown in the terminal, usually `http://localhost:8501`.

## Pages
- **Overview:** Today's logged calories, protein, water and meal count.
- **Analyze a Meal:** Upload a photo for AI analysis or use manual food entry. Review estimates before saving.
- **Food Diary:** View and delete meal records; export a day's diary as CSV.
- **Water Tracker:** Add water entries and track progress against your target.
- **Nutrition Analytics:** View trends over a selected date range and export daily summaries.
- **AI Meal Ideas:** Generate meal suggestions from ingredients using Gemini.
- **Goals & Settings:** Configure personal tracking targets.

## Project structure

```text
NutriVision_AI/
├── app.py
├── nutrition.py
├── database.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

The database `nutrivision.db` is created automatically on first run.

## How the AI flow works
1. User uploads a food image.
2. Gemini Vision returns candidate food labels and approximate serving nutrition in JSON.
3. User reviews and edits the estimates.
4. The meal is saved to SQLite.
5. Pandas aggregates diary entries and Plotly visualizes trends.

## Accuracy, safety and privacy
- Image-based food recognition, portion size and nutrient values are estimates, not measurements. Photos cannot reliably reveal exact weight, cooking oil, recipe, hidden ingredients or sauces.
- The built-in food catalog contains generic approximate reference values; recipes and brands vary.
- User-configured goals are tracking preferences, not medical prescriptions.
- This is an educational food-awareness tool, not a clinical nutrition product. Do not rely on it for allergy safety or disease-specific diet decisions.
- Uploaded images are sent to the Gemini service only when photo analysis is requested. Images are not saved by this application. Review Google's current API privacy terms.
- Meal and water records are stored locally in `nutrivision.db`.

## Skills demonstrated
Python, computer vision / multimodal AI integration, prompt engineering, structured JSON output, Pandas, Plotly, SQLite, Streamlit, API integration and data analytics.

## Resume description
**NutriVision AI – AI-Powered Food Recognition & Nutrition Tracker**
- Developed a Streamlit application integrating Gemini Vision to identify food items from uploaded images and estimate nutritional information.
- Implemented editable meal logging, hydration tracking, configurable nutrition goals and SQLite persistence.
- Built interactive nutrition analytics and CSV exports using Pandas and Plotly.
- Added ingredient-based AI meal idea generation using Gemini.
