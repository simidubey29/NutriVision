
import os
from datetime import date, timedelta

import pandas as pd
import plotly.express as px
import streamlit as st
from PIL import Image
from dotenv import load_dotenv

from database import (
    init_db,
    add_meal,
    get_meals,
    delete_meal,
    add_water,
    get_water_total,
    get_water_entries,
    delete_water,
    get_settings,
    save_settings
)

from nutrition import (
    analyze_with_gemini,
    estimate_from_catalog,
    FOOD_CATALOG,
    generate_meal_ideas
)


# =========================================================
# 1. CONFIGURATION
# =========================================================

load_dotenv()

st.set_page_config(
    page_title="NutriVision AI",
    page_icon="🥗",
    layout="wide"
)

# =====================================================
# NUTRIVISION AI - PREMIUM UI DESIGN
# =====================================================

st.markdown("""
<style>

/* Import modern font */
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Outfit:wght@400;500;600;700;800&display=swap');

:root {
    --bg: #080f17;
    --surface: #111e29;
    --surface2: #172a35;
    --green: #10d6a0;
    --mint: #8bf5cf;
    --text: #f0fdf9;
    --muted: #91a9a8;
}

/* MAIN BACKGROUND */
.stApp {
    background:
        radial-gradient(ellipse at 10% 0%, rgba(16,214,160,.12), transparent 35%),
        radial-gradient(ellipse at 90% 30%, rgba(20,184,166,.09), transparent 35%),
        linear-gradient(145deg, #080f17, #0c1923 60%, #0a1b20);
    color: var(--text);
    font-family: 'DM Sans', sans-serif;
}

/* MAIN CONTAINER */
.block-container {
    max-width: 1450px;
    padding-top: 2rem;
    padding-bottom: 4rem;
}

/* HEADINGS */
h1, h2, h3 {
    font-family: 'Outfit', sans-serif !important;
    color: #e8fff7 !important;
    letter-spacing: -0.7px;
}

h1 {
    font-size: 2.6rem !important;
    font-weight: 800 !important;
}

h2 {
    font-size: 1.8rem !important;
}

h3 {
    font-size: 1.25rem !important;
    color: #8bf5cf !important;
}

/* TEXT */
p, label, .stMarkdown {
    color: #c3d8d5;
}

/* SIDEBAR */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #101f2a, #09151e);
    border-right: 1px solid rgba(139,245,207,.13);
}

section[data-testid="stSidebar"] > div {
    padding-top: 2rem;
}

section[data-testid="stSidebar"] * {
    color: #d8eee8;
}

/* SIDEBAR RADIO / NAVIGATION */
section[data-testid="stSidebar"] [data-testid="stRadio"] label {
    background: rgba(255,255,255,.025);
    border-radius: 10px;
    padding: 8px;
    transition: .25s;
}

section[data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
    background: rgba(16,214,160,.13);
}

/* BUTTONS */
.stButton > button,
.stDownloadButton > button {
    background: linear-gradient(135deg, #10d6a0, #079b79);
    color: #031a14 !important;
    border: 1px solid rgba(139,245,207,.3);
    border-radius: 12px;
    font-weight: 800;
    padding: .65rem 1.2rem;
    transition: all .3s ease;
    box-shadow: 0 4px 15px rgba(16,214,160,.12);
}

.stButton > button:hover,
.stDownloadButton > button:hover {
    background: linear-gradient(135deg, #8bf5cf, #10d6a0);
    transform: translateY(-3px);
    box-shadow: 0 8px 25px rgba(16,214,160,.3);
    border-color: #8bf5cf;
}

/* INPUT FIELDS */
.stTextInput input,
.stNumberInput input,
.stDateInput input,
.stTextArea textarea {
    background: #142631 !important;
    color: #ffffff !important;
    border: 1px solid #2c4650 !important;
    border-radius: 12px !important;
}

.stTextInput input:focus,
.stNumberInput input:focus,
.stTextArea textarea:focus {
    border-color: #10d6a0 !important;
    box-shadow: 0 0 0 2px rgba(16,214,160,.13) !important;
}

/* SELECT BOX */
.stSelectbox div[data-baseweb="select"] > div,
.stMultiSelect div[data-baseweb="select"] > div {
    background: #142631;
    border: 1px solid #2c4650;
    border-radius: 12px;
    color: white;
}

/* METRIC CARDS */
[data-testid="stMetric"] {
    background: linear-gradient(145deg, #162b35, #10232d);
    padding: 22px 20px;
    border-radius: 18px;
    border: 1px solid rgba(139,245,207,.15);
    box-shadow: 0 10px 30px rgba(0,0,0,.20);
    transition: all .3s ease;
}

[data-testid="stMetric"]:hover {
    transform: translateY(-5px);
    border-color: #10d6a0;
    box-shadow: 0 12px 35px rgba(16,214,160,.12);
}

[data-testid="stMetricLabel"] {
    color: #91aaa5 !important;
    font-weight: 600;
}

[data-testid="stMetricValue"] {
    color: #8bf5cf !important;
    font-family: 'Outfit', sans-serif;
    font-weight: 800;
}

/* TABS */
.stTabs [data-baseweb="tab-list"] {
    background: #101f29;
    border: 1px solid #243c46;
    border-radius: 14px;
    padding: 6px;
    gap: 7px;
}

.stTabs [data-baseweb="tab"] {
    background: transparent;
    border-radius: 10px;
    color: #9ebbb4;
    font-weight: 600;
    padding: 10px 18px;
}

.stTabs [aria-selected="true"] {
    background: linear-gradient(135deg,#087e61,#10b88c) !important;
    color: white !important;
}

/* FILE UPLOADER */
[data-testid="stFileUploader"] {
    background: linear-gradient(145deg,#142b34,#10212c);
    border: 1.5px dashed #10d6a0;
    border-radius: 18px;
    padding: 18px;
    transition: .3s;
}

[data-testid="stFileUploader"]:hover {
    border-color: #8bf5cf;
    box-shadow: 0 0 22px rgba(16,214,160,.12);
}

/* EXPANDERS */
[data-testid="stExpander"] {
    background: #12232d;
    border: 1px solid #29434a;
    border-radius: 14px;
    overflow: hidden;
}

[data-testid="stExpander"] summary {
    color: #8bf5cf !important;
    font-weight: 700;
}

/* PROGRESS BAR */
.stProgress > div > div > div {
    background: linear-gradient(90deg,#059669,#10d6a0,#8bf5cf);
    border-radius: 20px;
}

.stProgress > div {
    background: #243a42;
    border-radius: 20px;
}

/* ALERTS */
[data-testid="stAlert"] {
    border-radius: 14px;
    border: 1px solid rgba(139,245,207,.2);
}

/* DATAFRAME */
[data-testid="stDataFrame"] {
    border: 1px solid #29434a;
    border-radius: 14px;
    overflow: hidden;
}

/* CHECKBOX */
.stCheckbox label {
    color: #c3e7dc !important;
}

/* RADIO BUTTON */
.stRadio label {
    color: #d3e9e3 !important;
}

/* DIVIDER */
hr {
    border-color: rgba(139,245,207,.13);
    margin: 1.5rem 0;
}

/* CUSTOM GLASS CARD */
.nutri-card {
    background: linear-gradient(145deg,
        rgba(25,53,63,.92),
        rgba(15,35,44,.94));
    border: 1px solid rgba(139,245,207,.19);
    border-radius: 20px;
    padding: 24px;
    box-shadow: 0 12px 35px rgba(0,0,0,.2);
    transition: all .3s ease;
}

.nutri-card:hover {
    transform: translateY(-4px);
    border-color: #10d6a0;
    box-shadow: 0 12px 35px rgba(16,214,160,.1);
}

/* CUSTOM BADGE */
.nutri-badge {
    display: inline-block;
    background: rgba(16,214,160,.12);
    color: #8bf5cf;
    padding: 6px 13px;
    border-radius: 30px;
    border: 1px solid rgba(16,214,160,.3);
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 1px;
}

/* SCROLLBAR */
::-webkit-scrollbar {
    width: 7px;
}

::-webkit-scrollbar-track {
    background: #08121b;
}

::-webkit-scrollbar-thumb {
    background: #176d58;
    border-radius: 20px;
}

/* FOOTER */
footer {
    visibility: hidden;
}

/* ANIMATIONS */
@keyframes fadeUp {
    from {
        opacity: 0;
        transform: translateY(15px);
    }
    to {
        opacity: 1;
        transform: translateY(0);
    }
}

.block-container {
    animation: fadeUp .6s ease-out;
}

/* MOBILE RESPONSIVE */
@media(max-width:768px) {
    h1 {
        font-size: 2rem !important;
    }

    .block-container {
        padding: 1rem;
    }

    [data-testid="stMetric"] {
        padding: 14px;
    }
}

</style>
""", unsafe_allow_html=True)

