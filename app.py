# ==========================================================
# STOCK MARKET ANALYTICS
# Six-Company Stock Performance & Trading Analytics
# Developed by Rachapalli Rajeswari
# ==========================================================

import os
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# ==========================================================
# 1. PAGE CONFIGURATION
# ==========================================================

st.set_page_config(
    page_title="Stock Market Analytics | Rachapalli Rajeswari",
    page_icon="📈",
    layout="wide"
)

# ==========================================================
# 2. CUSTOM CSS
# ==========================================================

st.markdown("""
<style>
.main-title {
    font-size: 38px;
    font-weight: 800;
    color: #17365D;
    text-align: center;
    letter-spacing: 1px;
    margin-top: 12px;
    margin-bottom: 5px;
}
.sub-title {
    font-size: 21px;
    font-weight: 600;
    color: #2563EB;
    text-align: center;
    margin-bottom: 10px;
}
.tagline {
    font-size: 14px;
    color: #64748b;
    text-align: center;
    line-height: 1.7;
    margin-bottom: 10px;
}
.author {
    font-size: 14px;
    font-weight: 700;
    color: #17365D;
    text-align: center;
    margin-bottom: 18px;
}
.section-title {
    font-size: 24px;
    font-weight: 700;
    color: #1f4e79;
    margin-bottom: 12px;
}
.footer {
    text-align: center;
    color: #64748b;
    padding: 22px 10px;
    font-size: 13px;
    line-height: 2;
    background-color: #f3f6fa;
    border-radius: 10px;
}
</style>
""", unsafe_allow_html=True)

# ==========================================================
# 3. COMPANY CSV FILES
# Keep all six CSV files in the same folder as app.py
# ==========================================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

STOCK_FILES = {
    "Bajaj Auto": "bajaj_auto.csv",
    "Eicher Motors": "eicher_motors.csv",
    "Hero MotoCorp": "hero_motocorp.csv",
    "Infosys": "infosys.csv",
    "TCS": "tcs.csv",
    "TVS Motors": "tvs_motors.csv"
}

REQUIRED_COLUMNS = [
    "date",
    "open_price",
    "high_price",
    "low_price",
    "close_price",
    "wap",
    "no_of_shares",
    "no_of_trades",
    "total_turnover",
    "deliverable_quantity",
    "delivery_percentage",
    "spread_high_low",
    "spread_close_open"
]

NUMERIC_COLUMNS = [column for column in REQUIRED_COLUMNS if column != "date"]

# ==========================================================
# 4. DATA LOADING FUNCTION
# ==========================================================

@st.cache_data
def load_stock_data(file_path):
    """Load, validate, clean and prepare one company's stock CSV."""
    df = pd.read_csv(file_path)

    df.columns = (
        df.columns.astype(str)
        .str.strip()
        .str.lower()
        .str.replace(" ", "_", regex=False)
    )

    missing_columns = [col for col in REQUIRED_COLUMNS if col not in df.columns]
    if missing_columns:
        raise ValueError(f"Missing required columns: {', '.join(missing_columns)}")

    df = df[REQUIRED_COLUMNS].copy()
    df["date"] = pd.to_datetime(df["date"], errors="coerce", dayfirst=True)

    for col in NUMERIC_COLUMNS:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df = df.dropna(subset=["date", "open_price", "close_price"])
    df = df.sort_values("date").reset_index(drop=True)

    # Derived analytical columns
    df["daily_change"] = df["close_price"] - df["open_price"]
    df["daily_change_pct"] = df["close_price"].pct_change() * 100

    # Educational daily price movement classification.
    # These are not investment recommendations.
    df["signal"] = "HOLD"
    df.loc[df["close_price"] > df["open_price"], "signal"] = "BUY"
    df.loc[df["close_price"] < df["open_price"], "signal"] = "SELL"

    df["MA20"] = df["close_price"].rolling(window=20, min_periods=1).mean()
    df["MA50"] = df["close_price"].rolling(window=50, min_periods=1).mean()

    return df


# ==========================================================
# 5. LOAD ALL COMPANIES
# ==========================================================

stock_data = {}
load_errors = []

