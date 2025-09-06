# app.py
import streamlit as st
from backend import process_file, generate_credit_score
import pandas as pd

# --- Page Config ---
st.set_page_config(
    page_title="AI Credit Scoring",
    layout="wide",
)

# --- Custom CSS ---
st.markdown(
    """
    <style>
    /* Reduce padding around main app */
    .block-container {
        padding-top: 1rem;
        padding-bottom: 1rem;
        padding-left: 2rem;
        padding-right: 2rem;
    }

    /* Titles */
    .main-title { font-size: 3rem !important; font-weight: bold; color: #2E86C1; text-align: center; }
    .sub-title { font-size: 1.2rem !important; color: #5D6D7E; text-align: center; }

    /* Button styling */
    .stButton>button {
        border-radius: 12px; 
        background-color: #2E86C1; 
        color: white; 
        font-size: 1rem; 
        padding: 0.5rem 1.5rem;
    }
    .stButton>button:hover { background-color: #1B4F72; }

    /* Reduce spacing before buttons */
    div.stButton { margin-top: -10px; margin-bottom: 10px; }
    </style>
    """,
    unsafe_allow_html=True,
)

# --- Header ---
st.markdown("<h1 class='main-title'>AI Credit Scoring System (DEMO)</h1>", unsafe_allow_html=True)
st.markdown("<p class='sub-title'>Upload your financial records (MoMo, Bank, Uber, Credit Card) to generate a credit score.</p>", unsafe_allow_html=True)

# --- Uploaders Layout ---
with st.container():
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("MoMo Statements")
        momo_file = st.file_uploader("Upload MoMo PDF/CSV/Excel", type=["pdf", "csv", "xlsx", "xls"], key="momo")

        st.subheader("Bank Statements")
        bank_file = st.file_uploader("Upload Bank PDF/CSV/Excel", type=["pdf", "csv", "xlsx", "xls"], key="bank")

    with col2:
        st.subheader("Uber Transactions")
        uber_file = st.file_uploader("Upload Uber PDF/CSV/Excel", type=["pdf", "csv", "xlsx", "xls"], key="uber")

        st.subheader("Credit Card Statements")
        cc_file = st.file_uploader("Upload Credit Card PDF/CSV/Excel", type=["pdf", "csv", "xlsx", "xls"], key="creditcard")

# --- Analyze Button ---
st.markdown("<div style='margin-top:-20px;'></div>", unsafe_allow_html=True)
if st.button(" Analyze & Generate Credit Score"):
    if not any([momo_file, bank_file, uber_file, cc_file]):
        st.warning("⚠️ Please upload at least one file to proceed.")
    else:
        with st.spinner("Analyzing your financial data..."):
            # Process each file or use empty DataFrame if not uploaded
            momo_df = process_file(momo_file, momo_file.name.lower()) if momo_file else pd.DataFrame()
            bank_df = process_file(bank_file, bank_file.name.lower()) if bank_file else pd.DataFrame()
            uber_df = process_file(uber_file, uber_file.name.lower()) if uber_file else pd.DataFrame()
            cc_df   = process_file(cc_file, cc_file.name.lower()) if cc_file else pd.DataFrame()

            # Generate credit score
            score, details = generate_credit_score(momo_df, bank_df, uber_df, cc_df)

            # Display score
            st.success(f" Your estimated credit score is: **{score}**")

            # Display breakdown
            st.write(" Breakdown of sub-scores:")
            st.json(details)

            # Optional: show preview of uploaded data
            if not momo_df.empty:
                st.write("MoMo Preview:")
                st.dataframe(momo_df.head())
            if not bank_df.empty:
                st.write("Bank Preview:")
                st.dataframe(bank_df.head())
            if not uber_df.empty:
                st.write("Uber Preview:")
                st.dataframe(uber_df.head())
            if not cc_df.empty:
                st.write("Credit Card Preview:")
                st.dataframe(cc_df.head())
