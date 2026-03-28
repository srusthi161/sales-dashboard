import streamlit as st
import pandas as pd
import plotly.express as px
from utils.helper import load_data

# ------------------ PAGE CONFIG ------------------
st.set_page_config(page_title="Sales Dashboard", layout="wide")

# ------------------ DARK THEME ------------------
st.markdown("""
    <style>
    body {
        background-color: #0E1117;
        color: white;
    }
    .stMetric {
        background-color: #1E1E1E;
        padding: 15px;
        border-radius: 10px;
    }
    </style>
""", unsafe_allow_html=True)

st.title("📊 Sales Analysis Dashboard")

# ------------------ FILE UPLOAD ------------------
st.sidebar.header("📂 Upload Data")

uploaded_file = st.sidebar.file_uploader("Upload your CSV file", type=["csv"])

if uploaded_file is not None:
    df = pd.read_csv(uploaded_file)
else:
    df = load_data()

# ------------------ DATA PREPROCESSING ------------------
# Convert Date if exists
if 'Date' in df.columns:
    df['Date'] = pd.to_datetime(df['Date'], errors='coerce')

# Create Revenue if not present
if 'Revenue' not in df.columns and 'Quantity' in df.columns and 'Price' in df.columns:
    df['Revenue'] = df['Quantity'] * df['Price']

# Create Profit if possible
if 'Cost' in df.columns:
    df['Cost_Total'] = df['Quantity'] * df['Cost']
    df['Profit'] = df['Revenue'] - df['Cost_Total']
else:
    df['Profit'] = 0

# Create Month column
if 'Date' in df.columns:
    df['Month'] = df['Date'].dt.to_period('M').astype(str)

# ------------------ SIDEBAR FILTERS ------------------
st.sidebar.header("🔍 Filters")

# Date filter
if 'Date' in df.columns:
    start_date, end_date = st.sidebar.date_input(
        "Select Date Range",
        [df['Date'].min(), df['Date'].max()]
    )
else:
    start_date, end_date = None, None

region = st.sidebar.multiselect("Region", df['Region'].unique()) if 'Region' in df.columns else []
category = st.sidebar.multiselect("Category", df['Category'].unique()) if 'Category' in df.columns else []

filtered_df = df.copy()

# Apply filters
if 'Date' in df.columns and start_date:
    filtered_df = filtered_df[
        (filtered_df['Date'] >= pd.to_datetime(start_date)) &
        (filtered_df['Date'] <= pd.to_datetime(end_date))
    ]

if region:
    filtered_df = filtered_df[filtered_df['Region'].isin(region)]

if category:
    filtered_df = filtered_df[filtered_df['Category'].isin(category)]

# ------------------ KPI CALCULATIONS ------------------
total_sales = filtered_df['Revenue'].sum() if 'Revenue' in filtered_df.columns else 0
total_profit = filtered_df['Profit'].sum() if 'Profit' in filtered_df.columns else 0
total_orders = filtered_df.shape[0]

profit_margin = (total_profit / total_sales * 100) if total_sales != 0 else 0

# Monthly growth
if 'Month' in filtered_df.columns:
    monthly_sales = filtered_df.groupby('Month')['Revenue'].sum().reset_index()
    monthly_sales['Growth %'] = monthly_sales['Revenue'].pct_change() * 100
    latest_growth = monthly_sales['Growth %'].iloc[-1] if len(monthly_sales) > 1 else 0
else:
    latest_growth = 0

# ------------------ KPI DISPLAY ------------------
col1, col2, col3, col4 = st.columns(4)

col1.metric("💰 Sales", f"₹{total_sales:,.0f}")
col2.metric("📈 Profit", f"₹{total_profit:,.0f}")
col3.metric("📊 Profit Margin", f"{profit_margin:.2f}%")
col4.metric("🚀 Monthly Growth", f"{latest_growth:.2f}%")

# ------------------ CHARTS ------------------
col1, col2 = st.columns(2)

if 'Region' in filtered_df.columns:
    fig1 = px.bar(filtered_df, x='Region', y='Revenue', color='Region',
                  title="Sales by Region")
    col1.plotly_chart(fig1, use_container_width=True)

if 'Date' in filtered_df.columns:
    fig2 = px.line(filtered_df, x='Date', y='Revenue',
                   title="Sales Over Time")
    col2.plotly_chart(fig2, use_container_width=True)

# ------------------ TOP PRODUCTS ------------------
if 'Product' in filtered_df.columns:
    st.subheader("🏆 Top Products")

    top_products = (
        filtered_df.groupby('Product')['Revenue']
        .sum()
        .sort_values(ascending=False)
    )

    st.bar_chart(top_products)

# ------------------ DATA TABLE ------------------
st.subheader("📋 Data Table")
st.dataframe(filtered_df)

# ------------------ DOWNLOAD ------------------
st.download_button(
    "⬇ Download Data",
    filtered_df.to_csv(index=False),
    file_name="sales_data.csv"
)