for company, filename in STOCK_FILES.items():
    file_path = os.path.join(BASE_DIR, filename)

    if os.path.exists(file_path):
        try:
            loaded_df = load_stock_data(file_path)
            if not loaded_df.empty:
                stock_data[company] = loaded_df
            else:
                load_errors.append(f"{company}: CSV contains no usable records.")
        except Exception as error:
            load_errors.append(f"{company}: {error}")
    else:
        load_errors.append(f"{filename} not found in the app.py folder.")

# ==========================================================
# 6. SIDEBAR NAVIGATION
# ==========================================================

st.sidebar.title("📊 MARKET INTELLIGENCE")
st.sidebar.markdown("---")

menu = st.sidebar.radio(
    "Navigation",
    [
        "🏠 Dashboard",
        "📈 Stock Analysis",
        "🏢 Company Comparison",
        "🧹 Data Quality",
        "📋 Raw Data"
    ]
)

st.sidebar.markdown("---")
st.sidebar.info(
    "Financial Data Analytics\n\n"
    "Six Companies | Historical Stock Performance\n\n"
    "Portfolio Project"
)

st.sidebar.subheader("CSV Data Status")
if stock_data:
    st.sidebar.success(f"{len(stock_data)} of 6 company files loaded")
else:
    st.sidebar.error("No company files loaded")

if load_errors:
    with st.sidebar.expander("View file loading details"):
        for error in load_errors:
            st.error(error)

# ==========================================================
# 7. PROFESSIONAL MAIN HEADER
# ==========================================================

st.markdown("""
<div class="main-title">📈 STOCK MARKET ANALYSIS</div>
<div class="sub-title">Six-Company Stock Performance &amp; Trading Analytics</div>
<div class="tagline">
Explore historical stock trends, trading activity, price movements,
volatility and company-wise performance through interactive data visualization.
</div>
<div class="author">Developed by Rachapalli Rajeswari</div>
""", unsafe_allow_html=True)

st.markdown("---")

# ==========================================================
# 8. CHECK DATA AVAILABILITY
# ==========================================================

if not stock_data:
    st.error(
        "No stock CSV files could be loaded. Keep the six CSV files in the same "
        "folder as app.py and verify that their column names match the required format."
    )
    st.stop()

# ==========================================================
# 9. COMBINE ALL STOCK DATA
# ==========================================================

combined_frames = []
for company, company_df in stock_data.items():
    temp_df = company_df.copy()
    temp_df["company"] = company
    combined_frames.append(temp_df)

combined_df = pd.concat(combined_frames, ignore_index=True)
combined_df = combined_df.sort_values(["company", "date"]).reset_index(drop=True)

# ==========================================================
# 10. HELPER FUNCTIONS
# ==========================================================

def currency(value):
    if pd.isna(value):
        return "N/A"
    return f"₹{value:,.2f}"


def get_period_change(df):
    if df.empty:
        return 0.0
    first_value = df["close_price"].iloc[0]
    last_value = df["close_price"].iloc[-1]
    if pd.isna(first_value) or first_value == 0 or pd.isna(last_value):
        return 0.0
    return (last_value - first_value) / first_value * 100


# ==========================================================
# 11. DASHBOARD
# ==========================================================

if menu == "🏠 Dashboard":

    st.markdown(
        '<div class="section-title">Market Overview</div>',
        unsafe_allow_html=True
    )

    selected_company = st.selectbox("Select Company", list(stock_data.keys()))
    df = stock_data[selected_company]

    latest_close = df["close_price"].iloc[-1]
    highest_close = df["close_price"].max()
    lowest_close = df["close_price"].min()
    period_change = get_period_change(df)

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Companies Loaded", len(stock_data))
    col2.metric("Total Records", f"{len(combined_df):,}")
    col3.metric("Latest Close", currency(latest_close))
    col4.metric("Period Change", f"{period_change:.2f}%")

    st.markdown("---")
    st.subheader(f"{selected_company} – Price Overview")

    metric1, metric2 = st.columns(2)
    metric1.metric("Highest Closing Price", currency(highest_close))
    metric2.metric("Lowest Closing Price", currency(lowest_close))

    price_fig = px.line(
        df,
        x="date",
        y="close_price",
        title=f"{selected_company} – Historical Closing Price Trend",
        labels={"date": "Date", "close_price": "Closing Price (₹)"}
    )
    price_fig.update_layout(template="plotly_white", hovermode="x unified")
    st.plotly_chart(price_fig, use_container_width=True)

    st.markdown("---")
    st.subheader("Company-wise Latest Closing Price")

    latest_prices = pd.DataFrame([
        {
            "Company": company,
            "Latest Date": company_df["date"].max().date(),
            "Latest Close": company_df["close_price"].iloc[-1]
        }
        for company, company_df in stock_data.items()
    ])

    latest_fig = px.bar(
        latest_prices,
        x="Company",
        y="Latest Close",
        color="Company",
        title="Latest Closing Price Comparison",
        text_auto=".2s"
    )
    latest_fig.update_layout(template="plotly_white", showlegend=False)
    st.plotly_chart(latest_fig, use_container_width=True)
    st.dataframe(
        latest_prices.style.format({"Latest Close": "₹{:,.2f}"}),
        use_container_width=True,
        hide_index=True
    )

    st.caption(
        "Note: BUY / SELL / HOLD labels in this project are simple educational "
        "classifications based on daily close versus open price. They are not trading advice."
    )

