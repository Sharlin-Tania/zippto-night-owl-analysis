import streamlit as st
import pandas as pd
import numpy as np

st.set_page_config(page_title="Zippto Night Owl", layout="wide")
st.title("Zippto Night Owl — Night Delivery Economics")
st.caption("Cleaned delivered orders since 28 September 2026 | IST")

@st.cache_data
def load_data():
    df = pd.read_csv("post_launch_orders.csv.gz", parse_dates=["created_at"])
    df["week_number"] = pd.to_numeric(df["week_number"], errors="coerce").fillna(0).astype(int)
    return df

df = load_data()
cities = sorted(df.city.dropna().unique())
periods = ["Day", "Night"]
weeks = sorted(df.week_number.unique())
groups = ["All"] + sorted(df.experiment_group.dropna().unique())

with st.sidebar:
    st.header("Filters")
    city_sel = st.multiselect("City", cities, default=cities)
    period_sel = st.multiselect("Hour band", periods, default=periods)
    week_sel = st.multiselect("Week number (0 = pre-launch not included)", weeks, default=weeks)
    group_sel = st.selectbox("Experiment group", groups, index=0)

f = df[
    df.city.isin(city_sel)
    & df.time_period.isin(period_sel)
    & df.week_number.isin(week_sel)
].copy()
if group_sel != "All":
    f = f[f.experiment_group == group_sel]

if f.empty:
    st.warning("No orders match the selected filters.")
    st.stop()

orders = len(f)
gmv = f.gmv.sum()
aov = f.gmv.mean()
variable_margin = f.variable_contribution.sum()
variable_margin_per_order = f.variable_contribution.mean()
on_time = f.on_time.mean() * 100
repeat_customers = (f.groupby("customer_id").size() >= 2).sum()
customers = f.customer_id.nunique()
repeat_rate = repeat_customers / customers * 100 if customers else 0

# Fully-loaded proxy uses city-level fixed-cost allocation across all launch night orders.
fully_loaded = f.fully_loaded_contribution_proxy.mean()

c1,c2,c3,c4 = st.columns(4)
c1.metric("Delivered orders", f"{orders:,}")
c2.metric("GMV", f"₹{gmv:,.0f}")
c3.metric("AOV", f"₹{aov:,.2f}")
c4.metric("On-time", f"{on_time:.1f}%")
c5,c6,c7,c8 = st.columns(4)
c5.metric("Variable contribution/order", f"₹{variable_margin_per_order:,.2f}")
c6.metric("Fully-loaded contribution proxy/order", f"₹{fully_loaded:,.2f}")
c7.metric("Repeat rate in filtered data", f"{repeat_rate:.1f}%")
c8.metric("Unique customers", f"{customers:,}")

st.subheader("Orders and contribution by hour band")
band = f.groupby("time_period").agg(
    orders=("order_id","count"),
    gmv=("gmv","sum"),
    variable_contribution=("variable_contribution","sum"),
    avg_contribution=("variable_contribution","mean")
).reset_index()
st.dataframe(band, use_container_width=True, hide_index=True)

st.subheader("Weekly performance")
weekly = f.groupby(["week_number","time_period"]).agg(
    orders=("order_id","count"),
    gmv=("gmv","sum"),
    variable_contribution=("variable_contribution","sum")
).reset_index()
st.line_chart(weekly.pivot(index="week_number",columns="time_period",values="orders").fillna(0))
st.bar_chart(weekly.pivot(index="week_number",columns="time_period",values="variable_contribution").fillna(0))

st.subheader("City drill-down")
city = f.groupby("city").agg(
    orders=("order_id","count"),
    gmv=("gmv","sum"),
    aov=("gmv","mean"),
    refund_gmv=("refund_gmv","sum"),
    on_time_pct=("on_time","mean"),
    variable_contribution=("variable_contribution","sum"),
    variable_contribution_per_order=("variable_contribution","mean"),
    fully_loaded_contribution_proxy=("fully_loaded_contribution_proxy","mean")
).reset_index()
city["on_time_pct"] *= 100
st.dataframe(city.round(2), use_container_width=True, hide_index=True)

st.subheader("Order-level drill-down")
st.dataframe(
    f[["order_id","customer_id","city","created_at","time_period","experiment_group",
       "gmv","net_gmv","refund_gmv","on_time","variable_contribution",
       "fully_loaded_contribution_proxy"]].sort_values("created_at",ascending=False).head(500),
    use_container_width=True, hide_index=True
)
st.caption("Contribution proxy allocates the full-period city night-store cost across that city's night orders. Variable contribution is shown separately. Filters do not change the underlying 57-night fixed-cost allocation.")
