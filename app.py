import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(
    page_title="Zippto Night Owl | Delivery Economics",
    page_icon="🌙",
    layout="wide"
)

# -------------------- PAGE STYLE --------------------
st.markdown("""
<style>
    .block-container {padding-top: 1.5rem; padding-bottom: 2rem;}
    [data-testid="stMetric"] {
        background: #171c2b;
        border: 1px solid #2b3448;
        padding: 14px 16px;
        border-radius: 12px;
    }
    [data-testid="stMetricLabel"] {font-size: 0.9rem;}
    [data-testid="stMetricValue"] {font-size: 1.65rem;}
    .section-note {color: #9aa4b2; font-size: 0.88rem;}
</style>
""", unsafe_allow_html=True)

# -------------------- LOAD DATA --------------------
@st.cache_data
def load_data():
    data = pd.read_csv("post_launch_orders.csv.gz", parse_dates=["created_at"])
    data["week_number"] = pd.to_numeric(data["week_number"], errors="coerce").fillna(0).astype(int)
    if "order_hour" not in data.columns:
        data["order_hour"] = pd.to_datetime(data["created_at"]).dt.hour
    return data

df = load_data()

# -------------------- SIDEBAR FILTERS --------------------
with st.sidebar:
    st.title("Explore the data")
    st.caption("Filters apply to all charts and tables.")
    cities = sorted(df["city"].dropna().unique())
    periods = [p for p in ["Day", "Night"] if p in df["time_period"].dropna().unique()]
    weeks = sorted(df["week_number"].dropna().unique())
    groups = ["All"] + sorted(df["experiment_group"].dropna().unique())

    selected_cities = st.multiselect("City", cities, default=cities)
    selected_periods = st.multiselect("Time period", periods, default=periods)
    selected_weeks = st.multiselect("Week number", weeks, default=weeks)
    selected_group = st.selectbox("Experiment group", groups)

    st.divider()
    st.caption("Night = orders placed from 00:00 to 03:59 IST.")
    st.caption("Week 0 represents the pre-launch period; the analysis dashboard is post-launch.")

filtered = df[
    df["city"].isin(selected_cities)
    & df["time_period"].isin(selected_periods)
    & df["week_number"].isin(selected_weeks)
].copy()

if selected_group != "All":
    filtered = filtered[filtered["experiment_group"] == selected_group]

# -------------------- HEADER --------------------
st.title("🌙 Zippto Night Owl")
st.subheader("Are late-night deliveries creating or destroying contribution?")
st.markdown(
    "Post-launch analysis | 28 September 2026 onward | All timestamps in IST"
)

if filtered.empty:
    st.warning("No orders match these filters. Change one or more selections.")
    st.stop()

# -------------------- KPI ROWS --------------------
order_count = len(filtered)
gmv = filtered["gmv"].sum()
aov = filtered["gmv"].mean()
on_time_pct = filtered["on_time"].mean() * 100 if "on_time" in filtered else np.nan
variable_per_order = filtered["variable_contribution"].mean()

night_filtered = filtered[filtered["time_period"] == "Night"]
if len(night_filtered) and "fully_loaded_contribution_proxy" in night_filtered:
    night_fully_loaded = night_filtered["fully_loaded_contribution_proxy"].mean()
else:
    night_fully_loaded = np.nan

repeat_customers = (filtered.groupby("customer_id").size() >= 2).sum()
unique_customers = filtered["customer_id"].nunique()
repeat_rate = repeat_customers / unique_customers * 100 if unique_customers else 0

st.markdown("### Business snapshot")
k1, k2, k3, k4 = st.columns(4)
k1.metric("Delivered orders", f"{order_count:,}")
k2.metric("Gross merchandise value", f"₹{gmv:,.0f}")
k3.metric("Average order value", f"₹{aov:,.2f}")
k4.metric("On-time delivery", f"{on_time_pct:.1f}%" if pd.notna(on_time_pct) else "N/A")

k5, k6, k7, k8 = st.columns(4)
k5.metric("Variable contribution / order", f"₹{variable_per_order:,.2f}")
k6.metric(
    "Night contribution proxy / order",
    f"₹{night_fully_loaded:,.2f}" if pd.notna(night_fully_loaded) else "Select Night"
)
k7.metric("Repeat rate in filtered data", f"{repeat_rate:.1f}%")
k8.metric("Unique customers", f"{unique_customers:,}")

st.markdown(
    '<div class="section-note">The night contribution figure is a fully-loaded proxy: '
    'the city-level fixed night-store cost is allocated across that city’s night orders. '
    'Variable contribution excludes fixed store costs.</div>',
    unsafe_allow_html=True
)
# -------------------- CHALLENGE QUESTIONS --------------------
st.divider()

