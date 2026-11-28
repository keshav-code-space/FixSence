import json
import os
import sys
import pandas as pd
import streamlit as st

# ─────────────────────────────────────────────
#  PATHS & CONFIG
# ─────────────────────────────────────────────
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from styles import (
    FAVICON_PATH,
    LOGO_PATH,
    REPAIR_DATA_PATH,
    badge,
    card,
    hero,
    inject_styles,
    load_repair_data,
    section,
)

st.set_page_config(
    page_title="FixSense — Repair Cost Estimator",
    page_icon=FAVICON_PATH,
    layout="wide",
    initial_sidebar_state="expanded",
)

st.logo(LOGO_PATH, size="large", icon_image=FAVICON_PATH)
inject_styles()


# ─────────────────────────────────────────────
#  LOAD DATA & HELPERS
# ─────────────────────────────────────────────
def format_inr(amount: int) -> str:
    return f"₹{amount:,}"


def format_inr_range(low: int, high: int) -> str:
    return f"{format_inr(low)} – {format_inr(high)}"


try:
    damage_types = load_repair_data(REPAIR_DATA_PATH)
except FileNotFoundError:
    st.error(f"❌ Could not find `{REPAIR_DATA_PATH}`.")
    st.stop()
except json.JSONDecodeError as e:
    st.error(f"❌ Invalid JSON in `{REPAIR_DATA_PATH}`: {e}")
    st.stop()

if not damage_types:
    st.error("❌ No damage types found in `data/repair_data.json`.")
    st.stop()


# ─────────────────────────────────────────────
#  SIDEBAR
# ─────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 💰 FixSense · Repair Cost")
    st.caption("See the fault. Know the fix.")
    st.caption("Rough Indian market cost ranges (₹) split across parts, labour, and DIY vs. professional service.")
    st.divider()
    st.markdown("### What's Included")
    st.markdown(
        """
- **Parts Cost:** Replacement components, cables, paste, or board parts.
- **Labour Cost:** Diagnostic, teardown, and micro-soldering/assembly time.
- **DIY Comparison:** Estimated parts + basic tools/consumables vs. full service-center cost.
"""
    )
    st.divider()
    st.warning(
        "⚠️ **Rough Estimates Only:** Figures shown here are approximate Indian repair market ranges, not binding repair quotes."
    )


# ─────────────────────────────────────────────
#  HERO HEADER
# ─────────────────────────────────────────────
hero(
    badge_text="FixSense · Cost Breakdown (₹)",
    title="FixSense Repair Cost Estimator",
    tagline="See the fault. Know the fix. Select a hardware damage type and severity level to view estimated parts vs. labour costs in ₹ and compare DIY against professional repair.",
)

section(
    title="Configure Estimate",
    subtitle="Choose the detected damage category and severity level.",
)

# ─────────────────────────────────────────────
#  SELECTION CONTROLS
# ─────────────────────────────────────────────
SEVERITY_LABELS = {
    "low": ("Low", "low"),
    "medium": ("Medium", "medium"),
    "high": ("High", "high"),
}

damage_by_label = {f"{d.get('icon', '🔧')} {d['name']}": d for d in damage_types}
damage_labels = list(damage_by_label.keys())
id_to_label = {d["id"]: f"{d.get('icon', '🔧')} {d['name']}" for d in damage_types if "id" in d}

incoming_damage_id = st.session_state.pop("selected_damage_id", None)
if incoming_damage_id and incoming_damage_id in id_to_label:
    st.session_state["repair_cost_damage_select"] = id_to_label[incoming_damage_id]
    st.info(f"Pre-selected detected damage from your diagnosis: **{id_to_label[incoming_damage_id]}**")

with st.container(border=True):
    st.markdown('<div class="card-kicker">Configuration</div>', unsafe_allow_html=True)
    sel_col1, sel_col2 = st.columns([1.4, 1], gap="large")

    with sel_col1:
        selected_label = st.selectbox(
            "Select Damage Type",
            options=damage_labels,
            key="repair_cost_damage_select",
        )
        selected_damage = damage_by_label[selected_label]

    default_sev = selected_damage.get("severity", "medium").lower()
    sev_keys = ["low", "medium", "high"]
    default_sev_idx = sev_keys.index(default_sev) if default_sev in sev_keys else 1

    with sel_col2:
        selected_sev = st.radio(
            "Select Severity Level",
            options=sev_keys,
            index=default_sev_idx,
            format_func=lambda s: SEVERITY_LABELS[s][0],
            horizontal=True,
        )

cost_map = selected_damage.get("cost_estimates", {})
if selected_sev not in cost_map:
    st.error(f"❌ Missing cost estimate data for `{selected_damage.get('id')}` (`{selected_sev}`).")
    st.stop()

est = cost_map[selected_sev]
parts_min = int(est["parts_min"])
parts_max = int(est["parts_max"])
labour_min = int(est["labour_min"])
labour_max = int(est["labour_max"])
diy_extra_min = int(est.get("diy_extra_min", 0))
diy_extra_max = int(est.get("diy_extra_max", 0))
diy_feasible = bool(est.get("diy_feasible", False))

diy_total_min = parts_min + diy_extra_min
diy_total_max = parts_max + diy_extra_max
pro_total_min = parts_min + labour_min
pro_total_max = parts_max + labour_max

sev_label, sev_tone = SEVERITY_LABELS[selected_sev]
typical_sev = selected_damage.get("severity", "medium").lower()


