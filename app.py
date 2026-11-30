"""Online Retail BI Dashboard (BIDM Assignment 3)."""
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

DATA_PATH = Path(__file__).parent / "data" / "online_retail_clean.csv"

st.set_page_config(page_title="Online Retail Dashboard", page_icon="🛍️", layout="wide")


@st.cache_data
def load_data() -> pd.DataFrame:
    df = pd.read_csv(DATA_PATH, parse_dates=["Date"])
    df["Customer Type"] = df["CustomerID"].apply(lambda x: "Registered" if pd.notna(x) else "Guest")
    return df


df = load_data()

st.title("🛍️ Online Retail Sales Dashboard")
st.caption("UK online gift retailer, Dec 2010 to Dec 2011. Source: UCI Online Retail dataset (CC BY 4.0).")

# ---------------- Sidebar filters ----------------
st.sidebar.header("Filters")
min_d, max_d = df["Date"].min().date(), df["Date"].max().date()
default_start = max(min_d, (df["Date"].max() - pd.Timedelta(days=89)).date())
date_range = st.sidebar.date_input("Date range", value=(default_start, max_d), min_value=min_d, max_value=max_d)
countries = st.sidebar.multiselect("Country", sorted(df["Country"].unique()), default=sorted(df["Country"].unique()))
groups = st.sidebar.multiselect("Product group", sorted(df["ProductGroup"].unique()), default=sorted(df["ProductGroup"].unique()))
ctypes = st.sidebar.multiselect("Customer type", ["Registered", "Guest"], default=["Registered", "Guest"])

if not (isinstance(date_range, tuple) and len(date_range) == 2):
    st.info("Pick both a start and an end date.")
    st.stop()
start, end = pd.Timestamp(date_range[0]), pd.Timestamp(date_range[1])

base = df[df["Country"].isin(countries) & df["ProductGroup"].isin(groups) & df["Customer Type"].isin(ctypes)]
cur = base[(base["Date"] >= start) & (base["Date"] <= end)]
if cur.empty:
    st.warning("No data matches the selected filters. Widen the date range or select more options.")
    st.stop()

span = (end - start) + pd.Timedelta(days=1)
prev = base[(base["Date"] >= start - span) & (base["Date"] < start)]


def kpis(d: pd.DataFrame) -> dict:
    orders = d["InvoiceNo"].nunique()
    rev = d["Revenue"].sum()
    return {
        "rev": rev,
        "orders": orders,
        "aov": rev / orders if orders else 0.0,
        "units": d["Quantity"].sum(),
        "cust": d["CustomerID"].nunique(),
    }


k, p = kpis(cur), kpis(prev)


def delta(key: str):
    if prev.empty or p[key] == 0:
        return None
    return f"{(k[key] - p[key]) / p[key] * 100:+.1f}% vs prev."


c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Revenue", f"£{k['rev']:,.0f}", delta("rev"))
c2.metric("Orders", f"{k['orders']:,}", delta("orders"))
c3.metric("Avg order value", f"£{k['aov']:,.2f}", delta("aov"))
c4.metric("Units sold", f"{k['units']:,}", delta("units"))
c5.metric("Active customers", f"{k['cust']:,}", delta("cust"))

# ---------------- Insight callout ----------------
by_group = cur.groupby("ProductGroup")["Revenue"].sum().sort_values(ascending=False)
by_country = cur.groupby("Country")["Revenue"].sum().sort_values(ascending=False)
top_g, top_c = by_group.index[0], by_country.index[0]
st.info(
    f"💡 **Insight:** {top_g} is the top product group with £{by_group.iloc[0]:,.0f} "
    f"({by_group.iloc[0] / k['rev']:.0%} of revenue). {top_c} leads countries "
    f"at {by_country.iloc[0] / k['rev']:.0%} of revenue."
)

# ---------------- Charts ----------------
left, right = st.columns(2)

trend = cur.set_index("Date").resample("W")["Revenue"].sum().reset_index()
left.plotly_chart(px.line(trend, x="Date", y="Revenue", markers=True, title="Weekly revenue trend"), width="stretch")

right.plotly_chart(
    px.bar(by_group.reset_index(), x="Revenue", y="ProductGroup", orientation="h", title="Revenue by product group", color="ProductGroup")
    .update_layout(showlegend=False, yaxis={"categoryorder": "total ascending"}),
    width="stretch",
)

left2, right2 = st.columns(2)
top_countries = by_country.head(10).reset_index()
left2.plotly_chart(
    px.bar(top_countries, x="Country", y="Revenue", title="Top 10 countries by revenue"),
    width="stretch",
)
orders = cur.groupby("Country").agg(Orders=("InvoiceNo", "nunique"), Revenue=("Revenue", "sum")).reset_index()
orders["AOV"] = orders["Revenue"] / orders["Orders"]
right2.plotly_chart(
    px.scatter(orders, x="Orders", y="AOV", size="Revenue", hover_name="Country", log_x=True, title="Orders vs average order value by country"),
    width="stretch",
)

st.plotly_chart(
    px.treemap(cur.groupby(["Country", "ProductGroup"])["Revenue"].sum().reset_index(), path=["Country", "ProductGroup"], values="Revenue", title="Revenue mix: country and product group"),
    width="stretch",
)

# ---------------- Download ----------------
st.download_button("⬇️ Download filtered data (CSV)", cur.drop(columns=["Customer Type"]).to_csv(index=False).encode("utf-8"), "filtered_retail_data.csv", "text/csv")
with st.expander("Preview filtered data"):
    st.dataframe(cur.head(200), width="stretch")
