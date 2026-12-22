import os, json, hashlib, hmac, secrets, io
from datetime import date, timedelta
import pandas as pd
import plotly.express as px
import streamlit as st
from PIL import Image
from dotenv import load_dotenv
load_dotenv()

from database import (init_db, create_user, get_user_by_login, get_user_by_id, add_meal, get_meals,
    delete_meal, add_water, get_water_total, get_water_entries, delete_water, get_settings,
    save_settings, add_weight, get_weights)
from nutrition import analyze_with_gemini, estimate_from_catalog, FOOD_CATALOG, generate_meal_ideas, ask_nutrition_assistant

st.set_page_config(page_title="NutriVision AI", page_icon="🥗", layout="wide", initial_sidebar_state="collapsed")
init_db()

st.markdown("""<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&display=swap');
html,body,[class*="css"]{font-family:'DM Sans',sans-serif}.block-container{padding-top:1.5rem;padding-bottom:3rem}
.hero{padding:1.4rem 1.6rem;border-radius:20px;background:linear-gradient(120deg,#103b32,#18785a);color:white;margin-bottom:1rem}
.hero h1{font-size:2.2rem;margin:0;font-weight:800}.hero p{opacity:.88;margin:.3rem 0 0}
div[data-testid="stMetric"]{background:rgba(90,150,120,.09);border:1px solid rgba(90,150,120,.16);padding:14px;border-radius:14px}
section[data-testid="stSidebar"]{border-right:1px solid rgba(128,128,128,.15)}
/* Mobile-friendly layout */
@media (max-width: 768px) {
  .block-container {padding: .8rem .85rem 2rem .85rem !important;}
  .hero {padding: 1rem 1.05rem; border-radius: 15px;}
  .hero h1 {font-size: 1.55rem; line-height: 1.25;}
  .hero p {font-size: .9rem;}
  h1 {font-size: 1.65rem !important;}
  h2 {font-size: 1.35rem !important;}
  h3 {font-size: 1.12rem !important;}
  div[data-testid="stMetric"] {padding: 10px; border-radius: 11px;}
  div[data-testid="stMetricValue"] {font-size: 1.25rem;}
  div[data-testid="stMetricLabel"] {font-size: .78rem;}
  div[data-testid="stButton"] > button,
  div[data-testid="stFormSubmitButton"] > button {min-height: 2.7rem; width: 100%;}
  div[data-testid="stFileUploader"] {width: 100%;}
  div[data-testid="stDataFrame"], div[data-testid="stTable"] {max-width: 100%; overflow-x: auto;}
  [data-testid="stHorizontalBlock"] {gap: .65rem !important;}
  .stPlotlyChart {width: 100%; overflow-x: auto;}
  section[data-testid="stSidebar"] {min-width: min(85vw, 320px);}
}
@media (max-width: 420px) {
  .block-container {padding-left: .65rem !important; padding-right: .65rem !important;}
  .hero h1 {font-size: 1.35rem;}
  div[data-testid="stMetricValue"] {font-size: 1.1rem;}
}
</style>""", unsafe_allow_html=True)

# PBKDF2 password hashing; no plaintext passwords are stored.
def hash_password(password, salt=None):
    salt = salt or secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), 310000).hex()
    return f"pbkdf2_sha256${salt}${digest}"

def verify_password(password, encoded):
    try:
        _, salt, expected = encoded.split("$", 2)
        actual = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), 310000).hex()
        return hmac.compare_digest(actual, expected)
    except Exception:
        return False

