import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(page_title="Seasonal Shark Migration", layout="wide", page_icon="")


np.random.seed(42)

def make_basking_data():
    sharks = [f"BS-{i:03d}" for i in range(1, 11)]
    rows = []
    for sid in sharks:
        n = np.random.randint(40, 100)
        start_lat = np.random.uniform(25, 35)
        start_lon = np.random.uniform(-75, -55)
        dates = pd.date_range("2006-01-01", periods=n, freq="7D") + pd.Timedelta(days=np.random.randint(0, 200))
        for i, d in enumerate(dates):
            # Seasonal lat drift: north in summer, south in winter
            seasonal_shift = 10 * np.sin((d.month - 3) * np.pi / 6)
            lat = start_lat + seasonal_shift + np.random.normal(0, 1.5)
            lon = start_lon + i * np.random.uniform(-0.3, 0.5) + np.random.normal(0, 0.8)
            depth = max(0, 20 + 80 * max(0, np.sin((d.month - 6) * np.pi / 6)) + np.random.normal(0, 15))
            rows.append({"shark_id": sid, "date": d, "lat": lat, "lon": lon, "depth_m": round(depth, 1),
                         "month": d.month, "season": ["Winter","Winter","Spring","Spring","Spring",
                                                       "Summer","Summer","Summer","Fall","Fall","Fall","Winter"][d.month-1]})
    return pd.DataFrame(rows)

def make_white_shark_data():
    sharks = [f"WS-{i:03d}" for i in range(1, 9)]
    rows = []
    for sid in sharks:
        n = np.random.randint(30, 80)
        start_lat = np.random.uniform(30, 40)
        start_lon = np.random.uniform(-125, -115)
        dates = pd.date_range("2015-01-01", periods=n, freq="10D") + pd.Timedelta(days=np.random.randint(0, 300))
        for i, d in enumerate(dates):
            seasonal_shift = -6 * np.sin((d.month - 3) * np.pi / 6)
            lat = start_lat + seasonal_shift + np.random.normal(0, 1.2)
            lon = start_lon + i * np.random.uniform(-0.2, 0.3) + np.random.normal(0, 0.6)
            depth = max(0, 15 + 120 * abs(np.sin((d.month) * np.pi / 12)) + np.random.normal(0, 20))
            rows.append({"shark_id": sid, "date": d, "lat": lat, "lon": lon, "depth_m": round(depth, 1),
                         "month": d.month, "season": ["Winter","Winter","Spring","Spring","Spring",
                                                       "Summer","Summer","Summer","Fall","Fall","Fall","Winter"][d.month-1]})
    return pd.DataFrame(rows)

@st.cache_data
def load_data():
  
    try:
        basking = pd.read_csv("basking_clean.csv", parse_dates=["date"])
    except Exception:
        basking = make_basking_data()
    try:
        white = pd.read_csv("white_shark_clean.csv", parse_dates=["date"])
    except Exception:
        white = make_white_shark_data()
    return basking, white

basking, white = load_data()

season_colors = {"Spring": "#4CAF50", "Summer": "#FF9800", "Fall": "#F44336", "Winter": "#2196F3"}

# ── Header 
st.title("Seasonal Shark Migration")
st.markdown("**Christina Martinez** · Basking Sharks (North Atlantic) & Juvenile White Sharks (NE Pacific)")
st.divider()

# ── Sidebar filters 
with st.sidebar:
    st.header("Filters")
    species = st.radio("Species", ["Basking Sharks", "White Sharks", "Both"])
    seasons = st.multiselect("Seasons", ["Spring", "Summer", "Fall", "Winter"],
                             default=["Spring", "Summer", "Fall", "Winter"])
    st.divider()


def filter_df(df):
    return df[df["season"].isin(seasons)] if seasons else df

b = filter_df(basking)
w = filter_df(white)

# ── Tabs 
tab1, tab2, tab3 = st.tabs(["Migration Map", "Depth by Season", "Summary Stats"])

# ── 1: Animated Migration Map 
with tab1:
    st.subheader("Migration Tracks by Season")
    st.caption("Each point is one location fix. Color = season.")

    if species == "Basking Sharks":
        plot_df = b.copy()
        plot_df["species"] = "Basking"
    elif species == "White Sharks":
        plot_df = w.copy()
        plot_df["species"] = "White"
    else:
        b2 = b.copy(); b2["species"] = "Basking"
        w2 = w.copy(); w2["species"] = "White"
        plot_df = pd.concat([b2, w2])

    plot_df = plot_df.sort_values("date")
    plot_df["date_str"] = plot_df["date"].dt.strftime("%Y-%m")

    # Detect actual column names from real data
    id_col    = next((c for c in ["ptt", "shark_id", "id"] if c in plot_df.columns), plot_df.columns[0])
    depth_col = next((c for c in ["depth_max", "depth_m", "depth_min"] if c in plot_df.columns), None)
    hover = {"date_str": True, "lat": ":.2f", "lon": ":.2f", id_col: True}
    if depth_col:
        hover[depth_col] = True

    fig_map = px.scatter_geo(
        plot_df,
        lat="lat", lon="lon",
        color="season",
        color_discrete_map=season_colors,
        symbol="species" if species == "Both" else None,
        hover_data=hover,
        animation_frame="date_str",
        size_max=8,
        opacity=0.75,
        title="Shark Locations Over Time",
        projection="natural earth"
    )

    if species in ["Basking Sharks", "Both"]:
        fig_map.update_geos(
            lataxis_range=[-10, 55], lonaxis_range=[-85, -25],
            showland=True, landcolor="#e8e8e8",
            showocean=True, oceancolor="#cce5ff",
            showcoastlines=True, coastlinecolor="gray"
        )
    else:
        fig_map.update_geos(
            lataxis_range=[20, 55], lonaxis_range=[-135, -105],
            showland=True, landcolor="#e8e8e8",
            showocean=True, oceancolor="#cce5ff",
            showcoastlines=True, coastlinecolor="gray"
        )

    fig_map.update_layout(height=550, margin=dict(l=0, r=0, t=40, b=0))
    st.plotly_chart(fig_map, use_container_width=True)