# ==========================================================
# 12. INDIVIDUAL STOCK ANALYSIS
# ==========================================================

elif menu == "📈 Stock Analysis":

    st.markdown(
        '<div class="section-title">Individual Stock Analysis</div>',
        unsafe_allow_html=True
    )

    selected_company = st.selectbox("Choose a Company", list(stock_data.keys()))
    df = stock_data[selected_company].copy()

    latest_close = df["close_price"].iloc[-1]
    highest_close = df["close_price"].max()
    lowest_close = df["close_price"].min()
    average_close = df["close_price"].mean()

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Latest Close", currency(latest_close))
    col2.metric("Highest Close", currency(highest_close))
    col3.metric("Lowest Close", currency(lowest_close))
    col4.metric("Average Close", currency(average_close))

    st.markdown("---")
    st.subheader("Closing Price & Moving Average Analysis")

    trend_fig = go.Figure()
    trend_fig.add_trace(go.Scatter(
        x=df["date"], y=df["close_price"],
        mode="lines", name="Closing Price"
    ))
    trend_fig.add_trace(go.Scatter(
        x=df["date"], y=df["MA20"],
        mode="lines", name="20-Day Moving Average"
    ))
    trend_fig.add_trace(go.Scatter(
        x=df["date"], y=df["MA50"],
        mode="lines", name="50-Day Moving Average"
    ))
    trend_fig.update_layout(
        title=f"{selected_company} – Price Trend Analysis",
        xaxis_title="Date",
        yaxis_title="Price (₹)",
        hovermode="x unified",
        template="plotly_white"
    )
    st.plotly_chart(trend_fig, use_container_width=True)

    st.markdown("---")
    st.subheader("Daily Trading Signal Analysis")

    signal_counts = (
        df["signal"].value_counts()
        .reindex(["BUY", "SELL", "HOLD"], fill_value=0)
        .rename_axis("Signal")
        .reset_index(name="Count")
    )
    signal_fig = px.bar(
        signal_counts,
        x="Signal",
        y="Count",
        color="Signal",
        title="BUY / SELL / HOLD Signal Counts"
    )
    signal_fig.update_layout(template="plotly_white")
    st.plotly_chart(signal_fig, use_container_width=True)

    st.markdown("---")
    st.subheader("Daily Percentage Change")

    change_fig = px.line(
        df,
        x="date",
        y="daily_change_pct",
        title="Daily Stock Price Percentage Change",
        labels={"date": "Date", "daily_change_pct": "Daily Change (%)"}
    )
    change_fig.update_layout(template="plotly_white", hovermode="x unified")
    st.plotly_chart(change_fig, use_container_width=True)

    st.markdown("---")
    st.subheader("Trading Activity Analysis")

    activity_options = {
        "Number of Shares": "no_of_shares",
        "Number of Trades": "no_of_trades",
        "Total Turnover": "total_turnover",
        "Deliverable Quantity": "deliverable_quantity",
        "Delivery Percentage": "delivery_percentage"
    }
    activity_label = st.selectbox(
        "Select Trading Activity",
        list(activity_options.keys())
    )
    activity_column = activity_options[activity_label]

    activity_fig = px.line(
        df,
        x="date",
        y=activity_column,
        title=f"{selected_company} – {activity_label}",
        labels={"date": "Date", activity_column: activity_label}
    )
    activity_fig.update_layout(template="plotly_white", hovermode="x unified")
    st.plotly_chart(activity_fig, use_container_width=True)

    st.markdown("---")
    st.subheader("Year-wise Stock Performance")

    yearly_data = (
        df.assign(Year=df["date"].dt.year)
        .groupby("Year")
        .agg(
            Average_Close=("close_price", "mean"),
            Highest_Close=("close_price", "max"),
            Lowest_Close=("close_price", "min"),
            Trading_Days=("close_price", "count")
        )
        .reset_index()
    )

    st.dataframe(
        yearly_data.style.format({
            "Average_Close": "₹{:,.2f}",
            "Highest_Close": "₹{:,.2f}",
            "Lowest_Close": "₹{:,.2f}",
            "Trading_Days": "{:,.0f}"
        }),
        use_container_width=True,
        hide_index=True
    )

    csv_data = df.to_csv(index=False).encode("utf-8")
    st.download_button(
        "⬇️ Download Stock Analysis CSV",
        data=csv_data,
        file_name=f"{selected_company.lower().replace(' ', '_')}_analysis.csv",
        mime="text/csv"
    )

    st.caption(
        "Signal interpretation is for educational analysis only and should not be "
        "used as a standalone basis for investment decisions."
    )