def auth_screen():
    st.markdown('<div class="hero"><h1>🥗 NutriVision AI</h1><p>Your personal AI-powered nutrition and wellness workspace.</p></div>', unsafe_allow_html=True)
    left, right = st.columns([1.05, 1], gap="large")
    with left:
        st.subheader("Welcome to your nutrition journey")
        st.write("Track meals, understand nutrition estimates, monitor hydration and explore trends in one private workspace.")
        st.markdown("- 📸 AI food photo analysis\n- 📊 Nutrition analytics\n- 💧 Hydration and weight logs\n- 🤖 AI meal ideas and assistant\n- 📄 Downloadable reports")
        st.caption("Nutrition values are estimates and should be reviewed before saving.")
    with right:
        login_tab, register_tab = st.tabs(["Sign in", "Create account"])
        with login_tab:
            with st.form("login_form"):
                login = st.text_input("Username or email")
                password = st.text_input("Password", type="password")
                submitted = st.form_submit_button("Sign in", type="primary", use_container_width=True)
            if submitted:
                user = get_user_by_login(login)
                if user and verify_password(password, user["password_hash"]):
                    st.session_state.user_id = user["id"]
                    st.session_state.username = user["username"]
                    st.rerun()
                else: st.error("Invalid username/email or password.")
        with register_tab:
            with st.form("register_form"):
                username = st.text_input("Username", max_chars=30)
                email = st.text_input("Email")
                p1 = st.text_input("Password", type="password")
                p2 = st.text_input("Confirm password", type="password")
                submitted = st.form_submit_button("Create account", type="primary", use_container_width=True)
            if submitted:
                import re, uuid
                if not re.fullmatch(r"[A-Za-z0-9_.-]{3,30}", username.strip()): st.error("Username must be 3–30 characters (letters, numbers, . _ -).")
                elif "@" not in email or "." not in email.rsplit("@",1)[-1]: st.error("Enter a valid email address.")
                elif len(p1) < 8: st.error("Use a password with at least 8 characters.")
                elif p1 != p2: st.error("Passwords do not match.")
                else:
                    try:
                        create_user(str(uuid.uuid4()), username.strip(), email.strip().lower(), hash_password(p1))
                        st.success("Account created. Sign in using your username or email.")
                    except Exception: st.error("That username or email may already be registered.")

if not st.session_state.get("user_id"):
    auth_screen(); st.stop()

user_id = st.session_state.user_id
user = get_user_by_id(user_id)
if not user:
    st.session_state.clear(); st.rerun()
username = user["username"]
settings = get_settings(user_id)
try:
    api_key = st.secrets["GEMINI_API_KEY"].strip()
except Exception:
    api_key = os.getenv("GEMINI_API_KEY", "").strip()

with st.sidebar:
    st.markdown("## 🥗 NutriVision AI")
    st.caption(f"Signed in as **{username}**")
    page = st.radio("Workspace", ["Dashboard", "Analyze a Meal", "Meal Calendar", "Water Tracker", "Nutrition Analytics", "AI Meal Planner", "AI Nutrition Assistant", "Weight Tracker", "PDF Reports", "Goals & Settings", "About"])
    st.divider()
    st.caption("🔒 Your records are scoped to your account.")
    if st.button("Sign out", use_container_width=True):
        for key in ["user_id", "username", "analysis_items", "meal_ideas", "chat_history"]: st.session_state.pop(key, None)
        st.rerun()

FIELDS = ["calories", "protein_g", "carbs_g", "fat_g", "fiber_g"]
def totals(items): return {k: round(sum(float(x.get(k,0) or 0) for x in items),1) for k in FIELDS}
def meals_for_day(day): return get_meals(user_id, day.isoformat(), day.isoformat())
def day_totals(day): return totals([i for r in meals_for_day(day) for i in r["items"]])
def nutrition_table(items):
    if items:
        df=pd.DataFrame(items); names={"food":"Food","portion_g":"Portion (g)","calories":"Calories (kcal)","protein_g":"Protein (g)","carbs_g":"Carbs (g)","fat_g":"Fat (g)","fiber_g":"Fiber (g)"}
        st.dataframe(df[[c for c in names if c in df]].rename(columns=names), use_container_width=True, hide_index=True)
def progress(label,current,goal,unit):
    pct=max(0,min(float(current)/max(float(goal),1),1)); st.write(f"**{label}:** {current:g} / {goal:g} {unit}"); st.progress(pct); st.caption(f"{pct*100:.0f}% of target")
def build_daily_frame(records):
    rows=[]
    for rec in records: rows.append({"Date":rec["meal_date"],**totals(rec["items"])})
    if not rows: return pd.DataFrame(columns=["Date"]+FIELDS)
    return pd.DataFrame(rows).groupby("Date",as_index=False)[FIELDS].sum()