# ── 2: Depth by Season 
with tab2:
    st.subheader("Diving Depth Distribution by Season")
    st.caption("How deep do sharks go in each season?")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("**Basking Sharks**")
        fig_b = px.box(
            b, x="season", y=next((c for c in ["depth_max","depth_m"] if c in b.columns), b.columns[0]),
            color="season",
            color_discrete_map=season_colors,
            category_orders={"season": ["Spring", "Summer", "Fall", "Winter"]},
            points="outliers",
            labels={"depth_m": "Depth (m)", "season": "Season"},
            title="Basking Shark Depth"
        )
        fig_b.update_yaxes(autorange="reversed")
        fig_b.update_layout(showlegend=False, height=420)
        st.plotly_chart(fig_b, use_container_width=True)

    with col2:
        st.markdown("**Juvenile White Sharks**")
        fig_w = px.box(
            w, x="season", y=next((c for c in ["depth_max","depth_m"] if c in w.columns), w.columns[0]),
            color="season",
            color_discrete_map=season_colors,
            category_orders={"season": ["Spring", "Summer", "Fall", "Winter"]},
            points="outliers",
            labels={"depth_m": "Depth (m)", "season": "Season"},
            title="White Shark Depth"
        )
        fig_w.update_yaxes(autorange="reversed")
        fig_w.update_layout(showlegend=False, height=420)
        st.plotly_chart(fig_w, use_container_width=True)

    st.divider()
    st.markdown("**Average depth by month**")
    depth_col_b = next((c for c in ["depth_max","depth_m"] if c in b.columns), b.columns[0])
    b_monthly = b.groupby("month")[depth_col_b].mean().reset_index()
    b_monthly["species"] = "Basking"
    depth_col_w = next((c for c in ["depth_max","depth_m"] if c in w.columns), w.columns[0])
    w_monthly = w.groupby("month")[depth_col_w].mean().reset_index()
    w_monthly["species"] = "White"
    monthly = pd.concat([b_monthly, w_monthly])
    month_names = {1:"Jan",2:"Feb",3:"Mar",4:"Apr",5:"May",6:"Jun",
                   7:"Jul",8:"Aug",9:"Sep",10:"Oct",11:"Nov",12:"Dec"}
    monthly["month_name"] = monthly["month"].map(month_names)

    fig_line = px.line(
        monthly, x="month", y="depth_m", color="species",
        markers=True,
        labels={"depth_m": "Avg Depth (m)", "month": "Month"},
        color_discrete_map={"Basking": "#1976D2", "White": "#E53935"}
    )
    fig_line.update_xaxes(tickvals=list(range(1,13)), ticktext=list(month_names.values()))
    fig_line.update_yaxes(autorange="reversed")
    fig_line.update_layout(height=350)
    st.plotly_chart(fig_line, use_container_width=True)

# ── 3: Summary Stats 
with tab3:
    st.subheader("Summary Statistics")
    c1, c2, c3, c4 = st.columns(4)
    b_id = next((c for c in ["ptt","shark_id","id"] if c in basking.columns), basking.columns[0])
    w_id = next((c for c in ["ptt","shark_id","id"] if c in white.columns), white.columns[0])
    c1.metric("Basking Sharks", basking[b_id].nunique(), "individuals")
    c2.metric("Basking Fixes", f"{len(basking):,}", "location records")
    c3.metric("White Sharks", white[w_id].nunique(), "individuals")
    c4.metric("White Fixes", f"{len(white):,}", "location records")

    st.divider()
    st.markdown("**Observations per season**")
    season_order = ["Spring", "Summer", "Fall", "Winter"]
    b_sc = basking["season"].value_counts().reindex(season_order).reset_index()
    b_sc.columns = ["season", "count"]; b_sc["species"] = "Basking"
    w_sc = white["season"].value_counts().reindex(season_order).reset_index()
    w_sc.columns = ["season", "count"]; w_sc["species"] = "White"
    sc = pd.concat([b_sc, w_sc])

    fig_bar = px.bar(
        sc, x="season", y="count", color="species", barmode="group",
        color_discrete_map={"Basking": "#5D91C5", "White": "#C63E3C"},
        category_orders={"season": season_order},
        labels={"count": "# Observations", "season": "Season"}
    )
    fig_bar.update_layout(height=350)
    st.plotly_chart(fig_bar, use_container_width=True)