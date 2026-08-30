import streamlit as st
import logging

st.set_page_config(page_title="Review Dashboard",layout="centered")


st.markdown("""
    <style>
        .stApp {
            background-color: #f4f6f9; /* Soft light gray-blue */
            color: #1e293b;
            font-family: 'Roboto',sans-serif;
        }
    
        [data-testid="stSidebar"] {
            background-color: #1e293b; /* Dark slate */
            color: white;
        }
    
        [data-testid="stSidebar"] .stMarkdown, 
        [data-testid="stSidebar"] label, 
        [data-testid="stSidebar"] .stSelectbox span {
            color: #f8fafc !important;
        }
        [data-testid="stExpander"] {
            background-color: #ffffff;
            border-radius: 10px;
            border: 1px solid #e2e8f0;
        }
        [data-testid="stMetric"] {
            background-color: #ffffff;      /* Background color of card */
            padding: 15px 20px;             /* Inner padding */
            border-radius: 10px;            /* Rounded corners */
            border: 1px solid #e2e8f0;      /* Subtle border */
            box-shadow: 0 2px 4px rgba(0,0,0,0.05);
        }

        [data-testid="stMetricValue"] {
            color: #2563eb !important;      /* Number color (e.g., Royal Blue) */
            font-weight: bold;
        }

        [data-testid="stMetricLabel"] {
            color: #64748b !important;      /* Label text color (e.g., Slate Gray) */
            font-weight: 600;
        }
        div[data-testid="stTextArea"] textarea {
            background-color: #f8fafc !important;  /* Soft light background */
            color: #0f172a !important;             /* Dark readable text */
            border: 1px solid #cbd5e1 !important;   /* Subtle border */
            border-radius: 8px !important;
            font-family: 'Courier New', monospace;  /* Monospace font for drafts */
            font-size: 14px !important;
        }

        div[data-testid="stTextArea"] textarea:disabled {
            background-color: #f1f5f9 !important;
            color: #334155 !important;
            -webkit-text-fill-color: #334155 !important; /* Forces color in WebKit browsers */
        }

        /* Target the label above the text area ("AI Response Draft:") */
        div[data-testid="stTextArea"] label p {
            color: #2563eb !important;             /* Royal Blue label */
            font-weight: bold !important;
            font-size: 15px !important;
        }

        /* 2. CUSTOM STATUS BADGE TEXT & BACKGROUND COLORS */
        /* Pending Status Alert (Warning Box) */
        div[data-testid="stAlert"]:has(div:contains("Pending")) {
            background-color: #fefce8 !important;  /* Light Amber background */
            color: #854d0e !important;             /* Dark Yellow/Brown text */
            border-left: 5px solid #eab308 !important;
        }

        /* Approved Status Alert (Success Box) */
        div[data-testid="stAlert"]:has(div:contains("Approved")) {
            background-color: #f0fdf4 !important;  /* Light Green background */
            color: #166534 !important;             /* Dark Green text */
            border-left: 5px solid #22c55e !important;
        }

        /* Rejected Status Alert (Error Box) */
        div[data-testid="stAlert"]:has(div:contains("Rejected")) {
            background-color: #fef2f2 !important;  /* Light Red background */
            color: #991b1b !important;             /* Dark Red text */
            border-left: 5px solid #ef4444 !important;
        }
        div.stButton > button[kind="primary"] {
            background-color: #28a745 !important; 
            color: white !important;
            border: none !important;
        }
        div.stButton > button[kind="primary"]:hover {
            background-color: #218838 !important;
        }

        div.stButton > button[kind="secondary"] {
            background-color: #dc3545 !important; 
            color: white !important;
            border: none !important;
            width: 120px ;
        }
        div.stButton > button[kind="secondary"]:hover {
            background-color: #c82333 !important;
        }
        
        [data-testid="stExpander"] details summary {
            background-color: #f8fafc !important; /* Default light gray */
            color: #1e293b !important;            /* Dark text for high contrast */
            border-radius: 8px !important;
            transition: background-color 0.2s ease;
        }

        [data-testid="stExpander"] details summary:hover {
            background-color: #f1f5f9 !important; /* Slightly darker light gray on hover */
            color: #0f172a !important;
        }

        [data-testid="stExpander"] details[open] summary,
        [data-testid="stExpander"] details summary:focus,
        [data-testid="stExpander"] details summary:active {
            background-color: #e2e8f0 !important; /* Light slate gray when opened */
            color: #0f172a !important;
        }

        [data-testid="stExpander"] details summary svg {
            fill: #475569 !important;
        }
        @media (max-width: 768px) {
    
            div[data-testid="stColumn"] {
                width: 100% !important;
                flex: 1 1 100% !important;
                min-width: 100% !important;
                margin-bottom: 16px !important; /* Forces vertical gap on mobile */
            }

    
            div[data-testid="stMetric"] {
                padding: 8px 12px !important;
            }

            div.stButton > button {
                width: 100% !important;
            }
        }
    </style>
""", unsafe_allow_html=True)
# Suppress Streamlit's missing ScriptRunContext thread warning
logging.getLogger("streamlit.runtime.scriptrunner.script_runner").setLevel(logging.ERROR)

import os
import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine,Column,Integer,String,Text,DateTime
from sqlalchemy.orm import declarative_base,sessionmaker

load_dotenv()

DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT")
DB_NAME = os.getenv("DB_NAME")


DB_URL = f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

@st.cache_resource
def get_db_engine():
    return create_engine(DB_URL,pool_pre_ping=True)
