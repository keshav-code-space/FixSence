import json
import os
import sys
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
    hero,
    inject_styles,
    load_repair_data,
    section,
)

st.set_page_config(
    page_title="FixSense — Damage Info",
    page_icon=FAVICON_PATH,
    layout="wide",
    initial_sidebar_state="expanded",
)

st.logo(LOGO_PATH, size="large", icon_image=FAVICON_PATH)
inject_styles()

# ─────────────────────────────────────────────
#  LOAD DATA
# ─────────────────────────────────────────────
try:
    damage_types = load_repair_data(REPAIR_DATA_PATH)
except FileNotFoundError:
    st.error(f"❌ Could not find `{REPAIR_DATA_PATH}`.")
    st.stop()
except json.JSONDecodeError as e:
    st.error(f"❌ Invalid JSON in `{REPAIR_DATA_PATH}`: {e}")
    st.stop()


# ─────────────────────────────────────────────
#  SIDEBAR (Filter & Reference Info)
# ─────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🛡️ FixSense · Damage Info")
    st.caption("See the fault. Know the fix.")
    st.caption("Visual inspection categories detected by FixSense (Gemini Vision + RAG knowledge base).")
    st.divider()

    selected_severity = st.selectbox(
        "Filter by Severity",
        options=["All", "High", "Medium", "Low"],
        index=0,
    )
    search_query = st.text_input(
        "Search damage type",
        placeholder="e.g., capacitor, corrosion, cable...",
    )

    st.divider()
    st.markdown("### Severity Guide")
    st.markdown(badge("Low Severity", "low"), unsafe_allow_html=True)
    st.caption("Usually safe for DIY cleaning or reseating.")
    st.markdown(badge("Medium Severity", "medium"), unsafe_allow_html=True)
    st.caption("May need part replacement or careful teardown.")
    st.markdown(badge("High Severity", "high"), unsafe_allow_html=True)
    st.caption("Electrical, thermal, or fire risk — service center recommended.")


# ─────────────────────────────────────────────
#  HERO HEADER
# ─────────────────────────────────────────────
hero(
    badge_text="FixSense · Damage Catalog",
    title="FixSense Damage Reference",
    tagline="See the fault. Know the fix. Explore every internal component fault and physical damage pattern FixSense inspects, including common root causes, risk severity, and prevention tips.",
)


# ─────────────────────────────────────────────
#  FILTER DAMAGE CARDS
# ─────────────────────────────────────────────
filtered_damages = []
query_lower = search_query.strip().lower()

for item in damage_types:
    sev = item.get("severity", "medium").lower()
    if selected_severity != "All" and sev != selected_severity.lower():
        continue
    if query_lower:
        haystack = " ".join(
            [
                item.get("name", ""),
                item.get("description", ""),
                " ".join(item.get("common_causes", [])),
                item.get("prevention_tip", ""),
            ]
        ).lower()
        if query_lower not in haystack:
            continue
    filtered_damages.append(item)

section(
    title="Fault & Damage Reference",
    subtitle=f"Showing {len(filtered_damages)} of {len(damage_types)} detectable damage types",
)

if not filtered_damages:
    with st.container(border=True):
        st.info("No damage types match your current filter. Try clearing the search box or switching severity to **All**.")
    st.stop()


# ─────────────────────────────────────────────
#  RENDER CARDS IN 2-COLUMN GRID
# ─────────────────────────────────────────────
SEVERITY_META = {
    "low": ("low", "Low Severity"),
    "medium": ("medium", "Medium Severity"),
    "high": ("high", "High Severity"),
}

for idx in range(0, len(filtered_damages), 2):
    cols = st.columns(2, gap="large")
    for col_idx, item in enumerate(filtered_damages[idx : idx + 2]):
        sev_key = item.get("severity", "medium").lower()
        badge_tone, badge_label = SEVERITY_META.get(sev_key, ("medium", sev_key.title()))
        icon = item.get("icon", "🔧")
        name = item.get("name", "Unknown Damage")
        description = item.get("description", "")
        causes = item.get("common_causes", [])
        tip = item.get("prevention_tip", "")

        with cols[col_idx]:
            with st.container(border=True):
                st.markdown('<div class="card-kicker">Detected Fault Pattern</div>', unsafe_allow_html=True)
                st.markdown(f'<div class="card-title">{icon} {name}</div>', unsafe_allow_html=True)
                st.markdown(badge(badge_label, badge_tone), unsafe_allow_html=True)
                st.markdown(description)

                if causes:
                    st.markdown('<div class="card-sublabel">⚠️ Common Causes</div>', unsafe_allow_html=True)
                    st.markdown("\n".join(f"- {cause}" for cause in causes))

                if tip:
                    st.markdown(
                        f'<div class="prevention-box"><strong>💡 Prevention Tip:</strong> {tip}</div>',
                        unsafe_allow_html=True,
                    )

st.divider()
st.caption("FixSense · See the fault. Know the fix.")
