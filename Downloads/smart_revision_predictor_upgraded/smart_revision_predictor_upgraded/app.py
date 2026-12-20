from datetime import date, datetime, timedelta
from pathlib import Path
import sqlite3

import pandas as pd
import plotly.express as px
import streamlit as st

from model.forgetting_model import predict_revision

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "data" / "revision_history.db"

st.set_page_config(page_title="Smart Revision Predictor", page_icon="🧠", layout="wide")
st.markdown("""
<style>
.block-container {max-width: 1380px; padding-top: 1.4rem; padding-bottom: 3rem;}
.hero {padding: 1.5rem 1.7rem; border: 1px solid rgba(130,140,160,.25); border-radius: 18px;
background: linear-gradient(120deg, rgba(99,102,241,.20), rgba(16,185,129,.10)); margin-bottom: 1.1rem;}
.hero h1 {margin:0; font-size:2rem;}
.hero p {margin:.4rem 0 0; opacity:.78;}
.kpi {padding:1rem; border:1px solid rgba(130,140,160,.25); border-radius:14px; min-height:105px;}
.kpi-label {font-size:.85rem; opacity:.7;}
.kpi-value {font-size:1.65rem; font-weight:750;}
.small-muted {opacity:.7; font-size:.88rem;}
</style>
""", unsafe_allow_html=True)

def db():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            topic TEXT NOT NULL,
            difficulty TEXT NOT NULL,
            studied_on TEXT NOT NULL,
            duration_minutes INTEGER NOT NULL,
            revision_count INTEGER NOT NULL,
            quiz_score INTEGER,
            confidence TEXT,
            memory_percent REAL NOT NULL,
            next_revision TEXT NOT NULL,
            advice TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)
    conn.commit()
    return conn

def save_session(row):
    conn=db()
    conn.execute("""INSERT INTO sessions
    (topic,difficulty,studied_on,duration_minutes,revision_count,quiz_score,confidence,memory_percent,next_revision,advice,created_at)
    VALUES (?,?,?,?,?,?,?,?,?,?,?)""", row)
    conn.commit()
    conn.close()

def load_history():
    conn=db()
    df=pd.read_sql_query("SELECT * FROM sessions ORDER BY id DESC", conn)
    conn.close()
    return df

def kpi(label, value, caption=""):
    st.markdown(f'<div class="kpi"><div class="kpi-label">{label}</div><div class="kpi-value">{value}</div><div class="small-muted">{caption}</div></div>', unsafe_allow_html=True)

if "last_prediction" not in st.session_state:
    st.session_state.last_prediction = None

with st.sidebar:
    st.markdown("## 🧠 Smart Revision")
    st.caption("Study smarter. Revise at the right time.")
    page=st.radio("Navigation", ["Predict & Plan", "My Revision History", "Analytics", "How it works"], label_visibility="collapsed")
    st.divider()
    st.caption("Enter your actual study duration. There is no preset maximum number of hours.")

if page == "Predict & Plan":
    st.markdown('<div class="hero"><h1>Smart Revision Predictor</h1><p>Estimate memory retention and plan your next revision using your study duration, revision history and quiz performance.</p></div>', unsafe_allow_html=True)
    st.markdown("### Enter your study details")
    with st.form("predict_form"):
        c1,c2=st.columns(2)
        with c1:
            topic=st.text_input("Topic name", placeholder="e.g. Python functions")
            difficulty=st.selectbox("Topic difficulty", ["Easy","Medium","Hard"])
            studied_on=st.date_input("When did you last study this topic?", value=date.today(), max_value=date.today())
            revision_count=st.number_input("How many times have you revised it?", min_value=0, value=1, step=1, help="No fixed upper limit.")
        with c2:
            st.markdown("**Study duration**")
            hcol,mcol=st.columns(2)
            with hcol:
                hours=st.number_input("Hours", min_value=0, value=1, step=1, help="Enter any non-negative number of hours.")
            with mcol:
                minutes=st.number_input("Extra minutes", min_value=0, max_value=59, value=0, step=1, help="Enter 0 to 59 minutes.")
            st.caption(f"Total study time: **{int(hours)*60+int(minutes)} minutes** ({int(hours)}h {int(minutes)}m)")
            quiz_score=st.number_input("Latest quiz / self-test score (%)", min_value=0, max_value=100, value=70, step=1)
            confidence=st.select_slider("How confident do you feel?", options=["Very low","Low","Medium","High","Very high"], value="Medium")
        submitted=st.form_submit_button("Predict memory & plan revision", type="primary", use_container_width=True)

    if submitted:
        if not topic.strip():
            st.error("Please enter a topic name.")
        elif int(hours)*60+int(minutes) <= 0:
            st.error("Study duration must be greater than zero.")
        else:
            duration=int(hours)*60+int(minutes)
            days_ago=(date.today()-studied_on).days
            prediction=predict_revision(
                difficulty=difficulty, study_minutes=duration, revision_count=int(revision_count),
                days_since_study=days_ago, quiz_score=int(quiz_score), confidence=confidence
            )
            next_date=date.today()+timedelta(days=prediction["interval_days"])
            advice=prediction["advice"]
            row=(topic.strip(),difficulty,studied_on.isoformat(),duration,int(revision_count),int(quiz_score),
                 confidence,prediction["memory_percent"],next_date.isoformat(),advice,datetime.now().isoformat(timespec="seconds"))
            save_session(row)
            st.session_state.last_prediction={**prediction,"topic":topic.strip(),"next_date":next_date,
                                              "duration":duration,"days_ago":days_ago}
    if st.session_state.last_prediction:
        p=st.session_state.last_prediction
        st.divider()
        st.markdown("### Your revision plan")
        a,b,c=st.columns(3)
        with a: kpi("Estimated memory",f'{p["memory_percent"]:.0f}%',"Rule-based learning estimate")
        with b: kpi("Next revision",p["next_date"].strftime("%d %b %Y"),f'In {p["interval_days"]} day(s)')
        with c: kpi("Study duration",f'{p["duration"]//60}h {p["duration"]%60}m',f'{p["duration"]} total minutes')
        if p["memory_percent"]>=75: st.success(f'Memory status: {p["level"]}. {p["advice"]}')
        elif p["memory_percent"]>=45: st.warning(f'Memory status: {p["level"]}. {p["advice"]}')
        else: st.error(f'Memory status: {p["level"]}. {p["advice"]}')
        st.info("This is a study-planning estimate, not a scientifically validated measurement of your actual memory.")
        st.markdown("**Suggested revision routine**")
        st.write(p["routine"])
        st.markdown("**Tip:** Try active recall first, then solve 3–5 questions without looking at your notes.")