# ─────────────────────────────────────────────
#  SUMMARY METRICS (Parts, Labour, Total)
# ─────────────────────────────────────────────
section(
    title="Estimated Cost Summary",
    subtitle=f"Indicative Indian market breakdown for {selected_damage['name']} ({sev_label} severity).",
)
m1, m2, m3 = st.columns(3, gap="large")

with m1:
    with st.container(border=True):
        st.markdown('<div class="card-kicker">Components</div>', unsafe_allow_html=True)
        st.markdown('<div class="card-title">🧩 Estimated Parts</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="cost-range-text">{format_inr_range(parts_min, parts_max)}</div>', unsafe_allow_html=True)
        st.caption("Replacement parts / consumables")

with m2:
    with st.container(border=True):
        st.markdown('<div class="card-kicker">Technician Fee</div>', unsafe_allow_html=True)
        st.markdown('<div class="card-title">🛠️ Estimated Labour</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="cost-range-text">{format_inr_range(labour_min, labour_max)}</div>', unsafe_allow_html=True)
        st.caption("Diagnostics, bench time & testing")

with m3:
    card(
        kicker="Key Result · Service Total",
        title="🏥 Total Estimate",
        variant="light",
        badge_html=badge(f"{sev_label} Severity", sev_tone),
        body_html=(
            f'<div class="cost-range-text" style="color:#1F1747;">{format_inr_range(pro_total_min, pro_total_max)}</div>'
            '<p class="card-muted">Combined parts and technician labour estimate</p>'
        ),
    )


# ─────────────────────────────────────────────
#  CHART + DIY VS PROFESSIONAL COMPARISON
# ─────────────────────────────────────────────
section(
    title="Breakdown & Repair Options",
    subtitle="Compare minimum and maximum ₹ ranges side by side.",
)
left_col, right_col = st.columns([1.1, 1], gap="large")

with left_col:
    with st.container(border=True):
        st.markdown('<div class="card-kicker">Visual Breakdown</div>', unsafe_allow_html=True)
        st.markdown('<div class="card-title">📊 Cost Breakdown Chart (₹)</div>', unsafe_allow_html=True)

        chart_df = pd.DataFrame(
            {
                "Category": ["Parts", "Labour", "DIY Total", "Professional Total"],
                "Minimum (₹)": [parts_min, labour_min, diy_total_min, pro_total_min],
                "Maximum (₹)": [parts_max, labour_max, diy_total_max, pro_total_max],
            }
        )
        st.bar_chart(
            chart_df,
            x="Category",
            y=["Minimum (₹)", "Maximum (₹)"],
            stack=False,
            color=["#FFC2EE", "#FF6FE6"],
            x_label="Cost Component",
            y_label="Estimated Cost (₹)",
            use_container_width=True,
        )
        st.caption(
            f"Showing min/max INR ranges for **{selected_damage['name']}** at **{sev_label}** severity "
            f"(typical catalog severity: **{typical_sev.title()}**)."
        )

with right_col:
    with st.container(border=True):
        st.markdown('<div class="card-kicker">Side-by-Side Comparison</div>', unsafe_allow_html=True)
        st.markdown('<div class="card-title">⚖️ DIY vs. Professional Repair</div>', unsafe_allow_html=True)

        c_diy, c_pro = st.columns(2, gap="medium")

        with c_diy:
            with st.container(border=True):
                st.markdown("#### 🧰 DIY")
                st.markdown(
                    badge("DIY Feasible", "low") if diy_feasible else badge("Not Advised", "high"),
                    unsafe_allow_html=True,
                )
                st.markdown(f"**Est. Total:** {format_inr_range(diy_total_min, diy_total_max)}")
                st.caption(
                    f"Parts {format_inr_range(parts_min, parts_max)} + Tools/Consumables {format_inr_range(diy_extra_min, diy_extra_max)}"
                )
                st.markdown(est.get("diy_note", ""))

        with c_pro:
            with st.container(border=True):
                st.markdown("#### 🏥 Professional")
                st.markdown(
                    badge("Recommended", "medium") if not diy_feasible else badge("Optional", "low"),
                    unsafe_allow_html=True,
                )
                st.markdown(f"**Est. Total:** {format_inr_range(pro_total_min, pro_total_max)}")
                st.caption(
                    f"Parts {format_inr_range(parts_min, parts_max)} + Labour {format_inr_range(labour_min, labour_max)}"
                )
                st.markdown(est.get("pro_note", ""))

        savings_min = max(0, pro_total_min - diy_total_max)
        savings_max = max(0, pro_total_max - diy_total_min)
        if diy_feasible and savings_max > 0:
            st.info(
                f"💡 Potential labour savings with DIY: up to **{format_inr_range(savings_min, savings_max)}**, provided you have the right tools and ESD precautions."
            )
        elif not diy_feasible:
            st.error(
                "🛑 Professional repair is strongly recommended at this severity to avoid electrical shock, battery fire risk, or permanent board damage."
            )


# ─────────────────────────────────────────────
#  CLEAR DISCLAIMER NOTE
# ─────────────────────────────────────────────
st.markdown(
    """
<div class="disclaimer-note">
  <strong>📌 Note — Rough Estimates Only (Not Quotes):</strong> All figures shown in Indian Rupees (₹) are indicative ranges based on typical third-party and local repair rates. Actual costs vary by device brand/model (budget vs. flagship/Apple/gaming hardware), OEM vs. aftermarket parts, city/region, and hidden secondary board damage. Always request a formal written quote from an authorized or trusted technician after physical inspection.
</div>
""",
    unsafe_allow_html=True,
)

st.divider()
st.caption("FixSense · See the fault. Know the fix.")