# =====================================================


init_db()

api_key = os.getenv("GEMINI_API_KEY", "").strip()

settings = get_settings()


# =========================================================
# 2. CUSTOM CSS
# =========================================================

st.markdown("""
<style>
.block-container {
    padding-top: 1.8rem;
}

.big-title {
    font-size: 2.35rem;
    font-weight: 850;
    letter-spacing: -1px;
}

.muted {
    color: #718096;
}

div[data-testid="stMetric"] {
    background: rgba(120,120,120,.07);
    padding: 14px;
    border-radius: 12px;
}
</style>
""", unsafe_allow_html=True)


st.markdown(
    '<div class="big-title">🥗 NutriVision AI</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<p class="muted">Your AI-powered food diary, hydration tracker and nutrition analytics workspace.</p>',
    unsafe_allow_html=True
)


# =========================================================
# 3. NAVIGATION
# =========================================================

page = st.sidebar.radio(
    "Navigate",
    [
        "Overview",
        "Analyze a Meal",
        "Food Diary",
        "Water Tracker",
        "Nutrition Analytics",
        "AI Meal Ideas",
        "Goals & Settings",
        "About"
    ]
)

st.sidebar.caption("Local-first app • SQLite storage")


# =========================================================
# 4. DATA NORMALIZATION
# =========================================================

