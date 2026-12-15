"""Clean, novice-friendly Streamlit dashboard for Indonesian rice yield simulation."""

from __future__ import annotations

import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

ARTIFACTS_DIR = Path(__file__).resolve().parent / "artifacts"

WET_RAIN_BOUNDS = (200.0, 4000.0, 10.0)
DRY_RAIN_BOUNDS = (20.0, 3500.0, 10.0)
DRY_MONTHS_BOUNDS = (0, 12, 1)
AVG_TEMP_BOUNDS = (20.0, 32.0, 0.5)
MAX_DRY_TEMP_BOUNDS = (24.0, 40.0, 0.5)
HUMIDITY_BOUNDS = (60.0, 95.0, 1.0)

FEATURE_LABELS = {
    "Wet_Season_Rainfall": "Wet-Season Rain (Nov–Apr)",
    "Dry_Season_Rainfall": "Dry-Season Rain (May–Oct)",
    "Dry_Months_Count": "Dry Months (< 100 mm)",
    "Avg_Temperature": "Average Temperature",
    "Max_Dry_Temp": "Peak Dry-Season Heat",
    "Avg_Humidity": "Relative Humidity",
}


@st.cache_resource
def load_models(interval_method: str):
    """Load frozen point-estimate model and optional quantile companion models."""
    point_model = joblib.load(ARTIFACTS_DIR / "best_model.joblib")
    if interval_method == "gb_quantile_models":
        q05_model = joblib.load(ARTIFACTS_DIR / "gb_quantile_05.joblib")
        q95_model = joblib.load(ARTIFACTS_DIR / "gb_quantile_95.joblib")
        return point_model, q05_model, q95_model
    return point_model, None, None


@st.cache_data
def load_metadata():
    """Load province averages, feature importance, and validation metrics."""
    province_stats = json.loads(
        (ARTIFACTS_DIR / "province_stats.json").read_text(encoding="utf-8")
    )
    feature_importance = json.loads(
        (ARTIFACTS_DIR / "feature_importance.json").read_text(encoding="utf-8")
    )
    training_results = json.loads(
        (ARTIFACTS_DIR / "training_results.json").read_text(encoding="utf-8")
    )
    return province_stats, feature_importance, training_results


def _clamp(value: float, bounds: tuple[float, float, float]) -> float:
    low, high, _ = bounds
    return float(max(low, min(high, value)))


def _clamp_int(value: float, bounds: tuple[int, int, int]) -> int:
    low, high, _ = bounds
    return int(max(low, min(high, round(value))))


def _apply_historical_means(province: str, province_stats: dict) -> None:
    stats = province_stats[province]
    st.session_state["wet_rain_slider"] = _clamp(
        round(stats["Wet_Season_Rainfall_mean"], -1), WET_RAIN_BOUNDS
    )
    st.session_state["dry_rain_slider"] = _clamp(
        round(stats["Dry_Season_Rainfall_mean"], -1), DRY_RAIN_BOUNDS
    )
    st.session_state["dry_months_slider"] = _clamp_int(
        stats["Dry_Months_Count_mean"], DRY_MONTHS_BOUNDS
    )
    st.session_state["avg_temp_slider"] = _clamp(
        round(stats["Avg_Temperature_mean"] * 2) / 2, AVG_TEMP_BOUNDS
    )
    st.session_state["max_dry_temp_slider"] = _clamp(
        round(stats["Max_Dry_Temp_mean"] * 2) / 2, MAX_DRY_TEMP_BOUNDS
    )
    st.session_state["humidity_slider"] = _clamp(
        round(stats["Avg_Humidity_mean"]), HUMIDITY_BOUNDS
    )
    st.session_state["last_province"] = province