elif page == "My Revision History":
    st.markdown('<div class="hero"><h1>My Revision History</h1><p>Every prediction is saved in this app database.</p></div>', unsafe_allow_html=True)
    df=load_history()
    if df.empty:
        st.info("No saved study sessions yet. Add your first prediction from Predict & Plan.")
    else:
        view=df[["created_at","topic","difficulty","duration_minutes","revision_count","quiz_score","memory_percent","next_revision","advice"]].copy()
        view["duration"]=" "
        view["duration"]=view["duration_minutes"].apply(lambda x:f"{int(x)//60}h {int(x)%60}m")
        view=view.drop(columns=["duration_minutes"])
        st.dataframe(view, use_container_width=True, hide_index=True)
        st.download_button("Download history CSV",df.to_csv(index=False).encode("utf-8"),"revision_history.csv","text/csv")
        topic_options=sorted(df["topic"].unique().tolist())
        selected=st.selectbox("Filter topic",["All topics"]+topic_options)
        if selected!="All topics": df=df[df["topic"]==selected]
        if st.button("Delete all saved history", type="secondary"):
            conn=db(); conn.execute("DELETE FROM sessions"); conn.commit(); conn.close(); st.rerun()

elif page == "Analytics":
    st.markdown('<div class="hero"><h1>Study Analytics</h1><p>See your study patterns and revision progress.</p></div>', unsafe_allow_html=True)
    df=load_history()
    if df.empty:
        st.info("Your charts will appear after you save a few study predictions.")
    else:
        c1,c2,c3=st.columns(3)
        with c1: kpi("Study sessions",len(df),"Saved records")
        with c2: kpi("Total study time",f'{int(df.duration_minutes.sum())//60}h {int(df.duration_minutes.sum())%60}m',"Across saved sessions")
        with c3: kpi("Average quiz score",f'{df.quiz_score.mean():.1f}%',"Self-test performance")
        by_topic=df.groupby("topic",as_index=False).agg(study_minutes=("duration_minutes","sum"),sessions=("id","count"))
        fig=px.bar(by_topic,x="topic",y="study_minutes",hover_data=["sessions"],title="Study time by topic")
        st.plotly_chart(fig,use_container_width=True)
        timeline=df.copy()
        timeline["created_at"]=pd.to_datetime(timeline["created_at"])
        timeline=timeline.sort_values("created_at")
        fig2=px.line(timeline,x="created_at",y="memory_percent",markers=True,title="Estimated memory trend")
        st.plotly_chart(fig2,use_container_width=True)
        fig3=px.bar(df,x="topic",y="quiz_score",color="difficulty",title="Quiz scores by topic")
        st.plotly_chart(fig3,use_container_width=True)

else:
    st.markdown('<div class="hero"><h1>How it works</h1><p>Understand what goes into your revision recommendation.</p></div>', unsafe_allow_html=True)
    st.markdown("""
    1. **Study duration:** Enter any number of hours plus 0–59 extra minutes. For example, 2 hours 45 minutes.
    2. **Time since study:** The app checks how many days have passed since the date you studied.
    3. **Revision count:** More successful revision sessions generally strengthen retention.
    4. **Quiz score:** A self-test score provides a signal of how well you can recall the topic.
    5. **Confidence:** Your own confidence is used as an additional planning signal.
    6. **Recommendation:** The app estimates a memory level and suggests a next revision interval.

    **More features**
    - Unlimited non-negative hour input and revision count.
    - Topic-wise saved history in SQLite.
    - CSV export.
    - Study analytics and progress charts.
    - Next-revision date and a practical revision routine.

    **Limitations:** This project is an educational planning tool. The estimate is heuristic and should not be treated as a clinical or scientifically validated memory score. SQLite on Render's free/ephemeral filesystem can reset during redeploys or restarts. Use a persistent disk or managed database if you need durable cloud history.
    """)