# ==========================================================
# 13. COMPANY COMPARISON
# ==========================================================

elif menu == "🏢 Company Comparison":

    st.markdown(
        '<div class="section-title">Company Performance Comparison</div>',
        unsafe_allow_html=True
    )

    comparison_rows = []

    for company, df in stock_data.items():
        comparison_rows.append({
            "Company": company,
            "Total Records": len(df),
            "Start Date": df["date"].min().date(),
            "End Date": df["date"].max().date(),
            "First Close": df["close_price"].iloc[0],
            "Latest Close": df["close_price"].iloc[-1],
            "Highest Close": df["close_price"].max(),
            "Lowest Close": df["close_price"].min(),
            "Average Close": df["close_price"].mean(),
            "Period Change (%)": get_period_change(df),
            "Average Shares": df["no_of_shares"].mean(),
            "Average Delivery (%)": df["delivery_percentage"].mean()
        })

    comparison_df = pd.DataFrame(comparison_rows)

    st.subheader("Company Performance Summary")
    st.dataframe(
        comparison_df.style.format({
            "First Close": "₹{:,.2f}",
            "Latest Close": "₹{:,.2f}",
            "Highest Close": "₹{:,.2f}",
            "Lowest Close": "₹{:,.2f}",
            "Average Close": "₹{:,.2f}",
            "Period Change (%)": "{:.2f}%",
            "Average Shares": "{:,.0f}",
            "Average Delivery (%)": "{:.2f}%"
        }),
        use_container_width=True,
        hide_index=True
    )

    st.markdown("---")
    comparison_metric = st.selectbox(
        "Select Metric for Comparison",
        [
            "Latest Close",
            "Highest Close",
            "Lowest Close",
            "Average Close",
            "Period Change (%)",
            "Average Shares",
            "Average Delivery (%)"
        ]
    )

    comparison_fig = px.bar(
        comparison_df,
        x="Company",
        y=comparison_metric,
        color="Company",
        title=f"Company Comparison – {comparison_metric}",
        text_auto=".2s"
    )
    comparison_fig.update_layout(template="plotly_white", showlegend=False)
    st.plotly_chart(comparison_fig, use_container_width=True)

    st.markdown("---")
    st.subheader("Historical Closing Price Comparison")

    historical_fig = px.line(
        combined_df,
        x="date",
        y="close_price",
        color="company",
        title="Six Companies – Historical Stock Price Trends",
        labels={
            "date": "Date",
            "close_price": "Closing Price (₹)",
            "company": "Company"
        }
    )
    historical_fig.update_layout(template="plotly_white", hovermode="x unified")
    st.plotly_chart(historical_fig, use_container_width=True)

    comparison_csv = comparison_df.to_csv(index=False).encode("utf-8")
    st.download_button(
        "⬇️ Download Company Comparison",
        data=comparison_csv,
        file_name="company_comparison.csv",
        mime="text/csv"
    )