def pdf_report(records, water_rows, weight_rows, start, end, goal):
    from reportlab.lib.pagesizes import A4
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
    from reportlab.lib import colors
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.lib.units import mm
    buf=io.BytesIO(); doc=SimpleDocTemplate(buf,pagesize=A4,rightMargin=16*mm,leftMargin=16*mm,topMargin=15*mm,bottomMargin=15*mm)
    styles=getSampleStyleSheet(); story=[Paragraph("NutriVision AI — Nutrition Summary",styles["Title"]),Paragraph(f"Period: {start} to {end} | Account: {username}",styles["Normal"]),Spacer(1,8)]
    all_items=[i for r in records for i in r["items"]]; total=totals(all_items); days=max(1,(end-start).days+1)
    data=[["Metric","Total / Average"],["Calories logged",f"{total['calories']:.0f} kcal"],["Protein",f"{total['protein_g']:.1f} g"],["Carbohydrates",f"{total['carbs_g']:.1f} g"],["Fat",f"{total['fat_g']:.1f} g"],["Fiber",f"{total['fiber_g']:.1f} g"],["Average calories / day",f"{total['calories']/days:.0f} kcal"],["Water entries",f"{sum(x['amount_ml'] for x in water_rows)} ml"]]
    table=Table(data,colWidths=[75*mm,75*mm]); table.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor("#176b50")),("TEXTCOLOR",(0,0),(-1,0),colors.white),("GRID",(0,0),(-1,-1),.4,colors.grey),("PADDING",(0,0),(-1,-1),7)])); story.extend([table,Spacer(1,12),Paragraph("Daily meal log",styles["Heading2"])])
    daily=build_daily_frame(records); rows=[["Date","Calories","Protein","Carbs","Fat"]]
    for _,r in daily.iterrows(): rows.append([str(r["Date"]),f"{r.calories:.0f}",f"{r.protein_g:.1f}",f"{r.carbs_g:.1f}",f"{r.fat_g:.1f}"])
    if len(rows)==1: rows.append(["No meal records", "—", "—", "—", "—"])
    t=Table(rows,repeatRows=1); t.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor("#dcefe6")),("GRID",(0,0),(-1,-1),.35,colors.grey),("PADDING",(0,0),(-1,-1),5)])); story.append(t)
    story += [Spacer(1,10),Paragraph("This report summarizes user-entered records and approximate AI estimates. It is not a medical assessment or treatment recommendation.",styles["Italic"])]
    doc.build(story); return buf.getvalue()

if page == "Dashboard":
    st.markdown(f'<div class="hero"><h1>Good to see you, {username}! 👋</h1><p>Your nutrition snapshot for {date.today().strftime("%A, %d %B %Y")}.</p></div>',unsafe_allow_html=True)
    day=date.today(); t=day_totals(day); water=get_water_total(user_id,day.isoformat()); rec=meals_for_day(day)
    a,b,c,d=st.columns(4); a.metric("Calories",f"{t['calories']:.0f} kcal",f"Target {settings['calorie_goal']:.0f}"); b.metric("Protein",f"{t['protein_g']:.1f} g",f"Target {settings['protein_goal']:.0f} g"); c.metric("Water",f"{water} ml",f"Target {settings['water_goal']:.0f} ml"); d.metric("Meals",len(rec))
    x,y=st.columns(2)
    with x: st.subheader("Daily goal progress"); progress("Calories",t["calories"],settings["calorie_goal"],"kcal"); progress("Protein",t["protein_g"],settings["protein_goal"],"g"); progress("Carbs",t["carbs_g"],settings["carbs_goal"],"g")
    with y: st.subheader("Hydration"); progress("Water",water,settings["water_goal"],"ml"); st.caption("Log water from the Water Tracker page.")
    st.subheader("Last 7 days")
    records=get_meals(user_id,(day-timedelta(days=6)).isoformat(),day.isoformat()); daily=build_daily_frame(records)
    if not daily.empty: st.plotly_chart(px.bar(daily,x="Date",y="calories",title="Daily calorie intake",markers=True),use_container_width=True)
    else: st.info("Start logging meals to see your weekly dashboard.")
    if rec:
        st.subheader("Today's meals")
        for r in rec: st.write(f"**{r['meal_type']}** · {r['total_calories']:.0f} kcal · {r['notes'] or 'No notes'}")

