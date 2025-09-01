import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Payment Systems Dashboard", layout="wide")

st.title("📊 Real-Time Payment Systems Dashboard")
st.write("Upload the PSDDP dataset to explore RTGS, UPI, and IMPS daily volumes across months.")

# === Step 1: File uploader ===
uploaded_file = st.file_uploader("Upload Excel File", type=["xlsx", "xls"])

if uploaded_file:
    xls = pd.ExcelFile(uploaded_file)
    all_data = []

    # === Step 2: Loop through all sheets ===
    for sheet in xls.sheet_names:
        try:
            df = pd.read_excel(uploaded_file, sheet_name=sheet, header=4)
            df.rename(columns={"Unnamed: 0": "Date"}, inplace=True)
            df = df[["Date", "RTGS", "UPI", "IMPS"]].copy()
            df = df.dropna()
            df = df[~df["Date"].astype(str).str.contains("Vol|Val|NaN|h")]
            df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
            for col in ["RTGS", "UPI", "IMPS"]:
                df[col] = pd.to_numeric(df[col], errors="coerce")
            df["Month"] = sheet
            all_data.append(df)
        except Exception as e:
            st.warning(f"Skipping sheet {sheet}: {e}")

    # === Step 3: Combine ===
    data = pd.concat(all_data, ignore_index=True)

    # === Step 4: Reshape ===
    data_long = data.melt(
        id_vars=["Date", "Month"], 
        value_vars=["RTGS", "UPI", "IMPS"], 
        var_name="Payment_System", 
        value_name="Volume"
    )

    # === Step 5: User filters ===
    system_filter = st.multiselect(
        "Select Payment Systems", options=data_long["Payment_System"].unique(), default=["UPI", "IMPS", "RTGS"]
    )
    month_filter = st.multiselect(
        "Select Months", options=data_long["Month"].unique(), default=data_long["Month"].unique()
    )

    filtered = data_long[
        (data_long["Payment_System"].isin(system_filter)) &
        (data_long["Month"].isin(month_filter))
    ]

    # === Step 6: Plot ===
    fig = px.line(
        filtered, 
        x="Date", y="Volume", color="Payment_System",
        title="Daily Transaction Volumes",
        labels={"Volume": "Volume (in lakhs)", "Date": "Date"}
    )

    st.plotly_chart(fig, use_container_width=True)

    # === Step 7: Show raw data ===
    with st.expander("Show Raw Data"):
        st.write(filtered)