def _predict_with_interval(
    input_df: pd.DataFrame,
    point_model,
    q05_model,
    q95_model,
    interval_method: str,
) -> tuple[float, float, float]:
    pred_yield = float(point_model.predict(input_df)[0])
    if interval_method == "gb_quantile_models" and q05_model is not None:
        q05 = float(q05_model.predict(input_df)[0])
        q95 = float(q95_model.predict(input_df)[0])
    else:
        X_trans = point_model.named_steps["prep"].transform(input_df)
        tree_preds = np.array(
            [tree.predict(X_trans)[0] for tree in point_model.named_steps["model"].estimators_]
        )
        q05, q95 = float(np.percentile(tree_preds, 5)), float(np.percentile(tree_preds, 95))
    return pred_yield, min(q05, pred_yield), max(q95, pred_yield)


def _inject_clean_layout_css() -> None:
    st.markdown(
        """
        <style>
        .block-container {
            padding-top: 2rem;
            padding-bottom: 2.5rem;
            max-width: 1200px;
        }
        footer { visibility: hidden; }
        </style>
        """,
        unsafe_allow_html=True,
    )


def main() -> None:
    st.set_page_config(
        page_title="Indonesian Rice Yield Simulator",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    _inject_clean_layout_css()

    province_stats, feature_importance, training_results = load_metadata()
    interval_method = training_results.get("interval_method", "gb_quantile_models")
    point_model, q05_model, q95_model = load_models(interval_method)
    provinces = sorted(province_stats.keys())

    # Sidebar: Guided Province & Seasonal Weather Controls
    st.sidebar.title("Weather Simulator")
    st.sidebar.caption("Pick a province, then drag sliders to test how weather changes rice yield.")

    selected_province = st.sidebar.selectbox(
        "Province",
        options=provinces,
        index=provinces.index("Jawa Barat") if "Jawa Barat" in provinces else 0,
        key="province_select",
    )

    if (
        "last_province" not in st.session_state
        or st.session_state["last_province"] != selected_province
    ):
        _apply_historical_means(selected_province, province_stats)

    st.sidebar.button(
        "Reset to Typical Weather",
        on_click=_apply_historical_means,
        args=(selected_province, province_stats),
        use_container_width=True,
    )

    hist_stats = province_stats[selected_province]

    st.sidebar.markdown("**Rainfall**")
    wet_rain = st.sidebar.slider(
        "Wet-Season Rain (Nov–Apr, mm)",
        min_value=WET_RAIN_BOUNDS[0],
        max_value=WET_RAIN_BOUNDS[1],
        step=WET_RAIN_BOUNDS[2],
        help=f"Typical for {selected_province}: {hist_stats['Wet_Season_Rainfall_mean']:.0f} mm",
        key="wet_rain_slider",
    )
    dry_rain = st.sidebar.slider(
        "Dry-Season Rain (May–Oct, mm)",
        min_value=DRY_RAIN_BOUNDS[0],
        max_value=DRY_RAIN_BOUNDS[1],
        step=DRY_RAIN_BOUNDS[2],
        help=f"Typical for {selected_province}: {hist_stats['Dry_Season_Rainfall_mean']:.0f} mm",
        key="dry_rain_slider",
    )
    dry_months = st.sidebar.slider(
        "Dry Months (< 100 mm rain)",
        min_value=DRY_MONTHS_BOUNDS[0],
        max_value=DRY_MONTHS_BOUNDS[1],
        step=DRY_MONTHS_BOUNDS[2],
        help=f"Typical for {selected_province}: {hist_stats['Dry_Months_Count_mean']:.1f} months",
        key="dry_months_slider",
    )

    st.sidebar.markdown("**Temperature & Humidity**")
    avg_temp = st.sidebar.slider(
        "Average Temperature (°C)",
        min_value=AVG_TEMP_BOUNDS[0],
        max_value=AVG_TEMP_BOUNDS[1],
        step=AVG_TEMP_BOUNDS[2],
        help=f"Typical for {selected_province}: {hist_stats['Avg_Temperature_mean']:.1f} °C",
        key="avg_temp_slider",
    )
    max_dry_temp = st.sidebar.slider(
        "Peak Dry-Season Heat (°C)",
        min_value=MAX_DRY_TEMP_BOUNDS[0],
        max_value=MAX_DRY_TEMP_BOUNDS[1],
        step=MAX_DRY_TEMP_BOUNDS[2],
        help=f"Typical for {selected_province}: {hist_stats['Max_Dry_Temp_mean']:.1f} °C",
        key="max_dry_temp_slider",
    )
    humidity = st.sidebar.slider(
        "Relative Humidity (%)",
        min_value=HUMIDITY_BOUNDS[0],
        max_value=HUMIDITY_BOUNDS[1],
        step=HUMIDITY_BOUNDS[2],
        help=f"Typical for {selected_province}: {hist_stats['Avg_Humidity_mean']:.1f}%",
        key="humidity_slider",
    )

    input_df = pd.DataFrame(
        [
            {
                "Province": selected_province,
                "Wet_Season_Rainfall": wet_rain,
                "Dry_Season_Rainfall": dry_rain,
                "Dry_Months_Count": dry_months,
                "Avg_Temperature": avg_temp,
                "Max_Dry_Temp": max_dry_temp,
                "Avg_Humidity": humidity,
            }
        ]
    )
    pred_yield, pi_low, pi_high = _predict_with_interval(
        input_df, point_model, q05_model, q95_model, interval_method
    )

    hist_yield = float(hist_stats["Yield_mean"])
    delta_yield = pred_yield - hist_yield

    # Header
    st.title("Indonesian Rice Yield Simulator")
    st.markdown(
        f"Showing **{selected_province}** ({hist_stats['Island_Region']}) · "
        "Based on 2018–2023 BPS harvest records & NASA satellite weather."
    )

    # 3 Balanced KPI Cards
    kpi1, kpi2, kpi3 = st.columns(3)
    with kpi1:
        with st.container(border=True):
            st.metric(
                label="Predicted Yield",
                value=f"{pred_yield:.2f} tons/ha",
                delta=f"{delta_yield:+.2f} vs. usual ({hist_yield:.2f})",
            )
    with kpi2:
        with st.container(border=True):
            st.metric(
                label="Likely Range (90%)",
                value=f"{pi_low:.2f} – {pi_high:.2f} t/ha",
                delta="Accounts for weather uncertainty",
                delta_color="off",
            )
    with kpi3:
        with st.container(border=True):
            st.metric(
                label="Usual Harvest (2018–2023)",
                value=f"{hist_yield:.2f} tons/ha",
                delta=f"±{hist_stats['Yield_std']:.2f} typical yearly swing",
                delta_color="off",
            )

    st.write("")

    # Two Side-by-Side Clean Chart Cards
    col_sim, col_fi = st.columns(2)

    with col_sim:
        with st.container(border=True):
            st.subheader("Your Scenario vs. Usual Harvest")
            sim_fig = go.Figure()
            sim_fig.add_trace(
                go.Bar(
                    x=["Usual (2018–2023)"],
                    y=[hist_yield],
                    width=0.45,
                    marker_color="#94A3B8",
                    text=[f"{hist_yield:.2f} t/ha"],
                    textposition="outside",
                    hovertemplate="Usual Harvest: %{y:.2f} tons/ha<extra></extra>",
                )
            )
            sim_fig.add_trace(
                go.Bar(
                    x=["Your Scenario"],
                    y=[pred_yield],
                    width=0.45,
                    marker_color="#16A34A",
                    error_y=dict(
                        type="data",
                        symmetric=False,
                        array=[pi_high - pred_yield],
                        arrayminus=[pred_yield - pi_low],
                        thickness=2,
                        width=8,
                    ),
                    text=[f"{pred_yield:.2f} t/ha"],
                    textposition="outside",
                    hovertemplate=(
                        f"Predicted: {pred_yield:.2f} tons/ha<br>"
                        f"90% Range: {pi_low:.2f}–{pi_high:.2f}<extra></extra>"
                    ),
                )
            )
            sim_fig.update_layout(
                yaxis_title="Rice Yield (tons/ha)",
                yaxis_range=[0, max(8.2, pi_high + 1.0)],
                showlegend=False,
                height=340,
                margin=dict(t=16, b=24, l=48, r=16),
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                yaxis=dict(gridcolor="rgba(148,163,184,0.2)", zeroline=False),
            )
            st.plotly_chart(sim_fig, use_container_width=True, config={"displayModeBar": False})
            st.caption("The vertical line on Your Scenario marks the 90% likely range.")

    with col_fi:
        with st.container(border=True):
            hdr_left, hdr_right = st.columns([3, 1])
            with hdr_left:
                st.subheader("Which Weather Factor Matters Most?")
            with hdr_right:
                with st.popover("Options", use_container_width=True):
                    imp_method = st.radio(
                        "Importance Method",
                        options=[
                            "Permutation Importance (Primary)",
                            "Impurity Importance (Gini)",
                        ],
                        key="imp_method_radio",
                    )
                    split_choice = st.radio(
                        "Test Split",
                        options=["2023 Future-Year Test", "Random Split"],
                        key="imp_split_radio",
                    )

            split_key = (
                "temporal_2023_split"
                if split_choice == "2023 Future-Year Test"
                else "random_split"
            )
            split_fi = feature_importance[split_key]
            climate_shares = (
                split_fi["permutation_climate_share"]
                if imp_method.startswith("Permutation")
                else split_fi["impurity_climate_share"]
            )

            sorted_items = sorted(climate_shares.items(), key=lambda kv: kv[1])
            max_share = max((v for _, v in sorted_items), default=0.0)
            bar_colors = [
                "#16A34A" if v == max_share and v > 0 else "#94A3B8"
                for _, v in sorted_items
            ]

            fi_fig = go.Figure(
                go.Bar(
                    x=[v * 100 for _, v in sorted_items],
                    y=[FEATURE_LABELS.get(k, k) for k, _ in sorted_items],
                    orientation="h",
                    marker_color=bar_colors,
                    text=[f"{v:.1%}" for _, v in sorted_items],
                    textposition="outside",
                    hovertemplate="%{y}: %{x:.1f}%<extra></extra>",
                )
            )
            fi_fig.update_layout(
                xaxis_title="Share of Weather Impact (%)",
                xaxis_range=[0, max(60.0, max_share * 100 + 14.0)],
                height=340,
                margin=dict(t=16, b=24, l=12, r=40),
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                xaxis=dict(gridcolor="rgba(148,163,184,0.2)", zeroline=False),
            )
            st.plotly_chart(fi_fig, use_container_width=True, config={"displayModeBar": False})
            st.caption(
                "How much each weather factor drives yield shifts (location accounts for ~91% of overall differences)."
            )

    # Clean Details & Accuracy Expander
    with st.expander("About This Model & Accuracy"):
        st.markdown(
            """
            - **Data:** Cleaned 2018–2023 BPS provincial rice yields (`204` records) paired with NASA POWER monthly satellite weather (`2,448` records).
            - **Model:** Gradient Boosting trained with strict zero-leakage validation, plus 5th & 95th percentile models for the 90% range.
            - **Limits:** Irrigation, fertilizer, soil quality, pests, and seed varieties are not in this dataset — treat results as weather-driven estimates around each province's typical harvest.
            """
        )
        val_rows = []
        for label, block_key in [
            ("Random Split", "random_split"),
            ("Future-Year Avg (2020–2023)", "temporal_expanding_2018_2023"),
            ("Unseen Provinces (Names)", "spatial_province_ohe"),
            ("Unseen Provinces (Island Region)", "spatial_island_region_ablation"),
        ]:
            summ = training_results[block_key]["summary"]
            for m_name in ["LinearRegression", "RandomForest", "GradientBoosting"]:
                val_rows.append(
                    {
                        "Test Type": label,
                        "Model": m_name,
                        "R² Score": round(summ[m_name]["r2_mean"], 3),
                        "RMSE (t/ha)": round(summ[m_name]["rmse_mean"], 3),
                        "MAE (t/ha)": round(summ[m_name]["mae_mean"], 3),
                    }
                )
        st.dataframe(pd.DataFrame(val_rows), use_container_width=True, hide_index=True)


if __name__ == "__main__":
    main()