elif page == "Analyze a Meal":
    st.subheader("📸 Food photo analysis and manual logging")
    uploaded=st.file_uploader("Upload food photo",type=["jpg","jpeg","png","webp"])
    image=None
    if uploaded:
        try: image=Image.open(uploaded).convert("RGB"); st.image(image,caption="Uploaded meal",width=430)
        except Exception: st.error("Could not read this image. Please upload a valid image.")
    with st.form("analyze_form"):
        meal_type=st.selectbox("Meal type",["Breakfast","Lunch","Dinner","Snack"]); meal_date=st.date_input("Meal date",date.today()); notes=st.text_input("Notes (optional)")
        analyze=st.form_submit_button("✨ Analyze photo with Gemini",type="primary",disabled=image is None or not api_key)
    if not api_key: st.info("Gemini key is not configured. You can still add foods manually below.")
    if analyze and image:
        try:
            with st.spinner("Analyzing food photo..."): st.session_state.analysis_items=analyze_with_gemini(image,api_key)
            st.success("Estimates ready. Review before saving.")
        except Exception as e: st.error(f"Photo analysis failed: {e}")
    if st.session_state.get("analysis_items"):
        st.markdown("#### Review AI estimates")
        edited=[]
        for i,item in enumerate(st.session_state.analysis_items):
            with st.expander(f"{item['food']} · {item['portion_g']} g",expanded=True):
                c1,c2=st.columns(2); food=c1.text_input("Food",item["food"],key=f"af{i}"); portion=c2.number_input("Portion (g)",1.0,3000.0,float(item["portion_g"]),key=f"ap{i}")
                vals={}
                for k in FIELDS:
                    vals[k]=c1.number_input(k.replace("_g"," (g)").title(),min_value=0.0,value=float(item.get(k,0)),key=f"av{i}{k}")
                edited.append({"food":food,"portion_g":portion,**vals})
        if st.button("Save analyzed meal",type="primary"):
            add_meal(user_id,meal_date.isoformat(),meal_type,edited,notes); st.session_state.pop("analysis_items",None); st.success("Meal saved to your private diary."); st.rerun()
    st.divider(); st.markdown("#### Manual food entry")
    with st.form("manual_food"):
        food=st.selectbox("Food from reference catalog",list(FOOD_CATALOG)); grams=st.number_input("Portion (g)",min_value=1.0,max_value=3000.0,value=100.0,step=10.0); mt=st.selectbox("Meal",["Breakfast","Lunch","Dinner","Snack"],key="manual_mt"); md=st.date_input("Date",date.today(),key="manual_md"); note=st.text_input("Notes",key="manual_note")
        if st.form_submit_button("Add food to diary"):
            add_meal(user_id,md.isoformat(),mt,[estimate_from_catalog(food,grams)],note); st.success("Food added."); st.rerun()

elif page == "Meal Calendar":
    st.subheader("📅 Meal history calendar")
    selected=st.date_input("Choose a date",date.today(),key="calendar_date"); records=meals_for_day(selected); total=totals([i for r in records for i in r["items"]])
    a,b,c=st.columns(3); a.metric("Calories",f"{total['calories']:.0f} kcal"); b.metric("Meals",len(records)); c.metric("Protein",f"{total['protein_g']:.1f} g")
    if records:
        for rec in records:
            with st.expander(f"{rec['meal_type']} · {rec['total_calories']:.0f} kcal · {rec['created_at']}"):
                nutrition_table(rec["items"]); st.caption(rec["notes"] or "No notes")
                if st.button("Delete this meal",key=f"delmeal{rec['id']}"):
                    delete_meal(user_id,rec["id"]); st.rerun()
    else: st.info("No meals logged for this date.")
    st.markdown("#### Recent 30-day calendar overview")
    recent=get_meals(user_id,(date.today()-timedelta(days=29)).isoformat(),date.today().isoformat()); daily=build_daily_frame(recent)
    if not daily.empty: st.plotly_chart(px.bar(daily,x="Date",y="calories",title="Calories logged by date"),use_container_width=True)

elif page == "Water Tracker":
    st.subheader("💧 Hydration tracker"); day=st.date_input("Date",date.today(),key="water_day"); total=get_water_total(user_id,day.isoformat()); progress("Water intake",total,settings["water_goal"],"ml")
    with st.form("water_add"):
        amount=st.selectbox("Add water",[150,200,250,300,350,500,750,1000],index=2,format_func=lambda x:f"{x} ml")
        if st.form_submit_button("Add water"): add_water(user_id,day.isoformat(),amount); st.rerun()
    entries=get_water_entries(user_id,day.isoformat())
    for e in entries:
        c1,c2=st.columns([4,1]); c1.write(f"{e['created_at']} · {e['amount_ml']} ml")
        if c2.button("Delete",key=f"dw{e['id']}"): delete_water(user_id,e["id"]); st.rerun()