def normalize_nutrition_item(item):
    """
    Converts Gemini/manual nutrition output into
    the format expected by database.py and app.py.
    """

    return {
        "food": str(
            item.get("food", item.get("food_name", "Unknown Food"))
        ),

        "portion_g": float(
            item.get(
                "portion_g",
                item.get("estimated_weight_g", 100)
            ) or 0
        ),

        "calories": float(item.get("calories", 0) or 0),

        "protein_g": float(item.get("protein_g", 0) or 0),

        "carbs_g": float(item.get("carbs_g", 0) or 0),

        "fat_g": float(item.get("fat_g", 0) or 0),

        "fiber_g": float(item.get("fiber_g", 0) or 0)
    }


def normalize_analysis(result):
    """
    Supports both:
    1. A single nutrition dictionary.
    2. A list of nutrition dictionaries.
    """

    if isinstance(result, dict):

        if isinstance(result.get("items"), list):
            result = result["items"]

        else:
            result = [result]

    if not isinstance(result, list):
        raise ValueError("Invalid food analysis response.")

    cleaned = []

    for item in result:

        if isinstance(item, dict):
            cleaned.append(normalize_nutrition_item(item))

    if not cleaned:
        raise ValueError("No food items were detected.")

    return cleaned


def normalize_meal_ideas(result):
    """
    Converts Gemini meal ideas into the format
    expected by the AI Meal Ideas page.
    """

    if isinstance(result, dict):
        ideas = result.get("ideas", [])

    elif isinstance(result, list):
        ideas = result

    else:
        ideas = []

    cleaned = []

    for idea in ideas:

        if not isinstance(idea, dict):
            continue

        ingredients = idea.get("ingredients", [])

        if isinstance(ingredients, str):
            ingredients = [
                x.strip()
                for x in ingredients.split(",")
                if x.strip()
            ]

        steps = idea.get(
            "steps",
            idea.get("preparation", [])
        )

        if isinstance(steps, str):
            steps = [
                x.strip()
                for x in steps.split("\n")
                if x.strip()
            ]

        cleaned.append({
            "name": idea.get(
                "name",
                idea.get("meal_name", "Meal idea")
            ),

            "ingredients": ingredients,

            "steps": steps,

            "note": idea.get(
                "note",
                idea.get("description", "")
            ),

            "calories": idea.get("calories", 0),

            "protein_g": idea.get("protein_g", 0),

            "carbs_g": idea.get("carbs_g", 0),

            "fat_g": idea.get("fat_g", 0)
        })

    return cleaned