engine=get_db_engine()
SessionLocal=sessionmaker(autocommit=False,autoflush=False,bind=engine)
Base=declarative_base()

class AIBusinessDB(Base):
    __tablename__="reviews"
    id=Column(Integer,primary_key=True,autoincrement=True)
    source=Column(String(50))
    external_id=Column(String(255),unique=True)
    author_name=Column(String(100))
    rating=Column(Integer)
    review_text=Column(Text)
    sentiment=Column(String(20))
    urgency=Column(String(20))
    category=Column(String(50))
    ai_draft_response=Column(Text)
    status=Column(String(20),default="unprocessed")

#UI Layout


st.title("Multi-Platform Review Management Dashboard")
st.markdown("Review, edit, and approve AI-generated responses before publishing.")
st.sidebar.header("Filter Reviews")
status_filter = st.sidebar.selectbox("Filter by Status", ["pending_approval", "approved", "all"])
urgency_filter = st.sidebar.multiselect("Filter by Urgency", ["High", "Medium", "Low"], default=["High", "Medium", "Low"])

# Data Fetcher
def load_reviews():
    db = SessionLocal()
    try:
        query = db.query(AIBusinessDB)
        if status_filter != "all":
            query = query.filter(AIBusinessDB.status == status_filter)
        if urgency_filter:
            query = query.filter(AIBusinessDB.urgency.in_(urgency_filter))
        return query.all()
    finally:
        db.close()

reviews = load_reviews()

# Top Metrics Row
col1, col2, col3 = st.columns(3)
col1.metric("Total Reviews Loaded", len(reviews))
col2.metric("High Urgency Complaints", sum(1 for r in reviews if r.urgency == "High"))
col3.metric("Pending Approval", sum(1 for r in reviews if r.status == "pending_approval"))

st.divider()

# ---------------------------------------------------------------------------
# 3. REVIEW APPROVAL FEED
# ---------------------------------------------------------------------------
if not reviews:
    st.info("No reviews match the selected filters.")
else:
    for review in reviews:
    # Safety fallbacks for missing values
        urgency_label = review.urgency if review.urgency else "Medium"
        rating_stars = '⭐' * review.rating if review.rating else '⭐'
        raw_urgency = str(review.urgency).strip().lower() if review.urgency else "medium"
        if raw_urgency == "high":
            urgency_label = "High"
            urgency_color = "red"
        elif raw_urgency == "low":
            urgency_label = "Low"
            urgency_color = "green"
        else:
            urgency_label = "Medium"
            urgency_color = "orange"

        with st.expander(f"[{str(review.source).upper()}] {review.author_name} - {rating_stars} ({urgency_label} Urgency)"):

            c1, c2 = st.columns([1, 1])
    
            with c1:
                st.markdown("**Original Review:**")
                st.info(f'"{review.review_text}"')
                st.write(f"**Category:** `{review.category}` | **Sentiment:** `{review.sentiment}`")

            with c2:
                if review.status in ["approved", "rejected"]:
                    st.markdown("**Published Response:**" if review.status == "approved" else "**Final Draft:**")
                    st.text_area("Response content:", value=review.ai_draft_response or "", key=f"readonly_draft_{review.id}", height=150, disabled=True)
                else:
                    st.markdown("**AI Response Draft:**")
                    st.text_area("Edit draft response before approving:", value=review.ai_draft_response or "", key=f"draft_{review.id}", height=150)

            st.divider()

            # --- BOTTOM ROW: Centered Status & Action Buttons ---
            if review.status == "pending_approval":
                _, status_col, btn_col1, btn_col2, _ = st.columns([1, 2.5,2, 2, 1])

                # REPLACE OLD st.warning HERE:
                with status_col:
                    st.markdown(
                        '<div style="background-color: #fef9c3; color: #a16207; padding: 6px 6px; border-radius: 6px; font-weight: bold; text-align: center; border: 1px solid #fde047;width:10rem">Pending Approval</div>', 
                        unsafe_allow_html=True
                    )

                with btn_col1:
                    if st.button("Approve", key=f"approve_{review.id}", type="primary", use_container_width=True):
                        updated_text = st.session_state.get(f"draft_{review.id}", review.ai_draft_response)
                        db = SessionLocal()
                        db_review = db.query(AIBusinessDB).filter(AIBusinessDB.id == review.id).first()
                        if db_review:
                            db_review.ai_draft_response = updated_text
                            db_review.status = "approved"
                            db.commit()
                        db.close()
                        st.rerun()

                with btn_col2:
                    if st.button("Reject", key=f"reject_{review.id}", type="secondary", use_container_width=True):
                        db = SessionLocal()
                        db_review = db.query(AIBusinessDB).filter(AIBusinessDB.id == review.id).first()
                        if db_review:
                            db_review.status = "rejected"
                            db.commit()
                        db.close()
                        st.rerun()

            else:
                _, status_col, _ = st.columns([3, 2, 3])
                with status_col:
                    if review.status == "approved":
                        st.markdown(
                            '<div style="background-color: #dcfce7; color: #15803d; padding: 8px 12px; border-radius: 6px; font-weight: bold; text-align: center; border: 1px solid #86efac;">Approved & Published</div>', 
                            unsafe_allow_html=True
                        )
                    elif review.status == "rejected":
                        st.markdown(
                            '<div style="background-color: #fee2e2; color: #b91c1c; padding: 8px 12px; border-radius: 6px; font-weight: bold; text-align: center; border: 1px solid #fca5a5;">Rejected</div>', 
                            unsafe_allow_html=True
                        )