elif page == "Nutrition Analytics":
    st.subheader("📊 Weekly and monthly nutrition analytics")
    period=st.radio("Period",["7 days","30 days","90 days","Custom"],horizontal=True)
    end=st.date_input("End date",date.today(),key="analytics_end")
    if period=="Custom": start=st.date_input("Start date",end-timedelta(days=29),key="analytics_start")
    else: start=end-timedelta(days={"7 days":6,"30 days":29,"90 days":89}[period])
    if start>end: st.error("Start date cannot be after end date.")
    else:
        records=get_meals(user_id,start.isoformat(),end.isoformat()); daily=build_daily_frame(records)
        if daily.empty: st.info("No meals in this date range yet.")
        else:
            total=totals([i for r in records for i in r["items"]]); a,b,c,d=st.columns(4); a.metric("Calories",f"{total['calories']:.0f}"); b.metric("Protein",f"{total['protein_g']:.1f} g"); c.metric("Carbs",f"{total['carbs_g']:.1f} g"); d.metric("Fat",f"{total['fat_g']:.1f} g")
            st.plotly_chart(px.line(daily,x="Date",y="calories",markers=True,title="Daily calorie trend"),use_container_width=True)
            st.plotly_chart(px.bar(daily,x="Date",y=["protein_g","carbs_g","fat_g"],barmode="group",title="Daily macro intake"),use_container_width=True)
            st.plotly_chart(px.pie(pd.DataFrame({"Nutrient":["Protein","Carbs","Fat"],"Grams":[total["protein_g"],total["carbs_g"],total["fat_g"]]}),names="Nutrient",values="Grams",hole=.48,title="Macro distribution"),use_container_width=True)
            st.dataframe(daily,use_container_width=True,hide_index=True); st.download_button("Download analytics CSV",daily.to_csv(index=False).encode(),"nutrivision_analytics.csv","text/csv")

elif page == "AI Meal Planner":
    st.subheader("🍽️ AI personalized meal planner")
    with st.form("planner"):
        ingredients=st.text_area("Ingredients available",placeholder="Rice, dal, paneer, spinach, tomato..."); preference=st.selectbox("Preference",["Balanced","Vegetarian","High protein","Quick and simple","Budget friendly","Indian meals"]); allergies=st.text_input("Allergies or ingredients to avoid (optional)"); meals_count=st.select_slider("Number of ideas",[1,2,3,4,5],value=3)
        go=st.form_submit_button("Generate meal ideas",type="primary")
    if go:
        if not ingredients.strip():
            st.warning("Please enter ingredients.")
        else:
            try:
                with st.spinner("Creating meal ideas..."):
                    st.session_state.meal_ideas = generate_meal_ideas(api_key, ingredients, preference, allergies, meals_count)
            except Exception as e:
                st.error(f"Could not generate ideas: {e}")
    meal_ideas = st.session_state.get("meal_ideas", [])
    if meal_ideas and meal_ideas[0].get("generation_source") == "offline":
        st.warning("Gemini is temporarily unavailable, so these meal ideas were generated using the built-in offline recipe fallback. Try again later for AI-generated ideas.")
        if meal_ideas[0].get("fallback_reason"):
            st.caption(meal_ideas[0]["fallback_reason"])
    elif meal_ideas:
        st.success("Meal ideas generated with Gemini.")
    for idea in meal_ideas:
        with st.container(border=True):
            st.markdown(f"### {idea.get('name','Meal idea')}")
            st.write("Ingredients: " + ", ".join(idea.get("ingredients", [])))
            for i, step in enumerate(idea.get("steps", []), 1):
                st.write(f"{i}. {step}")
            if idea.get("estimated_calories") is not None:
                st.caption(f"Approx. {idea['estimated_calories']} kcal (AI estimate; verify portions)")
            st.caption(idea.get("note", "Check ingredients and portions yourself."))

elif page == "AI Nutrition Assistant":
    st.subheader("🤖 AI Nutrition Assistant")
    st.caption("Ask general questions about food, ingredients, nutrition labels and meal ideas. Not for diagnosis or treatment.")
    if "chat_history" not in st.session_state: st.session_state.chat_history=[]
    for msg in st.session_state.chat_history:
        with st.chat_message(msg["role"]): st.markdown(msg["content"])
    prompt=st.chat_input("Ask about food or nutrition...")
    if prompt:
        st.session_state.chat_history.append({"role":"user","content":prompt})
        with st.chat_message("user"): st.markdown(prompt)
        with st.chat_message("assistant"):
            if not api_key: answer="Please configure GEMINI_API_KEY to enable the AI assistant."
            else:
                try: answer=ask_nutrition_assistant(api_key,prompt)
                except Exception as e: answer=f"I couldn't generate a response: {e}"
            st.markdown(answer)
        st.session_state.chat_history.append({"role":"assistant","content":answer})
    if st.button("Clear chat"): st.session_state.chat_history=[]; st.rerun()