# =========================================================
# 5. COMMON FUNCTIONS
# =========================================================

def totals(items):

    fields = [
        "calories",
        "protein_g",
        "carbs_g",
        "fat_g",
        "fiber_g"
    ]

    return {
        key: round(
            sum(float(x.get(key, 0) or 0) for x in items),
            1
        )
        for key in fields
    }


def nutrition_table(items):

    df = pd.DataFrame(items)

    if df.empty:
        return

    cols = [
        "food",
        "portion_g",
        "calories",
        "protein_g",
        "carbs_g",
        "fat_g",
        "fiber_g"
    ]

    df = df[
        [c for c in cols if c in df.columns]
    ].rename(columns={
        "food": "Food",
        "portion_g": "Portion (g)",
        "calories": "Calories (kcal)",
        "protein_g": "Protein (g)",
        "carbs_g": "Carbs (g)",
        "fat_g": "Fat (g)",
        "fiber_g": "Fiber (g)"
    })

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True
    )


def meals_for_day(day):
    return get_meals(
        day.isoformat(),
        day.isoformat()
    )


def day_totals(day):

    records = meals_for_day(day)

    return totals([
        item
        for record in records
        for item in record["items"]
    ])


def progress(label, current, goal, unit):

    pct = min(
        float(current) / max(float(goal), 1),
        1.0
    )

    st.write(
        f"**{label}:** {current:g} / {goal:g} {unit}"
    )

    st.progress(pct)

    st.caption(
        f"{pct * 100:.0f}% of your configured target"
    )


# =========================================================
# 6. OVERVIEW
# =========================================================

if page == "Overview":

    st.subheader(
        f"Good day! Here's your nutrition overview for "
        f"{date.today().strftime('%d %b %Y')}."
    )

    day = date.today()

    t = day_totals(day)

    water = get_water_total(day.isoformat())

    a, b, c, d = st.columns(4)

    a.metric(
        "Calories logged",
        f"{t['calories']:.0f} kcal",
        f"Goal {settings['calorie_goal']:.0f}"
    )

    b.metric(
        "Protein",
        f"{t['protein_g']:.1f} g",
        f"Goal {settings['protein_goal']:.0f} g"
    )

    c.metric(
        "Water",
        f"{water} ml",
        f"Goal {settings['water_goal']:.0f} ml"
    )

    d.metric(
        "Meals logged",
        len(meals_for_day(day))
    )

    st.markdown("#### Today's progress")

    left, right = st.columns(2)

    with left:

        progress(
            "Calories",
            t["calories"],
            settings["calorie_goal"],
            "kcal"
        )

        progress(
            "Protein",
            t["protein_g"],
            settings["protein_goal"],
            "g"
        )

    with right:

        progress(
            "Water",
            water,
            settings["water_goal"],
            "ml"
        )

        progress(
            "Carbohydrates",
            t["carbs_g"],
            settings["carbs_goal"],
            "g"
        )

    st.info(
        "Your dashboard reflects only entries you have recorded. "
        "It is not a complete dietary assessment if meals or drinks are missing."
    )


# =========================================================
# 7. ANALYZE A MEAL
# =========================================================