with st.expander("View answers to all 12 challenge questions", expanded=False):

    st.header("Zippto Night Owl — Challenge Answers")

    st.caption(
        "These are the final answers for the complete analysis period "
        "and are independent of the dashboard filters."
    )

    # Questions 1–6
    st.subheader("Orders, revenue and delivery performance")

    answers_1_6 = pd.DataFrame([
        {
            "Question": "Q1. Cleaned delivered orders",
            "Answer": "316,981 orders"
        },
        {
            "Question": "Q2. Highest net GMV city since launch",
            "Answer": "Bengaluru — ₹3,21,23,771.74"
        },
        {
            "Question": "Q3. Night order share since launch",
            "Answer": "16.89%"
        },
        {
            "Question": "Q4. AOV — Day vs Night",
            "Answer": "Day ₹575.30 | Night ₹475.08"
        },
        {
            "Question": "Q5. On-time delivery — Day vs Night",
            "Answer": "Day 66.58% | Night 80.31%"
        },
        {
            "Question": "Q6. Final contribution per order",
            "Answer": "Day ₹94.88 | Night -₹25.62"
        }
    ])

    st.dataframe(
        answers_1_6,
        use_container_width=True,
        hide_index=True
    )

    # Questions 7–12
    st.subheader("Profitability, customer behaviour and experiment")

    answers_7_12 = pd.DataFrame([
        {
            "Question": "Q7. City with most negative night contribution/order",
            "Answer": "Hyderabad — -₹56.49"
        },
        {
            "Question": "Q8. Night repeat customer rate",
            "Answer": "85.72%"
        },
        {
            "Question": "Q9. Refund rate — Day vs Night",
            "Answer": "Day 1.81% | Night 2.72%"
        },
        {
            "Question": "Q10. Duplicate order rows removed",
            "Answer": "3,702 rows"
        },
        {
            "Question": "Q11. Raw UTC timestamp rows",
            "Answer": "102,224 rows"
        },
        {
            "Question": "Q12. Free-delivery experiment lift",
            "Answer": "+14.85% night orders per assigned user"
        }
    ])

    st.dataframe(
        answers_7_12,
        use_container_width=True,
        hide_index=True
    )

    # Q2 full city ranking
    st.subheader("Q2. Net GMV by city")

    city_gmv_answers = pd.DataFrame([
        {"City": "Bengaluru", "Net GMV (₹)": 32123771.74},
        {"City": "Mumbai", "Net GMV (₹)": 29164027.49},
        {"City": "Gurugram", "Net GMV (₹)": 17017372.66},
        {"City": "Hyderabad", "Net GMV (₹)": 16815852.52}
    ])

    st.dataframe(
        city_gmv_answers.style.format(
            {"Net GMV (₹)": "₹{:,.2f}"}
        ),
        use_container_width=True,
        hide_index=True
    )

    # Important financial interpretation
    st.subheader("Overall business conclusion")

    st.warning(
        "Night operations generated ₹13,45,906.95 in variable contribution, "
        "but incurred ₹20,97,600 in fixed night-store costs. "
        "The resulting night contribution was -₹7,51,693.05, "
        "or -₹25.62 per night order."
    )

    st.info(
        "Free delivery increased night-order frequency by 14.85%, "
        "but reduced adjusted contribution per assigned customer "
        "by ₹12.73 compared with control."
    )
# -------------------- HOURLY DEMAND & CONTRIBUTION --------------------
st.divider()
st.header("1. When do orders arrive?")
hourly = (
    filtered.groupby(["order_hour", "time_period"])
    .agg(
        orders=("order_id", "count"),
        variable_contribution=("variable_contribution", "sum"),
        contribution_per_order=("variable_contribution", "mean")
    )
    .reset_index()
    .sort_values("order_hour")
)

left, right = st.columns(2)
with left:
    fig_orders = px.bar(
        hourly,
        x="order_hour",
        y="orders",
        color="time_period",
        barmode="group",
        labels={
            "order_hour": "Order hour (IST)",
            "orders": "Delivered orders",
            "time_period": "Period"
        },
        title="Delivered orders by hour"
    )
    fig_orders.update_xaxes(dtick=1, title="Hour of day (00–23)")
    fig_orders.update_layout(legend_title_text="", height=390, margin=dict(l=10,r=10,t=55,b=10))
    st.plotly_chart(fig_orders, use_container_width=True)

with right:
    fig_margin = px.bar(
        hourly, x="order_hour", y="contribution_per_order", color="time_period",
        barmode="group",
        labels={"order_hour": "Order hour (IST)", "contribution_per_order": "₹ per order", "time_period": "Period"},
        title="Variable contribution per order by hour"
    )
    fig_margin.add_hline(y=0, line_dash="dash", line_color="#9aa4b2")
    fig_margin.update_xaxes(dtick=1, title="Hour of day (00–23)")
    fig_margin.update_layout(legend_title_text="", height=390, margin=dict(l=10,r=10,t=55,b=10))
    st.plotly_chart(fig_margin, use_container_width=True)

# -------------------- WEEKLY TREND --------------------
st.divider()
st.header("2. Is night demand sustaining over time?")
weekly = (
    filtered.groupby(["week_number", "time_period"])
    .agg(
        orders=("order_id", "count"),
        variable_contribution=("variable_contribution", "sum")
    )
    .reset_index()
)
weekly = weekly[weekly["week_number"] > 0]

