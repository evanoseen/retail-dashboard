import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

st.set_page_config(page_title="Canadian Retail Dashboard", layout="wide", page_icon="📊")

# ── Load Data ─────────────────────────────────────────────────────────────────
@st.cache_data
def load_data():
    df = pd.read_csv("data/sales_data.csv", parse_dates=["order_date"])
    df["year"]  = df["order_date"].dt.year
    df["month"] = df["order_date"].dt.to_period("M").astype(str)
    df["quarter"] = "Q" + df["order_date"].dt.quarter.astype(str) + " " + df["year"].astype(str)
    return df

df = load_data()

# ── Sidebar Filters ───────────────────────────────────────────────────────────
with st.sidebar:
    st.image("https://upload.wikimedia.org/wikipedia/commons/d/d9/Flag_of_Canada_%28Pantone%29.svg", width=80)
    st.title("Filters")

    years = sorted(df["year"].unique())
    selected_years = st.multiselect("Year", years, default=years)

    regions = sorted(df["region"].unique())
    selected_regions = st.multiselect("Region", regions, default=regions)

    categories = sorted(df["category"].unique())
    selected_cats = st.multiselect("Category", categories, default=categories)

    segments = sorted(df["segment"].unique())
    selected_segs = st.multiselect("Segment", segments, default=segments)

filtered = df[
    df["year"].isin(selected_years) &
    df["region"].isin(selected_regions) &
    df["category"].isin(selected_cats) &
    df["segment"].isin(selected_segs)
]

# ── Header ────────────────────────────────────────────────────────────────────
st.title("📊 Canadian Retail Sales Dashboard")
st.caption("2022–2024 · Interactive business intelligence report")
st.divider()

# ── KPI Row ───────────────────────────────────────────────────────────────────
k1, k2, k3, k4 = st.columns(4)

total_sales   = filtered["sales"].sum()
total_profit  = filtered["profit"].sum()
total_orders  = filtered["order_id"].nunique()
profit_margin = (total_profit / total_sales * 100) if total_sales else 0
avg_order     = total_sales / total_orders if total_orders else 0

k1.metric("💰 Total Revenue",    f"${total_sales:,.0f}")
k2.metric("📈 Total Profit",     f"${total_profit:,.0f}")
k3.metric("🎯 Profit Margin",    f"{profit_margin:.1f}%")
k4.metric("🛒 Avg Order Value",  f"${avg_order:,.0f}")

st.divider()

# ── Row 1: Revenue Trend + Category Breakdown ─────────────────────────────────
col1, col2 = st.columns([3, 2])

with col1:
    monthly = (
        filtered.groupby("month")[["sales", "profit"]]
        .sum().reset_index().sort_values("month")
    )
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=monthly["month"], y=monthly["sales"],
                             name="Revenue", line=dict(color="#2563EB", width=2.5), fill="tozeroy",
                             fillcolor="rgba(37,99,235,0.08)"))
    fig.add_trace(go.Scatter(x=monthly["month"], y=monthly["profit"],
                             name="Profit", line=dict(color="#16A34A", width=2, dash="dot")))
    fig.update_layout(title="Monthly Revenue & Profit Trend", xaxis_title="",
                      yaxis_title="CAD ($)", legend=dict(orientation="h", y=1.12),
                      height=320, margin=dict(t=50, b=30))
    fig.update_xaxes(tickangle=45, nticks=15)
    st.plotly_chart(fig, use_container_width=True)

with col2:
    cat_data = filtered.groupby("category")["sales"].sum().reset_index()
    fig2 = px.pie(cat_data, values="sales", names="category",
                  title="Revenue by Category",
                  color_discrete_sequence=["#2563EB", "#16A34A", "#F59E0B"],
                  hole=0.4)
    fig2.update_layout(height=320, margin=dict(t=50, b=10),
                       legend=dict(orientation="h", y=-0.1))
    st.plotly_chart(fig2, use_container_width=True)

# ── Row 2: Region Performance + Sub-category ─────────────────────────────────
col3, col4 = st.columns(2)

with col3:
    region_data = (
        filtered.groupby("region")[["sales", "profit"]]
        .sum().reset_index().sort_values("sales", ascending=True)
    )
    fig3 = go.Figure()
    fig3.add_trace(go.Bar(y=region_data["region"], x=region_data["sales"],
                          name="Revenue", orientation="h",
                          marker_color="#2563EB"))
    fig3.add_trace(go.Bar(y=region_data["region"], x=region_data["profit"],
                          name="Profit", orientation="h",
                          marker_color="#16A34A"))
    fig3.update_layout(title="Revenue & Profit by Region", barmode="group",
                       xaxis_title="CAD ($)", height=320,
                       margin=dict(t=50, b=10),
                       legend=dict(orientation="h", y=1.12))
    st.plotly_chart(fig3, use_container_width=True)

with col4:
    sub_data = (
        filtered.groupby("sub_category")["sales"]
        .sum().reset_index().sort_values("sales", ascending=False).head(10)
    )
    fig4 = px.bar(sub_data, x="sales", y="sub_category", orientation="h",
                  title="Top 10 Sub-Categories by Revenue",
                  color="sales", color_continuous_scale="Blues")
    fig4.update_layout(height=320, margin=dict(t=50, b=10),
                       yaxis_title="", xaxis_title="CAD ($)",
                       coloraxis_showscale=False)
    fig4.update_yaxes(categoryorder="total ascending")
    st.plotly_chart(fig4, use_container_width=True)

# ── Row 3: Segment + Quarterly ────────────────────────────────────────────────
col5, col6 = st.columns(2)

with col5:
    seg_data = (
        filtered.groupby(["segment", "category"])["sales"]
        .sum().reset_index()
    )
    fig5 = px.bar(seg_data, x="segment", y="sales", color="category",
                  title="Revenue by Segment & Category",
                  color_discrete_sequence=["#2563EB", "#16A34A", "#F59E0B"],
                  barmode="stack")
    fig5.update_layout(height=300, margin=dict(t=50, b=10),
                       yaxis_title="CAD ($)", xaxis_title="",
                       legend=dict(orientation="h", y=1.12))
    st.plotly_chart(fig5, use_container_width=True)

with col6:
    q_data = (
        filtered.groupby("quarter")["profit"]
        .sum().reset_index().sort_values("quarter")
    )
    colors_q = ["#EF4444" if v < 0 else "#16A34A" for v in q_data["profit"]]
    fig6 = go.Figure(go.Bar(x=q_data["quarter"], y=q_data["profit"],
                             marker_color=colors_q))
    fig6.update_layout(title="Quarterly Profit", xaxis_title="",
                       yaxis_title="CAD ($)", height=300,
                       margin=dict(t=50, b=10))
    fig6.update_xaxes(tickangle=45)
    st.plotly_chart(fig6, use_container_width=True)

# ── Raw Data Table ────────────────────────────────────────────────────────────
with st.expander("📋 View Raw Data"):
    st.dataframe(
        filtered[["order_date","region","segment","category","sub_category",
                  "quantity","discount","sales","profit"]]
        .sort_values("order_date", ascending=False),
        use_container_width=True
    )
    st.caption(f"{len(filtered):,} orders shown")

st.divider()
st.caption("Built by Evan Oseen · Business Intelligence Dashboard · Python + Streamlit + Plotly")
