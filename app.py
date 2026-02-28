# =====================================================
# MICROSOFT PRODUCT PERFORMANCE DASHBOARD
# Beginner-Friendly Streamlit App
# =====================================================

# -------------------------------
# STEP 1: INSTALL REQUIRED LIBRARIES
# Run this in your terminal BEFORE running the app:
# pip install streamlit pandas plotly openpyxl
# -------------------------------

# -------------------------------
# STEP 2: IMPORT LIBRARIES
# -------------------------------
import streamlit as st
import pandas as pd
import plotly.express as px

# -------------------------------
# STEP 3: PAGE CONFIGURATION
# -------------------------------
st.set_page_config(
    page_title="Microsoft Product Performance Dashboard",
    layout="wide"
)

# -------------------------------
# STEP 4: MICROSOFT THEME COLORS
# -------------------------------
MS_RED = "rgb(242,80,34)"
MS_GREEN = "rgb(127,186,0)"
MS_BLUE = "rgb(0,164,239)"
MS_YELLOW = "rgb(255,185,0)"
MS_GRAY = "rgb(115,115,115)"

# -------------------------------
# STEP 5: CUSTOM CSS STYLING
# -------------------------------
st.markdown(
    f"""
    <style>
        .main {{
            background-color: #f5f6fa;
        }}
        .kpi-card {{
            background-color: white;
            padding: 15px;
            border-radius: 10px;
            box-shadow: 0px 2px 6px rgba(0,0,0,0.08);
        }}
        .kpi-title {{
            color: {MS_GRAY};
            font-size: 14px;
        }}
        .kpi-value {{
            font-size: 26px;
            font-weight: bold;
        }}
    </style>
    """,
    unsafe_allow_html=True
)

# -------------------------------
# STEP 6: LOAD DATA
# -------------------------------
@st.cache_data
def load_data():
    # IMPORTANT: Make sure the Excel file is in the same folder as this app
    df = pd.read_excel("Microsoft_Product_Analysis.xlsx")

    # Clean numeric columns
    numeric_cols = [
        "Units Sold",
        "Revenue (USD)",
        "Customer Rating",
        "Market Share (%)"
    ]

    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # Convert dates
    if "Last Updated" in df.columns:
        df["Last Updated"] = pd.to_datetime(df["Last Updated"], errors="coerce")

    # Handle missing values
    df = df.fillna(0)

    return df


df = load_data()

# -------------------------------
# STEP 7: SIDEBAR FILTERS
# -------------------------------
st.sidebar.header(" Filters")

product_filter = st.sidebar.multiselect(
    "Select Product",
    options=sorted(df["Product Name"].unique()),
    default=sorted(df["Product Name"].unique())
)

category_filter = st.sidebar.multiselect(
    "Select Category",
    options=sorted(df["Category"].unique()),
    default=sorted(df["Category"].unique())
)

region_filter = st.sidebar.multiselect(
    "Select Region",
    options=sorted(df["Region"].unique()),
    default=sorted(df["Region"].unique())
)

# Release year slider
min_year = int(df["Release Year"].min())
max_year = int(df["Release Year"].max())

year_filter = st.sidebar.slider(
    "Release Year Range",
    min_year,
    max_year,
    (min_year, max_year)
)

# Rating filter
rating_filter = st.sidebar.slider(
    "Customer Rating Range",
    float(df["Customer Rating"].min()),
    float(df["Customer Rating"].max()),
    (
        float(df["Customer Rating"].min()),
        float(df["Customer Rating"].max())
    )
)

# Apply filters
filtered_df = df[
    (df["Product Name"].isin(product_filter))
    & (df["Category"].isin(category_filter))
    & (df["Region"].isin(region_filter))
    & (df["Release Year"].between(year_filter[0], year_filter[1]))
    & (df["Customer Rating"].between(rating_filter[0], rating_filter[1]))
]

# -------------------------------
# STEP 8: LOGO + TITLE
# -------------------------------
col_logo, col_title = st.columns([1, 5])

with col_logo:
    st.image("Microsoft.png", width=150)

with col_title:
    st.title(" Microsoft Product Performance Dashboard")
    st.caption("Executive product intelligence and performance insights")

# -------------------------------
# STEP 9: KPI CALCULATIONS
# -------------------------------
total_products = filtered_df["Product ID"].nunique()
total_units = filtered_df["Units Sold"].sum()
total_revenue = filtered_df["Revenue (USD)"].sum()
avg_rating = filtered_df["Customer Rating"].mean()
avg_market_share = filtered_df["Market Share (%)"].mean()

# Best product by revenue
if not filtered_df.empty:
    best_product = (
        filtered_df.groupby("Product Name")["Revenue (USD)"]
        .sum()
        .idxmax()
    )

    top_region = (
        filtered_df.groupby("Region")["Units Sold"]
        .sum()
        .idxmax()
    )
