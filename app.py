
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
    page_title="Stock Market Analytics",
    page_icon="📈",
    layout="wide"
)


# ==========================================================
# 2. CUSTOM CSS
# ==========================================================

st.markdown("""
<style>

.main-title {
    font-size: 40px;
    font-weight: 800;
    color: #17365D;
    text-align: center;
    letter-spacing: 1.5px;
    line-height: 1.4;
    margin-top: 15px;
    margin-bottom: 8px;
}

.sub-title {
    font-size: 21px;
    font-weight: 500;
    color: #334155;
    text-align: center;
    letter-spacing: 0px;
    line-height: 1.5;
    margin-top: 5px;
    margin-bottom: 10px;
}

.tagline {
    font-size: 15px;
    font-weight: 400;
    color: #64748b;
    text-align: center;
    letter-spacing: 0px;
    line-height: 1.6;
    margin-bottom: 12px;
}

.author {
    font-size: 14px;
    font-weight: 600;
    color: #2563EB;
    text-align: center;
    margin-bottom: 22px;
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
    padding: 22px;
    font-size: 13px;
    line-height: 2;
}

</style>
""", unsafe_allow_html=True)



# ==========================================================
# 3. COMPANY CSV FILES
# ==========================================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

STOCK_FILES = {
    "Bajaj Auto": "Bajaj Auto.csv",
    "Eicher Motors": "Eicher Motors.csv",
    "Hero MotoCorp": "Hero Motocorp.csv",
    "Infosys": "Infosys.csv",
    "TCS": "TCS.csv",
    "TVS Motors": "TVS Motors.csv"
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



# ==========================================================
# 4. DATA LOADING FUNCTION
# ==========================================================

@st.cache_data
def load_stock_data(file_path):

    df = pd.read_csv(file_path)

    # Standardize CSV column names
    df.columns = (
        df.columns
        .str.strip()
        .str.lower()
        .str.replace(r"[^a-z0-9]+", "_", regex=True)
        .str.strip("_")
    )

    # Map original CSV columns to required names
    column_mapping = {
        "symbol": "symbol",
        "series": "series",
        "date": "date",
        "prev_close": "prev_close",
        "open_price": "open_price",
        "high_price": "high_price",
        "low_price": "low_price",
        "last_price": "last_price",
        "close_price": "close_price",
        "average_price": "wap",
        "no_of_shares": "no_of_shares",
        "no_of_trades": "no_of_trades",
        "total_turnover": "total_turnover",
        "deliverable_qty": "deliverable_quantity",
        "percent_deli_qty_to_traded_qty": "delivery_percentage",
        "spread_high_low": "spread_high_low",
        "spread_close_open": "spread_close_open"
    }

    df = df.rename(columns=column_mapping)

    missing_columns = [
        col for col in REQUIRED_COLUMNS
        if col not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing columns: {missing_columns}. "
            f"Available columns: {list(df.columns)}"
        )

    df["date"] = pd.to_datetime(
        df["date"],
        errors="coerce"
    )

    numeric_columns = [
        col for col in REQUIRED_COLUMNS
        if col != "date"
    ]

    for col in numeric_columns:
        df[col] = pd.to_numeric(
            df[col],
            errors="coerce"
        )

    df = df.dropna(
        subset=["date", "open_price", "close_price"]
    )

    df = df.sort_values(
        "date"
    ).reset_index(drop=True)

    # Daily percentage change
    df["daily_change_pct"] = (
        df["close_price"].pct_change() * 100
    )

    # Educational price movement classification
    df["signal"] = "HOLD"

    df.loc[
        df["close_price"] > df["open_price"],
        "signal"
    ] = "BUY"

    df.loc[
        df["close_price"] < df["open_price"],
        "signal"
    ] = "SELL"

    # Moving averages
    df["MA20"] = (
        df["close_price"]
        .rolling(window=20)
        .mean()
    )

    df["MA50"] = (
        df["close_price"]
        .rolling(window=50)
        .mean()
    )

    return df


# ==========================================================
# 5. LOAD ALL COMPANIES
# ==========================================================

stock_data = {}
load_errors = []

for company, filename in STOCK_FILES.items():

    file_path = os.path.join(
        BASE_DIR,
        filename
    )

    if os.path.exists(file_path):

        try:
            stock_data[company] = load_stock_data(
                file_path
            )

        except Exception as error:
            load_errors.append(
                f"{company}: {error}"
            )

    else:
        load_errors.append(
            f"{filename} not found"
        )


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
    "Six Companies | Stock Performance\n\n"
    "Portfolio Project"
)

