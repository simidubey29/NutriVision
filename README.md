# 🥗 NutriVision AI – Smart Nutrition Tracking & Analytics

NutriVision AI is an AI-powered nutrition tracking application that helps users analyse food images, estimate nutritional values, track daily meals, monitor water intake, and manage personal health goals through an interactive dashboard.

## 🚀 Live Demo

**Live Application:** https://nutrivision18ai.streamlit.app/

## ✨ Features

- 📸 **AI Food Recognition:** Analyse food images using Gemini multimodal AI.
- 🔥 **Calorie Tracking:** Estimate calories from uploaded food photographs.
- 🥑 **Nutrition Analysis:** Track protein, carbohydrates, fats and fibre.
- 🎯 **Personal Goals:** Set and save daily calorie, protein, carbohydrate, fat and water targets.
- 💧 **Water Tracker:** Record and monitor daily water consumption.
- 📊 **Analytics Dashboard:** Visualise nutrition trends and daily progress.
- 🍽️ **Meal Diary:** Maintain a record of daily food consumption.
- 👤 **User Accounts:** Individual user profiles and personal data.
- 🔄 **AI Error Handling:** Retry and fallback support for temporary Gemini API failures.
- 📱 **Interactive Interface:** User-friendly Streamlit application.

## 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| Python | Backend development |
| Streamlit | Web application interface |
| Google Gemini API | AI-powered food image analysis |
| Pandas | Data processing |
| Plotly | Interactive visualisations |
| SQLite / PostgreSQL | Database management |
| SQLAlchemy | Database operations |
| ReportLab | PDF report generation |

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
│
└── .streamlit/
    └── secrets.toml
```

## ⚙️ Installation & Setup

**1. Clone the repository**

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd nutrivision
```

**2. Create a virtual environment**

```bash
python -m venv .venv
```

**3. Activate the environment**

Windows:

```bash
.venv\Scripts\activate
```

**4. Install dependencies**

```bash
pip install -r requirements.txt
```

**5. Configure Gemini API key**

Create `.streamlit/secrets.toml`:

```toml
GEMINI_API_KEY = "YOUR_GEMINI_API_KEY"
```

Keep this file private. Never upload your API key to GitHub.

**6. Run the application**

```bash
python -m streamlit run app.py
```

## 🌐 Deployment

The application is deployed using **Streamlit Community Cloud**.

1. Push the project to GitHub.
2. Connect the repository to Streamlit Community Cloud.
3. Select `app.py` as the main application file.
4. Configure your Gemini API key in Streamlit Secrets.
5. Deploy the application.

GitHub updates can trigger automatic redeployment.

## 🔐 Privacy & Security

- Individual user data is separated by user ID.
- Passwords are stored using salted PBKDF2 hashes.
- API credentials are managed through secrets.
- Database operations maintain user-specific records.

## ⚠️ Disclaimer

Nutrition values generated through AI image recognition are estimates and may not represent exact ingredients, portion sizes or calories. Users should verify nutritional information independently.

NutriVision AI is an educational and personal nutrition-tracking application, not a medical diagnostic tool or substitute for professional dietary advice.

## 👩‍💻 Developer

**Simi Dubey**

B.Sc. Data Science Student | AI & Machine Learning Enthusiast

GitHub: https://github.com/simidubey29

---

⭐ If you find NutriVision AI useful, consider starring the repository!