if not weekly.empty:
    w1, w2 = st.columns(2)
    with w1:
        fig_week_orders = px.line(
            weekly, x="week_number", y="orders", color="time_period",
            markers=True,
            labels={"week_number": "Week since launch", "orders": "Delivered orders", "time_period": "Period"},
            title="Weekly delivered orders"
        )
        fig_week_orders.update_layout(legend_title_text="", height=380)
        st.plotly_chart(fig_week_orders, use_container_width=True)
    with w2:
        fig_week_cm = px.bar(
            weekly, x="week_number", y="variable_contribution", color="time_period",
            barmode="group",
            labels={"week_number": "Week since launch", "variable_contribution": "Variable contribution (₹)", "time_period": "Period"},
            title="Weekly variable contribution"
        )
        fig_week_cm.add_hline(y=0, line_dash="dash", line_color="#9aa4b2")
        fig_week_cm.update_layout(legend_title_text="", height=380)
        st.plotly_chart(fig_week_cm, use_container_width=True)
else:
    st.info("Select one or more post-launch weeks to see the weekly trend.")

# -------------------- CITY PROFITABILITY --------------------
st.divider()
st.header("3. Which cities are closest to night profitability?")
city_night = filtered[filtered["time_period"] == "Night"].copy()

if not city_night.empty and "fully_loaded_contribution_proxy" in city_night.columns:
    city_summary = (
        city_night.groupby("city")
        .agg(
            night_orders=("order_id", "count"),
            variable_cm_per_order=("variable_contribution", "mean"),
            fully_loaded_cm_per_order=("fully_loaded_contribution_proxy", "mean")
        )
        .reset_index()
        .sort_values("fully_loaded_cm_per_order")
    )
    city_long = city_summary.melt(
        id_vars=["city", "night_orders"],
        value_vars=["variable_cm_per_order", "fully_loaded_cm_per_order"],
        var_name="measure", value_name="contribution_per_order"
    )
    city_long["measure"] = city_long["measure"].map({
        "variable_cm_per_order": "Before fixed store cost",
        "fully_loaded_cm_per_order": "After allocated fixed store cost"
    })
    fig_city = px.bar(
        city_long, x="contribution_per_order", y="city", color="measure",
        barmode="group", orientation="h",
        hover_data=["night_orders"],
        labels={
            "contribution_per_order": "Contribution per night order (₹)",
            "city": "City", "measure": "Measure", "night_orders": "Night orders"
        },
        title="Night contribution per order by city"
    )
    fig_city.add_vline(x=0, line_dash="dash", line_color="#9aa4b2")
    fig_city.update_layout(legend_title_text="", height=420)
    st.plotly_chart(fig_city, use_container_width=True)
    st.caption(
        "Fully-loaded figures are allocation proxies using 57 night windows and the "
        "night-enabled store count. They are not a causal estimate of incremental store cost."
    )
else:
    st.info("Select Night in the time-period filter to view city night profitability.")

# -------------------- EXPERIMENT --------------------
st.divider()
st.header("4. Free-delivery experiment")
if "experiment_group" in filtered.columns:
    exp = (
        filtered[filtered["time_period"] == "Night"]
        .groupby("experiment_group")
        .agg(
            night_orders=("order_id", "count"),
            active_customers=("customer_id", "nunique"),
            gmv=("gmv", "sum"),
            variable_contribution=("variable_contribution", "sum")
        )
        .reset_index()
    )
    if not exp.empty:
        st.dataframe(exp.round(2), use_container_width=True, hide_index=True)
        st.caption(
            "These figures are descriptive for the selected filters. The experiment's "
            "causal comparison should use all assigned customers, including customers "
            "with zero night orders, as done in the analysis notebook."
        )

# -------------------- DETAIL TABLES --------------------
st.divider()
with st.expander("View city-level summary"):
    city_table = filtered.groupby("city").agg(
        orders=("order_id", "count"),
        gmv=("gmv", "sum"),
        aov=("gmv", "mean"),
        on_time_pct=("on_time", "mean"),
        variable_contribution=("variable_contribution", "sum"),
        variable_contribution_per_order=("variable_contribution", "mean")
    ).reset_index()
    city_table["on_time_pct"] *= 100
    st.dataframe(city_table.round(2), use_container_width=True, hide_index=True)

with st.expander("View latest 100 orders"):
    columns_to_show = [
        c for c in [
            "order_id", "customer_id", "city", "created_at", "time_period",
            "experiment_group", "gmv", "net_gmv", "refund_gmv",
            "on_time", "variable_contribution", "fully_loaded_contribution_proxy"
        ] if c in filtered.columns
    ]
    st.dataframe(
        filtered[columns_to_show].sort_values("created_at", ascending=False).head(100),
        use_container_width=True, hide_index=True
    )

st.caption(
    "Source: cleaned Zippto order data. Night is 00:00–03:59 IST. "
    "Contribution calculations and assumptions are documented in the project report."
)