st.sidebar.subheader("CSV Data Status")

st.sidebar.success(
    f"{len(stock_data)} company files loaded"
)

if load_errors:
    for error in load_errors:
        st.sidebar.error(error)


# ==========================================================
# 7. PROFESSIONAL MAIN HEADER
# ==========================================================

st.markdown("""
<div class="main-title">
    STOCK MARKET ANALYTICS
</div>

<div class="sub-title">
    Equity Research & Performance Intelligence
</div>

<div class="tagline">
    FINANCIAL ANALYTICS | MARKET TRENDS | TRADING INSIGHTS
</div>

<div class="author">
    Developed by Rachapalli Rajeswari
</div>
""", unsafe_allow_html=True)

st.markdown("---")


# ==========================================================
# 8. CHECK DATA AVAILABILITY
# ==========================================================


if not stock_data:

    st.error("No stock CSV files were loaded.")

    st.subheader("Diagnostic Information")

    st.write("App folder:", BASE_DIR)

    st.write("Files available in app folder:")
    st.write(os.listdir(BASE_DIR))

    st.subheader("CSV Loading Errors")

    for error in load_errors:
        st.error(error)

    st.stop()



# ==========================================================
# 9. COMBINE ALL STOCK DATA
# ==========================================================

all_data = []

for company, df in stock_data.items():

    temp = df.copy()
    temp["company"] = company

    all_data.append(temp)

combined_df = pd.concat(
    all_data,
    ignore_index=True
)


# ==========================================================
# 10. DASHBOARD
# ==========================================================