elif page == "Analyze a Meal":

    st.subheader("📸 Analyze a meal")

    st.write(
        "Upload a clear food photo. Gemini Vision suggests visible foods "
        "and approximate nutrition."
    )

    uploaded = st.file_uploader(
        "Food image",
        type=["jpg", "jpeg", "png", "webp"]
    )

    image = None

    if uploaded:

        try:

            image = Image.open(uploaded).convert("RGB")

            st.image(
                image,
                caption="Uploaded meal",
                width=460
            )

        except Exception as e:

            st.error(f"Could not open image: {e}")

    meal_type = st.selectbox(
        "Meal type",
        ["Breakfast", "Lunch", "Dinner", "Snack"]
    )

    meal_date = st.date_input(
        "Meal date",
        value=date.today()
    )

    notes = st.text_input(
        "Notes (optional)",
        placeholder="Homemade, ingredients, cooking method..."
    )

    if not api_key:

        st.warning(
            "Gemini API key not configured. Manual food entry remains available."
        )

    if uploaded and image is not None:

        if st.button(
            "✨ Analyze photo",
            type="primary",
            use_container_width=True
        ):

            if not api_key:

                st.error(
                    "Add GEMINI_API_KEY to your .env file and restart the app."
                )

            else:

                with st.spinner("Analyzing image..."):

                    try:

                        result = analyze_with_gemini(
                            image,
                            api_key
                        )

                        st.session_state["analysis_items"] = (
                            normalize_analysis(result)
                        )

                        st.success(
                            "Food suggestions generated. Please review them carefully."
                        )

                    except Exception as e:

                        st.error(
                            f"Image analysis failed: {e}"
                        )

                        st.caption(
                            "Check your PowerShell terminal for detailed Gemini error information."
                        )

    # Review AI estimates

    if st.session_state.get("analysis_items"):

        st.markdown(
            "#### Review and edit AI estimates"
        )

        edited = []

        for i, item in enumerate(
            st.session_state["analysis_items"]
        ):

            with st.expander(
                f"{item['food']} • estimated {item['portion_g']} g",
                expanded=True
            ):

                c1, c2 = st.columns(2)

                food = c1.text_input(
                    "Food name",
                    str(item["food"]),
                    key=f"f{i}"
                )

                portion = c2.number_input(
                    "Portion (g)",
                    1.0,
                    3000.0,
                    float(item["portion_g"]),
                    key=f"p{i}"
                )

                vals = {}

                for key, label, col in [
                    ("calories", "Calories (kcal)", c1),
                    ("protein_g", "Protein (g)", c2),
                    ("carbs_g", "Carbs (g)", c1),
                    ("fat_g", "Fat (g)", c2),
                    ("fiber_g", "Fiber (g)", c1)
                ]:

                    vals[key] = col.number_input(
                        label,
                        min_value=0.0,
                        value=float(item.get(key, 0)),
                        key=f"{key}{i}"
                    )

                edited.append({
                    "food": food,
                    "portion_g": portion,
                    **vals
                })

        nutrition_table(edited)

        t = totals(edited)

        a, b, c, d = st.columns(4)

        a.metric(
            "Calories",
            f"{t['calories']:.0f} kcal"
        )

        b.metric(
            "Protein",
            f"{t['protein_g']:.1f} g"
        )

        c.metric(
            "Carbs",
            f"{t['carbs_g']:.1f} g"
        )

        d.metric(
            "Fat",
            f"{t['fat_g']:.1f} g"
        )

        if st.button(
            "💾 Save meal to diary",
            type="primary"
        ):

            add_meal(
                meal_date.isoformat(),
                meal_type,
                edited,
                notes
            )

            del st.session_state["analysis_items"]

            st.success("Meal saved!")

            st.rerun()

    # Manual food entry

    st.divider()

    st.markdown("#### Manual food entry")

    food_name = st.selectbox(
        "Select a food",
        list(FOOD_CATALOG.keys())
    )

    grams = st.number_input(
        "Portion size (g)",
        1,
        2000,
        150,
        step=10
    )

    if st.button("Calculate manual nutrition"):

        try:

            result = estimate_from_catalog(
                food_name,
                grams
            )

            st.session_state["manual_item"] = (
                normalize_nutrition_item(result)
            )

        except Exception as e:

            st.error(str(e))

    if st.session_state.get("manual_item"):

        nutrition_table([
            st.session_state["manual_item"]
        ])

        if st.button("Save manual meal"):

            add_meal(
                meal_date.isoformat(),
                meal_type,
                [st.session_state["manual_item"]],
                notes
            )

            del st.session_state["manual_item"]

            st.success("Meal saved!")

            st.rerun()


# =========================================================
# 8. FOOD DIARY
# =========================================================

elif page == "Food Diary":

    st.subheader("📖 Food diary")

    selected = st.date_input(
        "Select date",
        date.today()
    )

    records = meals_for_day(selected)

    if not records:

        st.info(
            "No meals recorded for this date."
        )

    for rec in records:

        with st.expander(
            f"{rec['meal_type']} • {rec['created_at']} • "
            f"{rec['total_calories']:.0f} kcal"
        ):

            st.write(
                rec["notes"] or "No notes"
            )

            nutrition_table(rec["items"])

            if st.button(
                "Delete meal",
                key=f"dm{rec['id']}"
            ):

                delete_meal(rec["id"])

                st.rerun()

    if records:

        export_rows = []

        for rec in records:

            for item in rec["items"]:

                export_rows.append({
                    "date": rec["meal_date"],
                    "meal_type": rec["meal_type"],
                    **item,
                    "notes": rec["notes"]
                })

        csv = pd.DataFrame(
            export_rows
        ).to_csv(
            index=False
        ).encode("utf-8")

        st.download_button(
            "⬇️ Download this day's diary (CSV)",
            csv,
            file_name=f"nutrivision_{selected}.csv",
            mime="text/csv"
        )


