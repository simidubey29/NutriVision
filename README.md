# 🥗 NutriVision AI – Smart Nutrition Tracker

NutriVision AI is an AI-powered nutrition tracking application that uses Google Gemini to analyse food images, estimate calories and nutritional values, and help users maintain healthy daily eating habits.

## 🚀 Live Demo

**Live Application:** https://nutrivision18ai.streamlit.app/

## 🚀 Features

- 📸 **AI Food Recognition:** Analyse food images using Gemini AI.
- 🔥 **Calorie Estimation:** Estimate calories and portion sizes.
- 🥑 **Nutrition Tracking:** Monitor protein, carbohydrates, fats and fibre.
- 🍽️ **Meal Diary:** Record and manage daily food intake.
- 💧 **Water Tracker:** Monitor daily water consumption.
- 🎯 **Personal Goals:** Set and save daily calorie, protein, carbs, fat and water targets.
- 📊 **Analytics Dashboard:** Visualise nutrition trends and progress.
- 🤖 **AI Meal Insights:** Get AI-powered nutrition suggestions.
- 👤 **User Authentication:** Maintain individual user records.
- 📱 **Mobile-Friendly:** Responsive interface for smartphones, tablets and desktops.
- 🏠 **Add to Home Screen:** Create a mobile home-screen shortcut for quick daily access.

## 📱 Daily Mobile Usage

Use NutriVision AI as your daily nutrition companion!

1. Open the deployed application on your smartphone.
2. Select **Add to Home Screen** from your browser menu.
3. Open it directly using the home-screen shortcut.
4. Track meals, calories, water intake and daily nutrition goals.

*Internet access is required for online application features. The home-screen shortcut is not a native mobile app.*

## 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| Python | Backend development |
| Streamlit | Web application |
| Google Gemini API | AI food image analysis |
| Pandas | Data processing |
| Plotly | Interactive charts |
| SQLite / PostgreSQL | Database |
| SQLAlchemy | Database operations |
| ReportLab | PDF reports |

## 📂 Project Structure

```text
NutriVision/
│
├── app.py
├── database.py
├── nutrition.py
├── test_gemini.py
├── requirements.txt
├── README.md
├── .gitignore
└── .streamlit/
    └── secrets.toml
```

## ⚙️ Installation

**1. Clone the repository**

```bash
git clone https://github.com/simidubey29/NutriVisionAI.git
cd NutriVisionAI
```

**2. Create virtual environment**

```bash
python -m venv .venv
```

**3. Activate environment (Windows)**

```bash
.venv\Scripts\activate
```

**4. Install dependencies**

```bash
pip install -r requirements.txt
```

**5. Configure Gemini API**

Create `.streamlit/secrets.toml`:

```toml
GEMINI_API_KEY = "YOUR_GEMINI_API_KEY"
```

Never upload API keys or secrets to GitHub.

**6. Run the application**

```bash
python -m streamlit run app.py
```

## 🌐 Deployment

Deployed using Streamlit Community Cloud.

- Connect your GitHub repository.
- Select `app.py` as the main file.
- Configure API credentials in Streamlit Secrets.
- Deploy and access your application through its public URL.

## 🔐 Privacy & Disclaimer

- User-specific records are maintained separately.
- Passwords use salted PBKDF2 hashing.
- AI-generated nutritional values are estimates, not exact measurements.
- This application is for educational and personal nutrition tracking, not medical diagnosis or treatment.

## 👩‍💻 Developer

**Simi Dubey**

B.Sc. Data Science Student | AI & Machine Learning Enthusiast

GitHub: [simidubey29](https://github.com/simidubey29)

**Repository:** [NutriVision AI](https://github.com/simidubey29/NutriVisionAI)

---

⭐ If you find NutriVision AI useful, don't forget to star the repository!