# ==========================================================
# 14. DATA QUALITY ANALYSIS
# ==========================================================

elif menu == "🧹 Data Quality":

    st.markdown(
        '<div class="section-title">Data Quality Analysis</div>',
        unsafe_allow_html=True
    )

    selected_company = st.selectbox(
        "Select Company for Data Quality Check",
        list(stock_data.keys())
    )
    df = stock_data[selected_company].copy()

    duplicate_dates = int(df["date"].duplicated().sum())
    missing_values = int(df[REQUIRED_COLUMNS].isnull().sum().sum())
    missing_close = int(df["close_price"].isnull().sum())
    missing_open = int(df["open_price"].isnull().sum())
    missing_shares = int(df["no_of_shares"].isnull().sum())
    invalid_close = int((df["close_price"].notna() & (df["close_price"] <= 0)).sum())

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Rows", f"{len(df):,}")
    col2.metric("Duplicate Dates", f"{duplicate_dates:,}")
    col3.metric("Missing Values", f"{missing_values:,}")
    col4.metric("Invalid Closing Prices", f"{invalid_close:,}")

    st.markdown("---")
    st.subheader("Missing Values by Column")

    missing_df = (
        df[REQUIRED_COLUMNS].isnull().sum()
        .rename_axis("Column")
        .reset_index(name="Missing Values")
    )
    missing_fig = px.bar(
        missing_df,
        x="Column",
        y="Missing Values",
        title="Missing Values Analysis"
    )
    missing_fig.update_layout(template="plotly_white")
    st.plotly_chart(missing_fig, use_container_width=True)

    st.markdown("---")
    st.subheader("Data Quality Summary")

    quality_summary = pd.DataFrame({
        "Quality Check": [
            "Duplicate Dates",
            "Missing Close Prices",
            "Missing Open Prices",
            "Missing Share Values",
            "Zero or Negative Closing Prices"
        ],
        "Count": [
            duplicate_dates,
            missing_close,
            missing_open,
            missing_shares,
            invalid_close
        ]
    })
    st.dataframe(quality_summary, use_container_width=True, hide_index=True)

    st.markdown("---")
    st.subheader("Duplicate Date Records")

    duplicate_records = df[df["date"].duplicated(keep=False)]
    if not duplicate_records.empty:
        st.dataframe(duplicate_records, use_container_width=True, hide_index=True)
    else:
        st.success("No duplicate date records found.")

    st.subheader("Invalid Closing Price Records")
    invalid_records = df[
        df["close_price"].notna() & (df["close_price"] <= 0)
    ]
    if not invalid_records.empty:
        st.dataframe(invalid_records, use_container_width=True, hide_index=True)
    else:
        st.success("No zero or negative closing prices found.")

# ==========================================================
# 15. RAW DATA
# ==========================================================

elif menu == "📋 Raw Data":

    st.markdown(
        '<div class="section-title">Raw Stock Market Data</div>',
        unsafe_allow_html=True
    )

    selected_company = st.selectbox("Select Company", list(stock_data.keys()))
    df = stock_data[selected_company].copy()

    st.write(f"Showing {len(df):,} records for {selected_company}")
    st.dataframe(df, use_container_width=True, hide_index=True)

    raw_csv = df.to_csv(index=False).encode("utf-8")
    st.download_button(
        "⬇️ Download Raw Data CSV",
        data=raw_csv,
        file_name=f"{selected_company.lower().replace(' ', '_')}_raw_data.csv",
        mime="text/csv"
    )

# ==========================================================
# 16. PROFESSIONAL FOOTER
# ==========================================================

st.markdown("---")
st.markdown("""
<div class="footer">
    <b>STOCK MARKET ANALYSIS</b><br>
    Six-Company Stock Performance &amp; Trading Analytics<br>
    Data Analytics Portfolio Project<br>
    <b>Created &amp; Developed by Rachapalli Rajeswari</b><br>
    SQL | PostgreSQL | Python | Pandas | Streamlit | Plotly<br>
    Data Analysis | Visualization | Market Trends | Business Insights
</div>
""", unsafe_allow_html=True)