# =========================================================
# 9. WATER TRACKER
# =========================================================

elif page == "Water Tracker":

    st.subheader("💧 Water tracker")

    selected = st.date_input(
        "Date",
        date.today(),
        key="water_date"
    )

    total_ml = get_water_total(
        selected.isoformat()
    )

    goal = settings["water_goal"]

    st.metric(
        "Water logged",
        f"{total_ml} ml",
        f"Target {goal:.0f} ml"
    )

    st.progress(
        min(total_ml / max(goal, 1), 1.0)
    )

    st.caption(
        f"{min(total_ml / max(goal, 1) * 100, 100):.0f}% of target reached"
    )

    with st.form("water_form"):

        amount = st.selectbox(
            "Add water",
            [150, 200, 250, 300, 500, 750],
            index=2,
            format_func=lambda x: f"{x} ml"
        )

        submitted = st.form_submit_button(
            "Add water"
        )

        if submitted:

            add_water(
                selected.isoformat(),
                amount
            )

            st.success(
                f"Added {amount} ml"
            )

            st.rerun()

    entries = get_water_entries(
        selected.isoformat()
    )

    if entries:

        st.markdown("#### Water entries")

        for entry in entries:

            c1, c2 = st.columns([4, 1])

            c1.write(
                f"{entry['created_at']} — {entry['amount_ml']} ml"
            )

            if c2.button(
                "Delete",
                key=f"dw{entry['id']}"
            ):

                delete_water(entry["id"])

                st.rerun()


# =========================================================
# 10. NUTRITION ANALYTICS
# =========================================================

elif page == "Nutrition Analytics":

    st.subheader("📈 Nutrition analytics")

    start = st.date_input(
        "From",
        date.today() - timedelta(days=6),
        key="analytics_start"
    )

    end = st.date_input(
        "To",
        date.today(),
        key="analytics_end"
    )

    if start > end:

        st.error(
            "Start date must not be after end date."
        )

    else:

        records = get_meals(
            start.isoformat(),
            end.isoformat()
        )

        if not records:

            st.info(
                "No meal data in this date range yet."
            )

        else:

            rows = []

            for rec in records:

                rows.append({
                    "Date": rec["meal_date"],
                    "Meal": rec["meal_type"],
                    **totals(rec["items"])
                })

            df = pd.DataFrame(rows)

            daily = df.groupby(
                "Date",
                as_index=False
            )[
                [
                    "calories",
                    "protein_g",
                    "carbs_g",
                    "fat_g",
                    "fiber_g"
                ]
            ].sum()

            overall = totals([
                item
                for rec in records
                for item in rec["items"]
            ])

            a, b, c, d = st.columns(4)

            a.metric(
                "Total calories",
                f"{overall['calories']:.0f} kcal"
            )

            b.metric(
                "Protein",
                f"{overall['protein_g']:.1f} g"
            )

            c.metric(
                "Carbs",
                f"{overall['carbs_g']:.1f} g"
            )

            d.metric(
                "Fat",
                f"{overall['fat_g']:.1f} g"
            )

            st.plotly_chart(
                px.line(
                    daily,
                    x="Date",
                    y="calories",
                    markers=True,
                    title="Daily calorie trend"
                ),
                use_container_width=True
            )

            macros = pd.DataFrame({
                "Nutrient": [
                    "Protein",
                    "Carbs",
                    "Fat"
                ],
                "Grams": [
                    overall["protein_g"],
                    overall["carbs_g"],
                    overall["fat_g"]
                ]
            })

            st.plotly_chart(
                px.pie(
                    macros,
                    names="Nutrient",
                    values="Grams",
                    hole=.45,
                    title="Macronutrient breakdown"
                ),
                use_container_width=True
            )

            st.plotly_chart(
                px.bar(
                    daily,
                    x="Date",
                    y=[
                        "protein_g",
                        "carbs_g",
                        "fat_g"
                    ],
                    barmode="group",
                    title="Daily macronutrients"
                ),
                use_container_width=True
            )

            st.dataframe(
                daily,
                use_container_width=True,
                hide_index=True
            )

            st.download_button(
                "Export selected period (CSV)",
                daily.to_csv(
                    index=False
                ).encode("utf-8"),
                file_name="nutrivision_analytics.csv",
                mime="text/csv"
            )