elif page == "Weight Tracker":
    st.subheader("⚖️ Personal progress log")
    with st.form("weight_form"):
        wd=st.date_input("Date",date.today()); weight=st.number_input("Weight (kg)",min_value=1.0,max_value=500.0,value=60.0,step=.1)
        if st.form_submit_button("Save weight"): add_weight(user_id,wd.isoformat(),weight); st.success("Entry saved."); st.rerun()
    weights=get_weights(user_id,(date.today()-timedelta(days=365)).isoformat(),date.today().isoformat())
    if weights:
        wdf=pd.DataFrame(weights); st.plotly_chart(px.line(wdf,x="log_date",y="weight_kg",markers=True,title="Weight trend"),use_container_width=True); st.dataframe(wdf[["log_date","weight_kg"]],use_container_width=True,hide_index=True)
    st.caption("Weight tracking is optional. Trends can fluctuate and are not a standalone measure of health.")

elif page == "PDF Reports":
    st.subheader("📄 Download nutrition report")
    end=st.date_input("Report end date",date.today(),key="pdf_end"); start=st.date_input("Report start date",end-timedelta(days=6),key="pdf_start")
    if start>end: st.error("Start date cannot be after end date.")
    else:
        records=get_meals(user_id,start.isoformat(),end.isoformat()); water_rows=[]
        for offset in range((end-start).days+1): water_rows.extend(get_water_entries(user_id,(start+timedelta(days=offset)).isoformat()))
        weights=get_weights(user_id,start.isoformat(),end.isoformat())
        st.write(f"Found {len(records)} meal records and {len(water_rows)} water entries.")
        if st.button("Generate PDF report",type="primary"):
            try: st.download_button("Download PDF",pdf_report(records,water_rows,weights,start,end,settings),file_name=f"nutrivision_report_{start}_{end}.pdf",mime="application/pdf")
            except Exception as e: st.error(f"PDF generation failed: {e}")


elif page == "Goals & Settings":
    st.subheader("🎯 Personal goals")

    with st.form("goals"):
        c1, c2 = st.columns(2)

        calorie = c1.number_input(
            "Daily calorie target (kcal)",
            min_value=500,
            max_value=6000,
            value=int(settings.get("calorie_goal") or 2000),
            step=50
        )

        protein = c2.number_input(
            "Protein target (g)",
            min_value=10,
            max_value=300,
            value=int(settings.get("protein_goal") or 50),
            step=5
        )

        carbs = c1.number_input(
            "Carbohydrate target (g)",
            min_value=10,
            max_value=800,
            value=int(settings.get("carbs_goal") or 250),
            step=10
        )

        fat = c2.number_input(
            "Fat target (g)",
            min_value=10,
            max_value=250,
            value=int(settings.get("fat_goal") or 65),
            step=5
        )

        water = c1.number_input(
            "Water target (ml)",
            min_value=250,
            max_value=7000,
            value=int(settings.get("water_goal") or 2000),
            step=250
        )

        submitted = st.form_submit_button(
            "💾 Save Goals",
            use_container_width=True
        )

        if submitted:
            try:
                save_settings({
                    "calorie_goal": calorie,
                    "protein_goal": protein,
                    "carbs_goal": carbs,
                    "fat_goal": fat,
                    "water_goal": water
                })

                st.success("✅ Your goals have been saved successfully!")
                st.rerun()

            except Exception as e:
                st.error(f"Unable to save goals: {e}")

else:
    st.subheader("About NutriVision AI")

    st.markdown("""
    NutriVision AI is a personal nutrition tracking and analytics application.

    **Technology:** Python, Streamlit, Gemini multimodal AI, Pandas,
    Plotly, SQLAlchemy, SQLite/PostgreSQL and ReportLab.

    **Privacy:** Each account's meals, hydration logs, weight entries
    and goals are filtered by its unique user ID. Passwords are stored
    as salted PBKDF2 hashes. Use HTTPS in production and keep secrets
    in environment variables.

    **Accuracy and safety:** Food recognition, portion sizes and nutrient
    values are approximate. Photos cannot reliably reveal exact weight,
    cooking oil, hidden ingredients or sauces. Review estimates.
    This app is not medical advice, a diagnostic tool or a substitute
    for a registered dietitian. Do not rely on it for allergy safety
    or disease-specific diets.
    """)