else:
    best_product = "N/A"
    top_region = "N/A"

# -------------------------------
# STEP 10: KPI DISPLAY
# -------------------------------
k1, k2, k3, k4 = st.columns(4)

k1.metric("Total Products", f"{total_products}")
k2.metric("Total Units Sold", f"{total_units:,.0f}")
k3.metric("Total Revenue", f"${total_revenue:,.2f}")
k4.metric("Avg Customer Rating", f"{avg_rating:.2f}")

k5, k6, k7 = st.columns(3)

k5.metric("Avg Market Share (%)", f"{avg_market_share:.2f}%")
k6.metric("Best Product", best_product)
k7.metric("Top Region", top_region)

st.markdown("---")

# -------------------------------
# STEP 11: CHARTS
# -------------------------------

# 1. Revenue by Product
fig1 = px.bar(
    filtered_df,
    x="Product Name",
    y="Revenue (USD)",
    title="Revenue by Product",
    color="Product Name",
    color_discrete_sequence=[MS_BLUE]
)
st.plotly_chart(fig1, use_container_width=True)

# 2. Units Sold by Region
fig2 = px.bar(
    filtered_df,
    x="Region",
    y="Units Sold",
    title="Units Sold by Region",
    color="Region",
    color_discrete_sequence=[MS_GREEN]
)
st.plotly_chart(fig2, use_container_width=True)

# 3. Revenue Trend by Release Year
trend_df = (
    filtered_df.groupby("Release Year")["Revenue (USD)"]
    .sum()
    .reset_index()
)

fig3 = px.line(
    trend_df,
    x="Release Year",
    y="Revenue (USD)",
    title="Revenue Trend by Release Year",
    markers=True
)
st.plotly_chart(fig3, use_container_width=True)

# 4. Avg Rating by Category
rating_df = (
    filtered_df.groupby("Category")["Customer Rating"]
    .mean()
    .reset_index()
)

fig4 = px.bar(
    rating_df,
    x="Category",
    y="Customer Rating",
    title="Average Customer Rating by Category",
    color="Category",
    color_discrete_sequence=[MS_YELLOW]
)
st.plotly_chart(fig4, use_container_width=True)

# 5. Market Share Pie
fig5 = px.pie(
    filtered_df,
    names="Product Name",
    values="Market Share (%)",
    title="Market Share Distribution",
    hole=0.5
)
st.plotly_chart(fig5, use_container_width=True)

# 6. Revenue by Category
fig6 = px.bar(
    filtered_df,
    x="Category",
    y="Revenue (USD)",
    title="Revenue by Category",
    color="Category",
    color_discrete_sequence=[MS_RED]
)
st.plotly_chart(fig6, use_container_width=True)

# -------------------------------
# DATASET PREVIEW
# -------------------------------
st.markdown("---")
st.subheader(" Filtered Dataset View")

st.dataframe(
    filtered_df,
    use_container_width=True,
    hide_index=True
)

# Optional download button
csv = filtered_df.to_csv(index=False).encode("utf-8")

st.download_button(
    label=" Download Filtered Data (CSV)",
    data=csv,
    file_name="filtered_microsoft_products.csv",
    mime="text/csv"
)

# -------------------------------
# STEP 12: EXECUTIVE INSIGHTS
# -------------------------------
st.markdown("##  Executive Insights")

if not filtered_df.empty:
    top_rev = (
        filtered_df.groupby("Product Name")["Revenue (USD)"]
        .sum()
        .sort_values(ascending=False)
        .head(1)
    )

    top_units = (
        filtered_df.groupby("Region")["Units Sold"]
        .sum()
        .sort_values(ascending=False)
        .head(1)
    )

    st.write(
        f"• **{top_rev.index[0]}** is currently the strongest revenue driver."
    )
    st.write(
        f"• **{top_units.index[0]}** leads in total units sold across regions."
    )
    st.write(
        "• Focus on high-rating categories to maximize customer satisfaction and retention."
    )
else:
    st.warning("No data available for the selected filters.")

# =====================================================
# STEP 13: HOW TO RUN (FOR BEGINNERS)
# =====================================================
# 1. Save this file as: app.py
# 2. Put Microsoft_Product_Analysis.xlsx in the SAME folder
# 3. Put Microsoft.png in the SAME folder
# 4. Open terminal in that folder
# 5. Run: streamlit run app.py
# =====================================================

# -------------------------------
# OPTIONAL DEPLOYMENT (STREAMLIT CLOUD)
# -------------------------------
# • Push project to GitHub
# • Go to share.streamlit.io
# • Deploy the repo
# -------------------------------
