import pandas as pd
import plotly.express as px
import streamlit as st

from modules.data import get_clean_data
from modules.metrics import calculate_kpis

st.set_page_config(
    page_title="Bangalore Traffic Intelligence",
    page_icon="🚦",
    layout="wide",
    initial_sidebar_state="expanded",
)
from modules.auth import require_login   # add with your other imports

st.set_page_config(
    page_title="Bangalore Traffic Intelligence",
    page_icon="🚦",
    layout="wide",
    initial_sidebar_state="expanded",
)

require_login()   # add this line here
# -------------------------------------------------------------------
# LIGHT CORPORATE THEME — homepage only
# -------------------------------------------------------------------
st.markdown(
    """
    <style>
    .block-container {
        max-width: 1500px;
        padding-top: 1.6rem;
        padding-bottom: 3rem;
    }
    [data-testid="stAppViewContainer"] {
        background: #F5F7FB;
    }
    [data-testid="stSidebar"] {
        background: #FFFFFF;
        border-right: 1px solid #E7ECF3;
    }
    .hero {
        background: linear-gradient(115deg, #FFFFFF 0%, #EDF4FF 100%);
        border: 1px solid #E1EAF7;
        border-radius: 18px;
        padding: 26px 30px;
        margin-bottom: 18px;
    }
    .hero-kicker {
        color: #2563EB;
        font-size: 0.78rem;
        font-weight: 700;
        letter-spacing: 0.12em;
        text-transform: uppercase;
        margin-bottom: 8px;
    }
    .hero-title {
        color: #15233B;
        font-size: 2rem;
        line-height: 1.15;
        font-weight: 750;
        margin: 0;
    }
    .hero-copy {
        color: #607089;
        font-size: 1rem;
        margin-top: 10px;
        margin-bottom: 0;
    }
    .section-heading {
        color: #18263D;
        font-size: 1.12rem;
        font-weight: 700;
        margin: 8px 0 2px 0;
    }
    .section-subtitle {
        color: #738198;
        font-size: 0.86rem;
        margin-bottom: 12px;
    }
    [data-testid="stMetric"] {
        background: #FFFFFF;
        border: 1px solid #E6EBF2;
        border-radius: 14px;
        padding: 17px 18px;
        box-shadow: 0 2px 8px rgba(23, 42, 69, 0.035);
    }
    [data-testid="stMetricLabel"] {
        color: #65748B;
        font-weight: 600;
    }
    [data-testid="stMetricValue"] {
        color: #172B4D;
        font-weight: 750;
    }
    div[data-testid="stPlotlyChart"] {
        background: #FFFFFF;
        border: 1px solid #E7ECF3;
        border-radius: 14px;
        padding: 8px;
    }
    div[data-testid="stDataFrame"] {
        border: 1px solid #E7ECF3;
        border-radius: 12px;
    }
    .insight-card {
        background: #FFFFFF;
        border: 1px solid #E6EBF2;
        border-left: 4px solid #3478F6;
        border-radius: 12px;
        padding: 15px 17px;
        min-height: 94px;
    }
    .insight-label {
        color: #748198;
        font-size: 0.78rem;
        font-weight: 650;
        text-transform: uppercase;
        letter-spacing: .04em;
    }
    .insight-value {
        color: #172B4D;
        font-size: 1.12rem;
        font-weight: 750;
        margin-top: 5px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# -------------------------------------------------------------------
# HEADER
# -------------------------------------------------------------------
st.markdown(
    """
    <div class="hero">
        <div class="hero-kicker">Urban mobility • Safety intelligence</div>
        <div class="hero-title">Bangalore Traffic Intelligence</div>
        <p class="hero-copy">
            Explore traffic conditions, understand accident patterns and uncover
            data-led insights across Bangalore.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

try:
    df = get_clean_data().copy()
    if df.empty:
        st.warning("The selected dataset is empty. Upload a dataset from Data Management.")
        st.stop()

    # Normalize date safely for homepage filtering and trends.
    if "date" in df.columns:
        df["date"] = pd.to_datetime(df["date"], errors="coerce", dayfirst=True)

    # ----------------------------------------------------------------
    # FILTERS
    # ----------------------------------------------------------------
    st.markdown('<div class="section-heading">Explore the dataset</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="section-subtitle">Filters update the summary cards and charts below.</div>',
        unsafe_allow_html=True,
    )

    def reset_home_filters():
        for filter_key in ("home_date_range", "home_areas", "home_causes"):
            st.session_state.pop(filter_key, None)

    filter_cols = st.columns([1.15, 1.15, 1.15, 0.65])
    filtered = df.copy()

    if "date" in df.columns and df["date"].notna().any():
        min_date = df["date"].min().date()
        max_date = df["date"].max().date()
        with filter_cols[0]:
            selected_dates = st.date_input(
                "Date range",
                value=(min_date, max_date),
                min_value=min_date,
                max_value=max_date,
                key="home_date_range",
            )
        if isinstance(selected_dates, (tuple, list)) and len(selected_dates) == 2:
            start_date, end_date = selected_dates
            filtered = filtered[
                filtered["date"].dt.date.between(start_date, end_date)
            ]
        elif isinstance(selected_dates, (tuple, list)) and len(selected_dates) == 1:
            filtered = filtered[filtered["date"].dt.date == selected_dates[0]]

    if "area" in df.columns:
        area_options = sorted(df["area"].dropna().astype(str).unique().tolist())
        with filter_cols[1]:
            selected_areas = st.multiselect(
                "Area",
                options=area_options,
                default=area_options,
                key="home_areas",
                placeholder="Choose areas",
            )
        filtered = filtered[filtered["area"].astype(str).isin(selected_areas)]

    if "primary_cause" in df.columns:
        cause_options = sorted(
            df.loc[df["primary_cause"].notna(), "primary_cause"].astype(str).unique().tolist()
        )
        with filter_cols[2]:
            selected_causes = st.multiselect(
                "Primary cause",
                options=cause_options,
                default=cause_options,
                key="home_causes",
                placeholder="Choose causes",
            )
        filtered = filtered[filtered["primary_cause"].astype(str).isin(selected_causes)]

    with filter_cols[3]:
        st.write("")
        st.write("")
        st.button(
            "Reset filters",
            use_container_width=True,
            on_click=reset_home_filters,
        )

    if filtered.empty:
        st.info("No records match these filters. Adjust the selections to view results.")
        st.stop()

    # ----------------------------------------------------------------
    # KPI SUMMARY — values are calculated from the filtered records.
    # ----------------------------------------------------------------
    k = calculate_kpis(filtered)
    total_records = len(filtered)
    total_accidents = int(filtered["accident_count"].sum()) if "accident_count" in filtered else 0
    fatalities = int(filtered["fatalities"].sum()) if "fatalities" in filtered else 0
    areas_count = int(filtered["area"].nunique()) if "area" in filtered else 0
    accident_rows = int((filtered["accident_count"] > 0).sum()) if "accident_count" in filtered else 0

    st.markdown('<div class="section-heading">At a glance</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="section-subtitle">Key indicators for the currently selected data.</div>',
        unsafe_allow_html=True,
    )
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Dataset records", f"{total_records:,}")
    k2.metric("Accidents recorded", f"{total_accidents:,}")
    k3.metric("Fatalities", f"{fatalities:,}")
    k4.metric("Areas covered", f"{areas_count:,}")

    # Small context row makes the difference between rows and accidents explicit.
    coverage = ""
    if "date" in filtered.columns and filtered["date"].notna().any():
        coverage = (
            f"**Date coverage:** {filtered['date'].min():%d %b %Y} – "
            f"{filtered['date'].max():%d %b %Y}"
        )
    st.caption(
        f"{coverage}  •  {accident_rows:,} records contain one or more accidents "
        f"({(accident_rows / total_records * 100):.1f}% of filtered records)."
        if total_records else coverage
    )

    st.divider()

    # ----------------------------------------------------------------
    # CHARTS
    # ----------------------------------------------------------------
    st.markdown('<div class="section-heading">Accident patterns</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="section-subtitle">Compare locations, causes and changes over time.</div>',
        unsafe_allow_html=True,
    )

    chart_left, chart_right = st.columns(2)

    with chart_left:
        if {"area", "accident_count"}.issubset(filtered.columns):
            area_data = (
                filtered.groupby("area", dropna=False)["accident_count"]
                .sum()
                .sort_values(ascending=False)
                .head(10)
                .reset_index()
            )
            area_data["area"] = area_data["area"].fillna("Unknown").astype(str)
            fig_area = px.bar(
                area_data.sort_values("accident_count"),
                x="accident_count",
                y="area",
                orientation="h",
                title="Top 10 areas by accident count",
                labels={"accident_count": "Accidents", "area": "Area"},
                color="accident_count",
                color_continuous_scale=["#C7D9F7", "#2563EB"],
            )
            fig_area.update_layout(
                template="plotly_white",
                height=370,
                margin=dict(l=10, r=10, t=55, b=15),
                coloraxis_showscale=False,
                xaxis=dict(showgrid=True, gridcolor="#EDF1F6", zeroline=False),
                yaxis=dict(title=None),
                title_font=dict(size=16, color="#1B2B45"),
            )
            st.plotly_chart(fig_area, use_container_width=True)
        else:
            st.info("Area-wise chart requires `area` and `accident_count` columns.")

    with chart_right:
        if {"date", "accident_count"}.issubset(filtered.columns):
            trend_data = (
                filtered.dropna(subset=["date"])
                .groupby("date", as_index=False)["accident_count"]
                .sum()
                .sort_values("date")
            )
            if not trend_data.empty:
                fig_trend = px.line(
                    trend_data,
                    x="date",
                    y="accident_count",
                    title="Accident trend over time",
                    labels={"date": "Date", "accident_count": "Accidents"},
                    markers=False,
                )
                fig_trend.update_traces(line=dict(color="#2563EB", width=3))
                fig_trend.update_layout(
                    template="plotly_white",
                    height=370,
                    margin=dict(l=10, r=10, t=55, b=15),
                    xaxis=dict(showgrid=False, title=None),
                    yaxis=dict(showgrid=True, gridcolor="#EDF1F6", zeroline=False),
                    title_font=dict(size=16, color="#1B2B45"),
                )
                st.plotly_chart(fig_trend, use_container_width=True)
            else:
                st.info("No valid dates are available for the trend chart.")
        else:
            st.info("Trend chart requires `date` and `accident_count` columns.")

    second_left, second_right = st.columns(2)

    with second_left:
        if {"primary_cause", "accident_count"}.issubset(filtered.columns):
            cause_data = (
                filtered[filtered["accident_count"] > 0]
                .groupby("primary_cause")["accident_count"]
                .sum()
                .sort_values(ascending=False)
                .head(8)
                .reset_index()
            )
            if not cause_data.empty:
                fig_cause = px.bar(
                    cause_data.sort_values("accident_count"),
                    x="accident_count",
                    y="primary_cause",
                    orientation="h",
                    title="Leading accident causes",
                    labels={"accident_count": "Accidents", "primary_cause": "Cause"},
                    color_discrete_sequence=["#0F9D8A"],
                )
                fig_cause.update_layout(
                    template="plotly_white",
                    height=340,
                    margin=dict(l=10, r=10, t=55, b=15),
                    xaxis=dict(showgrid=True, gridcolor="#EDF1F6", title=None),
                    yaxis=dict(title=None),
                    title_font=dict(size=16, color="#1B2B45"),
                )
                st.plotly_chart(fig_cause, use_container_width=True)
            else:
                st.info("No accident causes found for the selected filters.")
        else:
            st.info("Cause chart requires `primary_cause` and `accident_count` columns.")

    with second_right:
        if {"accident_hour", "accident_count"}.issubset(filtered.columns):
            hour_data = filtered.dropna(subset=["accident_hour"]).copy()
            if not hour_data.empty:
                hour_data["accident_hour"] = pd.to_numeric(
                    hour_data["accident_hour"], errors="coerce"
                )
                hour_data = (
                    hour_data.dropna(subset=["accident_hour"])
                    .groupby("accident_hour", as_index=False)["accident_count"]
                    .sum()
                    .sort_values("accident_hour")
                )
                if not hour_data.empty:
                    hour_data["hour_label"] = hour_data["accident_hour"].astype(int).astype(str).str.zfill(2) + ":00"
                    fig_hour = px.bar(
                        hour_data,
                        x="hour_label",
                        y="accident_count",
                        title="Accidents by reported hour",
                        labels={"hour_label": "Hour", "accident_count": "Accidents"},
                        color_discrete_sequence=["#E59B35"],
                    )
                    fig_hour.update_layout(
                        template="plotly_white",
                        height=340,
                        margin=dict(l=10, r=10, t=55, b=15),
                        xaxis=dict(showgrid=False, title=None),
                        yaxis=dict(showgrid=True, gridcolor="#EDF1F6", title=None),
                        title_font=dict(size=16, color="#1B2B45"),
                    )
                    st.plotly_chart(fig_hour, use_container_width=True)
                else:
                    st.info("No valid accident-hour values are available.")
            else:
                st.info("No reported accident-hour values for the selected filters.")
        else:
            st.info("Hourly chart requires `accident_hour` and `accident_count` columns.")

    # ----------------------------------------------------------------
    # DATA-LED HIGHLIGHTS
    # ----------------------------------------------------------------
    st.divider()
    st.markdown('<div class="section-heading">Quick insights</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="section-subtitle">A few useful observations from the filtered records.</div>',
        unsafe_allow_html=True,
    )

    insight_cols = st.columns(3)
    if {"area", "accident_count"}.issubset(filtered.columns):
        area_totals = filtered.groupby("area")["accident_count"].sum()
        highest_area = str(area_totals.idxmax()) if not area_totals.empty else "N/A"
        highest_area_total = int(area_totals.max()) if not area_totals.empty else 0
    else:
        highest_area, highest_area_total = "N/A", 0

    if {"primary_cause", "accident_count"}.issubset(filtered.columns):
        cause_totals = (
            filtered[filtered["accident_count"] > 0]
            .groupby("primary_cause")["accident_count"].sum()
        )
        leading_cause = str(cause_totals.idxmax()) if not cause_totals.empty else "N/A"
    else:
        leading_cause = "N/A"

    if {"accident_hour", "accident_count"}.issubset(filtered.columns):
        hour_insight = filtered[["accident_hour", "accident_count"]].copy()
        hour_insight["accident_hour"] = pd.to_numeric(
            hour_insight["accident_hour"], errors="coerce"
        )
        hour_insight = hour_insight.dropna(subset=["accident_hour"])
        hour_totals = hour_insight.groupby("accident_hour")["accident_count"].sum()
        peak_hour = f"{int(hour_totals.idxmax()):02d}:00" if not hour_totals.empty else "N/A"
    else:
        peak_hour = "N/A"

    with insight_cols[0]:
        st.markdown(
            f'<div class="insight-card"><div class="insight-label">Highest accident area</div>'
            f'<div class="insight-value">{highest_area}</div>'
            f'<div style="color:#7B8798;font-size:.82rem">{highest_area_total:,} recorded accidents</div></div>',
            unsafe_allow_html=True,
        )
    with insight_cols[1]:
        st.markdown(
            f'<div class="insight-card"><div class="insight-label">Leading recorded cause</div>'
            f'<div class="insight-value">{leading_cause}</div></div>',
            unsafe_allow_html=True,
        )
    with insight_cols[2]:
        st.markdown(
            f'<div class="insight-card"><div class="insight-label">Peak reported hour</div>'
            f'<div class="insight-value">{peak_hour}</div></div>',
            unsafe_allow_html=True,
        )

    # ----------------------------------------------------------------
    # OPTIONAL RECORD PREVIEW + DOWNLOAD
    # ----------------------------------------------------------------
    with st.expander("View filtered records", expanded=False):
        st.caption(f"Showing {len(filtered):,} rows from the current filter selection.")
        st.dataframe(filtered, use_container_width=True, hide_index=True, height=340)
        csv_bytes = filtered.to_csv(index=False).encode("utf-8")
        st.download_button(
            "Download filtered data (CSV)",
            data=csv_bytes,
            file_name="bangalore_traffic_filtered.csv",
            mime="text/csv",
            use_container_width=False,
        )

    st.caption(
        "Note: This homepage summarizes the selected dataset. Accident counts are dataset totals, "
        "not exposure-adjusted risk rates or causal estimates."
    )

except Exception as e:
    st.error(f"Unable to load the dataset: {e}")
    st.caption(
        "Confirm that data/bangalore_traffic_master.csv exists, or upload a dataset "
        "from the Data Management page. Existing project pages and analytics are unchanged."
    )