if menu == "🏠 Dashboard":

    st.markdown(
        '<div class="section-title">Market Overview</div>',
        unsafe_allow_html=True
    )

    selected_company = st.selectbox(
        "Select Company",
        list(stock_data.keys())
    )

    df = stock_data[selected_company]

    latest_close = df["close_price"].iloc[-1]
    highest_close = df["close_price"].max()
    lowest_close = df["close_price"].min()
    first_close = df["close_price"].iloc[0]

    period_change = (
        (latest_close - first_close) / first_close * 100
        if pd.notna(first_close) and first_close != 0
        else 0
    )

    total_records = len(combined_df)

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Companies Loaded",
        len(stock_data)
    )

    col2.metric(
        "Total Records",
        f"{total_records:,}"
    )

    col3.metric(
        "Latest Close",
        f"₹{latest_close:,.2f}"
    )

    col4.metric(
        "Period Change",
        f"{period_change:.2f}%"
    )

    st.markdown("---")

    st.subheader(
        f"{selected_company} - Price Overview"
    )

    col1, col2 = st.columns(2)

    col1.metric(
        "Highest Closing Price",
        f"₹{highest_close:,.2f}"
    )

    col2.metric(
        "Lowest Closing Price",
        f"₹{lowest_close:,.2f}"
    )

    # Historical closing price chart
    fig = px.line(
        df,
        x="date",
        y="close_price",
        title=f"{selected_company} - Closing Price Trend",
        labels={
            "date": "Date",
            "close_price": "Closing Price (₹)"
        }
    )

    fig.update_layout(
        hovermode="x unified",
        template="plotly_white"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    st.markdown("---")

    st.subheader(
        "Company-wise Latest Closing Price"
    )

    latest_prices = []

    for company, company_df in stock_data.items():

        latest_prices.append({
            "Company": company,
            "Latest Close": company_df["close_price"].iloc[-1]
        })

    latest_df = pd.DataFrame(latest_prices)

    fig = px.bar(
        latest_df,
        x="Company",
        y="Latest Close",
        color="Company",
        title="Latest Closing Price Comparison",
        text_auto=".2s"
    )

    fig.update_layout(
        template="plotly_white"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    st.dataframe(
        latest_df,
        use_container_width=True,
        hide_index=True
    )


# ==========================================================
# 11. INDIVIDUAL STOCK ANALYSIS
# ==========================================================

elif menu == "📈 Stock Analysis":

    st.markdown(
        '<div class="section-title">Individual Stock Analysis</div>',
        unsafe_allow_html=True
    )

    selected_company = st.selectbox(
        "Choose a Company",
        list(stock_data.keys())
    )

    df = stock_data[selected_company].copy()

    latest_close = df["close_price"].iloc[-1]
    highest_close = df["close_price"].max()
    lowest_close = df["close_price"].min()
    average_close = df["close_price"].mean()

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Latest Close",
        f"₹{latest_close:,.2f}"
    )

    col2.metric(
        "Highest Close",
        f"₹{highest_close:,.2f}"
    )

    col3.metric(
        "Lowest Close",
        f"₹{lowest_close:,.2f}"
    )

    col4.metric(
        "Average Close",
        f"₹{average_close:,.2f}"
    )

    st.markdown("---")

    st.subheader(
        "Closing Price & Moving Average Analysis"
    )

    fig = go.Figure()

    fig.add_trace(
        go.Scatter(
            x=df["date"],
            y=df["close_price"],
            mode="lines",
            name="Closing Price"
        )
    )

    fig.add_trace(
        go.Scatter(
            x=df["date"],
            y=df["MA20"],
            mode="lines",
            name="20-Day Moving Average"
        )
    )

    fig.add_trace(
        go.Scatter(
            x=df["date"],
            y=df["MA50"],
            mode="lines",
            name="50-Day Moving Average"
        )
    )

    fig.update_layout(
        title=f"{selected_company} - Price Trend Analysis",
        xaxis_title="Date",
        yaxis_title="Price (₹)",
        hovermode="x unified",
        template="plotly_white"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    st.markdown("---")

    st.subheader(
        "Daily Trading Signal Analysis"
    )

    signal_counts = (
        df["signal"]
        .value_counts()
        .reindex(["BUY", "SELL", "HOLD"], fill_value=0)
        .rename_axis("Signal")
        .reset_index(name="Count")
    )

    fig = px.bar(
        signal_counts,
        x="Signal",
        y="Count",
        color="Signal",
        title="BUY / SELL / HOLD Signal Counts"
    )

    fig.update_layout(
        template="plotly_white"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    st.markdown("---")

    st.subheader(
        "Daily Percentage Change"
    )

    fig = px.line(
        df,
        x="date",
        y="daily_change_pct",
        title="Daily Stock Price Percentage Change",
        labels={
            "date": "Date",
            "daily_change_pct": "Daily Change (%)"
        }
    )

    fig.update_layout(
        template="plotly_white"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    st.markdown("---")

    st.subheader(
        "Trading Activity Analysis"
    )

    activity_metric = st.selectbox(
        "Select Trading Activity",
        [
            "no_of_shares",
            "no_of_trades",
            "total_turnover",
            "deliverable_quantity",
            "delivery_percentage"
        ]
    )

    fig = px.line(
        df,
        x="date",
        y=activity_metric,
        title=f"{selected_company} - {activity_metric}",
        labels={
            "date": "Date",
            activity_metric: activity_metric.replace("_", " ").title()
        }
    )

    fig.update_layout(
        template="plotly_white"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    st.markdown("---")

    st.subheader(
        "Year-wise Stock Performance"
    )

    yearly_data = (
        df.groupby(df["date"].dt.year)
        .agg(
            Average_Close=("close_price", "mean"),
            Highest_Close=("close_price", "max"),
            Lowest_Close=("close_price", "min")
        )
        .reset_index()
    )

    yearly_data.rename(
        columns={"date": "Year"},
        inplace=True
    )

    st.dataframe(
        yearly_data.round(2),
        use_container_width=True,
        hide_index=True
    )

    csv = df.to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(
        "⬇️ Download Stock Analysis CSV",
        data=csv,
        file_name=f"{selected_company}_analysis.csv",
        mime="text/csv"
    )


# ==========================================================
# 12. COMPANY COMPARISON
# ==========================================================

elif menu == "🏢 Company Comparison":

    st.markdown(
        '<div class="section-title">Company Performance Comparison</div>',
        unsafe_allow_html=True
    )

    comparison_data = []

    for company, df in stock_data.items():

        first_close = df["close_price"].iloc[0]
        latest_close = df["close_price"].iloc[-1]

        period_change = (
            (latest_close - first_close) / first_close * 100
            if pd.notna(first_close) and first_close != 0
            else 0
        )

        comparison_data.append({

            "Company": company,
            "Total Records": len(df),
            "Start Date": df["date"].min().date(),
            "End Date": df["date"].max().date(),
            "First Close": first_close,
            "Latest Close": latest_close,
            "Highest Close": df["close_price"].max(),
            "Lowest Close": df["close_price"].min(),
            "Average Close": df["close_price"].mean(),
            "Period Change (%)": period_change,
            "Average Shares": df["no_of_shares"].mean(),
            "Average Delivery (%)": df["delivery_percentage"].mean()

        })

    comparison_df = pd.DataFrame(
        comparison_data
    )

    st.subheader(
        "Company Performance Summary"
    )

    st.dataframe(
        comparison_df.round(2),
        use_container_width=True,
        hide_index=True
    )

    st.markdown("---")

    selected_metric = st.selectbox(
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

    fig = px.bar(
        comparison_df,
        x="Company",
        y=selected_metric,
        color="Company",
        title=f"Company Comparison - {selected_metric}",
        text_auto=".2s"
    )

    fig.update_layout(
        template="plotly_white"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    st.markdown("---")

    st.subheader(
        "Historical Closing Price Comparison"
    )

    fig = px.line(
        combined_df,
        x="date",
        y="close_price",
        color="company",
        title="Six Companies - Historical Stock Price Trends",
        labels={
            "date": "Date",
            "close_price": "Closing Price (₹)",
            "company": "Company"
        }
    )

    fig.update_layout(
        template="plotly_white",
        hovermode="x unified"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    csv = comparison_df.to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(
        "⬇️ Download Company Comparison",
        data=csv,
        file_name="company_comparison.csv",
        mime="text/csv"
    )


# ==========================================================
# 13. DATA QUALITY ANALYSIS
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

    duplicate_dates = df["date"].duplicated().sum()

    missing_values = df.isnull().sum().sum()

    missing_close = df["close_price"].isnull().sum()

    missing_open = df["open_price"].isnull().sum()

    missing_shares = df["no_of_shares"].isnull().sum()

    invalid_close = (
        df["close_price"] <= 0
    ).sum()

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total Rows",
        f"{len(df):,}"
    )

    col2.metric(
        "Duplicate Dates",
        int(duplicate_dates)
    )

    col3.metric(
        "Missing Values",
        int(missing_values)
    )

    col4.metric(
        "Invalid Closing Prices",
        int(invalid_close)
    )

    st.markdown("---")

    st.subheader(
        "Missing Values by Column"
    )

    missing_df = (
        df.isnull()
        .sum()
        .reset_index()
    )

    missing_df.columns = [
        "Column",
        "Missing Values"
    ]

    fig = px.bar(
        missing_df,
        x="Column",
        y="Missing Values",
        title="Missing Values Analysis"
    )

    fig.update_layout(
        template="plotly_white"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    st.markdown("---")

    st.subheader(
        "Data Quality Summary"
    )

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

    st.dataframe(
        quality_summary,
        use_container_width=True,
        hide_index=True
    )

    st.markdown("---")

    st.subheader(
        "Duplicate Date Records"
    )

    duplicate_records = df[
        df["date"].duplicated(keep=False)
    ]

    if not duplicate_records.empty:

        st.dataframe(
            duplicate_records,
            use_container_width=True,
            hide_index=True
        )

    else:

        st.success(
            "No duplicate date records found."
        )

    st.subheader(
        "Invalid Closing Price Records"
    )

    invalid_records = df[
        df["close_price"] <= 0
    ]

    if not invalid_records.empty:

        st.dataframe(
            invalid_records,
            use_container_width=True,
            hide_index=True
        )

    else:

        st.success(
            "No zero or negative closing prices found."
        )


# ==========================================================
# 14. RAW DATA
# ==========================================================

elif menu == "📋 Raw Data":

    st.markdown(
        '<div class="section-title">Raw Stock Market Data</div>',
        unsafe_allow_html=True
    )

    selected_company = st.selectbox(
        "Select Company",
        list(stock_data.keys())
    )

    df = stock_data[selected_company].copy()

    st.write(
        f"Showing {len(df):,} records for {selected_company}"
    )

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True
    )

    csv = df.to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(
        "⬇️ Download Raw Data CSV",
        data=csv,
        file_name=f"{selected_company}_raw_data.csv",
        mime="text/csv"
    )


# ==========================================================
# 15. PROFESSIONAL FOOTER
# ==========================================================

st.markdown("---")

st.markdown("""
<div class="footer">

<b>STOCK MARKET ANALYTICS</b><br>

Financial Data Analysis & Visualization Portfolio Project<br>

Developed by Rachapalli Rajeswari<br>

SQL | PostgreSQL | Python | Pandas | Streamlit | Plotly<br>

Market Trends | Trading Insights | Company Performance

</div>
""", unsafe_allow_html=True)