# =========================================================
# 11. AI MEAL IDEAS
# =========================================================

elif page == "AI Meal Ideas":

    st.subheader("🍽️ AI meal ideas")

    st.write(
        "Ask Gemini for meal ideas based on ingredients you already have."
    )

    ingredients = st.text_area(
        "Available ingredients",
        placeholder="e.g. rice, tomato, onion, spinach, paneer"
    )

    preference = st.selectbox(
        "Style",
        [
            "Balanced",
            "Vegetarian",
            "High protein",
            "Quick and simple",
            "Budget friendly"
        ]
    )

    if st.button(
        "Generate meal ideas",
        type="primary"
    ):

        if not api_key:

            st.error(
                "Configure GEMINI_API_KEY in your .env file first."
            )

        elif not ingredients.strip():

            st.warning(
                "Enter at least one ingredient."
            )

        else:

            with st.spinner(
                "Generating meal ideas..."
            ):

                try:

                    result = generate_meal_ideas(
                        api_key,
                        ingredients,
                        preference
                    )

                    st.session_state["meal_ideas"] = (
                        normalize_meal_ideas(result)
                    )

                    if not st.session_state["meal_ideas"]:
                        st.warning("No meal ideas were returned.")

                except Exception as e:

                    st.error(
                        f"Could not generate ideas: {e}"
                    )

    for idea in st.session_state.get(
        "meal_ideas",
        []
    ):

        with st.container(border=True):

            st.markdown(
                f"**{idea.get('name', 'Meal idea')}**"
            )

            st.write(
                "Ingredients: "
                + ", ".join(idea.get("ingredients", []))
            )

            for n, step in enumerate(
                idea.get("steps", []),
                1
            ):

                st.write(
                    f"{n}. {step}"
                )

            st.caption(
                idea.get("note", "")
            )

            if idea.get("calories"):

                st.caption(
                    f"Approx. {idea['calories']} kcal | "
                    f"Protein: {idea['protein_g']} g | "
                    f"Carbs: {idea['carbs_g']} g | "
                    f"Fat: {idea['fat_g']} g"
                )

    st.caption(
        "AI-generated ideas may omit allergens or recipe details. "
        "Check ingredients and food safety yourself."
    )


# =========================================================
# 12. GOALS & SETTINGS
# =========================================================


elif page == "Goals & Settings":

    st.subheader("🎯 Personal goals")

    st.write(
        "Set your own tracking targets. These are configurable "
        "tracking goals, not medical prescriptions."
    )

    with st.form("goals"):

        c1, c2 = st.columns(2)

        calorie = c1.number_input(
            "Daily calorie target (kcal)",
            min_value=500.0,
            max_value=6000.0,
            value=float(settings["calorie_goal"]),
            step=50.0
        )

        protein = c2.number_input(
            "Protein target (g)",
            min_value=10.0,
            max_value=300.0,
            value=float(settings["protein_goal"]),
            step=5.0
        )

        carbs = c1.number_input(
            "Carbohydrate target (g)",
            min_value=10.0,
            max_value=800.0,
            value=float(settings["carbs_goal"]),
            step=10.0
        )

        fat = c2.number_input(
            "Fat target (g)",
            min_value=10.0,
            max_value=250.0,
            value=float(settings["fat_goal"]),
            step=5.0
        )

        water = c1.number_input(
            "Water target (ml)",
            min_value=250.0,
            max_value=7000.0,
            value=float(settings["water_goal"]),
            step=250.0
        )

        if st.form_submit_button(
            "Save goals",
            type="primary"
        ):

            save_settings({
                "calorie_goal": calorie,
                "protein_goal": protein,
                "carbs_goal": carbs,
                "fat_goal": fat,
                "water_goal": water
            })

            st.success("Your goals have been saved.")

            st.rerun()
