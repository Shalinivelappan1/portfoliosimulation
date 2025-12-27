# PASTE YOUR FULL STREAMLIT APP CODE HERE

import streamlit as st
import pandas as pd
from io import BytesIO

# -------------------------------------------------
# Config
# -------------------------------------------------
st.set_page_config(
    page_title="AlgoTraSim – Portfolio Simulation-Developed by Prof.Shalini Velappan",
    layout="wide"
)

st.title("📊 Portfolio Simulation – Scenario-Based Allocation")
st.caption(
    "Choose stocks, adjust allocations, justify decisions, and submit scenario-wise portfolios."
)

ROWS = 25
CAPITAL_LIMIT = 100000  # ₹1,00,000

# -------------------------------------------------
# Helper functions
# -------------------------------------------------
def create_table():
    return pd.DataFrame({
        "SL. NO.": list(range(1, ROWS + 1)),
        "Stock": ["" for _ in range(ROWS)],
        "Price (₹)": [0.0 for _ in range(ROWS)],
        "AlgoTraSim Qty": [0 for _ in range(ROWS)],
        "Your Qty": [0 for _ in range(ROWS)]
    })

def total_investment(df):
    return (df["Price (₹)"] * df["Your Qty"]).sum()

def risk_label(df):
    concentration = df["Your Qty"].astype(float).std()
    return "Aggressive" if concentration > 10 else "Defensive"

def to_excel(df, justification, scenario):
    output = BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="Portfolio")
        pd.DataFrame(
            {"Justification": [justification]}
        ).to_excel(writer, index=False, sheet_name="Justification")
    return output.getvalue()

# -------------------------------------------------
# Tabs
# -------------------------------------------------
tabs = st.tabs(
    ["📈 Baseline", "⚠️ War / Shock", "💰 Capital Increase"]
)

scenario_keys = ["baseline", "war", "capital"]

for tab, key in zip(tabs, scenario_keys):

    with tab:
        st.subheader(tab._label)

        if key not in st.session_state:
            st.session_state[key] = create_table()
            st.session_state[f"{key}_just"] = ""

        df = st.data_editor(
            st.session_state[key],
            use_container_width=True,
            num_rows="fixed",
            disabled=["SL. NO."]
        )

        st.session_state[key] = df

        # -----------------------------
        # Auto-check: Total investment
        # -----------------------------
        total = total_investment(df)

        if total > CAPITAL_LIMIT:
            st.error(f"❌ Total investment ₹{total:,.0f} exceeds ₹1,00,000 limit")
        else:
            st.success(f"✅ Total investment ₹{total:,.0f} within limit")

        # -----------------------------
        # Risk Label
        # -----------------------------
        label = risk_label(df)
        st.info(f"📌 Portfolio Risk Label: **{label}**")

        # -----------------------------
        # Justification Box
        # -----------------------------
        st.session_state[f"{key}_just"] = st.text_area(
            "📝 Justification for this scenario",
            value=st.session_state[f"{key}_just"],
            height=120
        )

        # -----------------------------
        # Excel Download
        # -----------------------------
        excel_data = to_excel(
            df,
            st.session_state[f"{key}_just"],
            key
        )

        st.download_button(
            label="📥 Download Excel Submission",
            data=excel_data,
            file_name=f"{key}_portfolio_submission.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )

# -------------------------------------------------
# Footer
# -------------------------------------------------
st.markdown("---")
st.caption(
    "📌 Academic simulation only. Not investment advice."
)
