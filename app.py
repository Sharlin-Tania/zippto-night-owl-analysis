import streamlit as st
import pandas as pd
import numpy as np
import altair as alt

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
