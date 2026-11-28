"""Shared isometric lavender/indigo/hot-pink UI styles, components, and data helpers."""

import base64
import html
import json
import os
import streamlit as st

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
KNOWLEDGE_DIR = os.path.join(BASE_DIR, "knowledge")
CHROMA_DB_DIR = os.path.join(BASE_DIR, "chroma_db")
REPAIR_DATA_PATH = os.path.join(DATA_DIR, "repair_data.json")
LOGO_PATH = os.path.join(BASE_DIR, "assets", "logo.svg")
FAVICON_PATH = os.path.join(BASE_DIR, "assets", "favicon.svg")
BG_IMAGE_PATH = os.path.join(BASE_DIR, "assets", "bg.jpg")


@st.cache_data(show_spinner=False)
def get_bg_data_uri(path: str = BG_IMAGE_PATH) -> str:
    """Return assets/bg.jpg encoded as a cached base64 data URI, or empty string if absent."""
    if not os.path.isfile(path):
        return ""
    with open(path, "rb") as f:
        encoded = base64.b64encode(f.read()).decode("ascii")
    return f"data:image/jpeg;base64,{encoded}"


@st.cache_data(show_spinner=False)
def load_repair_data(path: str = REPAIR_DATA_PATH) -> list[dict]:
    """Load damage types and cost estimates from data/repair_data.json."""
    with open(path, "r", encoding="utf-8") as f:
        payload = json.load(f)
    return payload.get("damage_types", [])


def inject_styles() -> None:
    """Inject shared indigo/lavender/pink frosted-glass CSS, background layers, and animations."""
    bg_uri = get_bg_data_uri()
    bg_image_layer = f', url("{bg_uri}") center / cover no-repeat fixed' if bg_uri else ""

    st.markdown(
        f"""
<style>
  @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

  :root {{
    --deep: #17113A;
    --indigo: #221A52;
    --violet: #4D3D8F;
    --lavender: #DAD5F7;
    --muted: #C4BDEC;
    --soft-pink: #FFC2EE;
    --hot-pink: #FF6FE6;
    --ink: #1F1747;
    --text-light: #F3F0FF;
    --glass: rgba(255, 255, 255, 0.09);
    --glass-bg: var(--glass);
    --glass-border: rgba(218, 213, 247, 0.22);
  }}

  html, body, [class*="css"] {{
    font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
    color: var(--text-light);
  }}

  /* Fixed full-page background under layered pink/violet radials and dark indigo readability overlay */
  .stApp {{
    background-color: var(--deep);
    background:
      radial-gradient(circle at 88% 8%, rgba(255, 111, 230, 0.15) 0%, rgba(255, 194, 238, 0.05) 28%, transparent 55%),
      radial-gradient(circle at 12% 88%, rgba(77, 61, 143, 0.38) 0%, rgba(34, 26, 82, 0.16) 36%, transparent 62%),
      linear-gradient(160deg, rgba(23, 17, 58, 0.80) 0%, rgba(18, 13, 46, 0.96) 100%){bg_image_layer};
    background-attachment: fixed;
    min-height: 100vh;
  }}

  [data-testid="stAppViewContainer"] > .main {{
    position: relative;
    z-index: 1;
  }}

  /* Keep header visible for st.logo() and sidebar toggle; hide menu, footer & deploy button */
  #MainMenu, footer,
  .stDeployButton,
  .stAppDeployButton,
  [data-testid="stDeployButton"],
  [data-testid="stAppDeployButton"] {{
    display: none !important;
  }}

  [data-testid="stHeader"] {{
    background: rgba(18, 13, 46, 0.82);
    backdrop-filter: blur(14px);
    -webkit-backdrop-filter: blur(14px);
    border-bottom: 1px solid rgba(218, 213, 247, 0.14);
  }}

  /* Darkened gradient sidebar */
  section[data-testid="stSidebar"] {{
    background: linear-gradient(180deg, #17113A 0%, #221A52 55%, #120D2E 100%);
    border-right: 1px solid rgba(218, 213, 247, 0.14);
  }}
  section[data-testid="stSidebar"] p,
  section[data-testid="stSidebar"] span,
  section[data-testid="stSidebar"] label,
  section[data-testid="stSidebar"] li {{
    color: var(--text-light);
  }}

  /* Max content width 1200px & generous spacing clearing fixed header */
  .block-container,
  [data-testid="stMainBlockContainer"] {{
    max-width: 1200px;
    padding-top: 4.5rem !important;
    padding-left: 1.5rem;
    padding-right: 1.5rem;
    padding-bottom: 3.25rem;
  }}

  /* Custom scrollbar */
  ::-webkit-scrollbar {{ width: 8px; height: 8px; }}
  ::-webkit-scrollbar-track {{ background: #17113A; }}
  ::-webkit-scrollbar-thumb {{
    background: linear-gradient(180deg, #4D3D8F, #FF6FE6);
    border-radius: 999px;
    border: 1px solid rgba(218, 213, 247, 0.20);
  }}

  /* Animations */
  @keyframes fadeUp {{
    from {{ opacity: 0; transform: translateY(14px); }}
    to {{ opacity: 1; transform: translateY(0); }}
  }}
  @keyframes heroShine {{
    0% {{ background-position: 0% 50%; }}
    100% {{ background-position: 220% 50%; }}
  }}
  @keyframes driftPink {{
    0%, 100% {{ transform: translate(0, 0) scale(1); }}
    50% {{ transform: translate(-38px, 28px) scale(1.08); }}
  }}
  @keyframes driftViolet {{
    0%, 100% {{ transform: translate(0, 0) scale(1); }}
    50% {{ transform: translate(34px, -26px) scale(1.06); }}
  }}
  @keyframes pulseHigh {{
    0%, 100% {{ box-shadow: 0 0 0 0 rgba(251, 113, 133, 0.48); }}
    50% {{ box-shadow: 0 0 0 8px rgba(251, 113, 133, 0); }}
  }}
  @keyframes floatBrick {{
    0%, 100% {{ transform: rotate(-24deg) skewX(18deg) translateY(0); }}
    50% {{ transform: rotate(-24deg) skewX(18deg) translateY(-10px); }}
  }}

  /* Two blurred slowly drifting background blobs (opacity 0.22) */
  .bg-blob {{
    position: fixed;
    border-radius: 999px;
    filter: blur(85px);
    opacity: 0.22;
    pointer-events: none;
    z-index: 0;
  }}
  .bg-blob-pink {{
    width: 380px;
    height: 380px;
    top: -60px;
    right: -40px;
    background: #FF6FE6;
    animation: driftPink 16s ease-in-out infinite;
  }}
  .bg-blob-violet {{
    width: 420px;
    height: 420px;
    bottom: -90px;
    left: -60px;
    background: #4D3D8F;
    animation: driftViolet 19s ease-in-out infinite;
  }}

  /* Three floating decorative isometric bricks at bottom-right */
  .iso-bricks {{
    position: fixed;
    right: 28px;
    bottom: 24px;
    width: 150px;
    height: 115px;
    pointer-events: none;
    z-index: 0;
  }}
  .iso-brick {{
    position: absolute;
    border-radius: 10px;
    border: 1px solid rgba(255, 255, 255, 0.28);
    box-shadow: 0 12px 28px rgba(31, 23, 71, 0.45);
    animation: floatBrick 6.5s ease-in-out infinite;
  }}
  .iso-brick.b1 {{
    width: 56px;
    height: 32px;
    right: 12px;
    bottom: 14px;
    background: linear-gradient(135deg, rgba(218, 213, 247, 0.42), rgba(108, 88, 181, 0.52));
  }}
  .iso-brick.b2 {{
    width: 48px;
    height: 28px;
    right: 58px;
    bottom: 42px;
    background: linear-gradient(135deg, rgba(255, 194, 238, 0.45), rgba(255, 111, 230, 0.38));
    animation-delay: 1.2s;
  }}
  .iso-brick.b3 {{
    width: 40px;
    height: 24px;
    right: 26px;
    bottom: 66px;
    background: linear-gradient(135deg, rgba(255, 111, 230, 0.50), rgba(108, 88, 181, 0.48));
    animation-delay: 2.4s;
  }}

  /* Hero section */
  .hero-section {{
    background: linear-gradient(135deg, rgba(34, 26, 82, 0.78) 0%, rgba(23, 17, 58, 0.86) 100%);
    backdrop-filter: blur(18px);
    -webkit-backdrop-filter: blur(18px);
    border: 1px solid rgba(255, 194, 238, 0.24);
    border-radius: 22px;
    padding: 2.25rem 2.4rem;
    margin-bottom: 1.75rem;
    box-shadow: 0 18px 46px rgba(12, 8, 32, 0.62), 0 0 40px rgba(255, 111, 230, 0.08);
    animation: fadeUp 0.55s ease-out both;
    overflow-wrap: anywhere;
  }}
  .hero-badge {{
    display: inline-block;
    font-size: 0.74rem;
    font-weight: 700;
    letter-spacing: 0.09em;
    text-transform: uppercase;
    color: var(--ink);
    background: linear-gradient(135deg, var(--soft-pink), var(--lavender));
    padding: 0.32rem 0.9rem;
    border-radius: 999px;
    margin-bottom: 0.9rem;
    box-shadow: 0 4px 16px rgba(255, 111, 230, 0.28);
  }}
  .hero-title {{
    font-size: clamp(1.95rem, 3.8vw, 2.95rem);
    font-weight: 800;
    letter-spacing: -0.035em;
    line-height: 1.12;
    margin: 0;
    background: linear-gradient(90deg, #F3F0FF 0%, #FFC2EE 30%, #FF6FE6 50%, #DAD5F7 75%, #F3F0FF 100%);
    background-size: 220% auto;
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    animation: heroShine 7s linear infinite;
  }}
  .hero-tagline {{
    font-size: clamp(0.95rem, 1.4vw, 1.06rem);
    color: var(--muted);
    margin-top: 0.65rem;
    margin-bottom: 0;
    max-width: 780px;
    line-height: 1.6;
  }}

  /* Section header */
  .section-header {{
    margin-top: 1.45rem;
    margin-bottom: 0.9rem;
  }}
  .section-title {{
    font-size: 1.25rem;
    font-weight: 800;
    letter-spacing: -0.02em;
    color: var(--text-light);
    margin: 0;
  }}
  .section-subtitle {{
    font-size: 0.92rem;
    color: var(--muted);
    margin-top: 0.25rem;
    margin-bottom: 0;
  }}

  /* Frosted-glass cards & bordered containers */
  .card,
  div[data-testid="stVerticalBlockBorderWrapper"] {{
    background: var(--glass-bg);
    backdrop-filter: blur(16px);
    -webkit-backdrop-filter: blur(16px);
    border: 1px solid var(--glass-border) !important;
    border-radius: 18px !important;
    box-shadow: 0 12px 32px rgba(20, 14, 52, 0.42), inset 0 1px 0 rgba(255, 255, 255, 0.08);
    transition: transform 0.22s ease, box-shadow 0.22s ease, border-color 0.22s ease;
    animation: fadeUp 0.55s ease-out both;
    overflow-wrap: anywhere;
  }}
  .card {{
    padding: 1.3rem 1.45rem;
    margin-bottom: 1rem;
  }}
  div[data-testid="stVerticalBlockBorderWrapper"] {{
    padding: 0.65rem 0.8rem;
    margin-bottom: 0.85rem;
  }}
  .card:hover,
  div[data-testid="stVerticalBlockBorderWrapper"]:hover {{
    transform: translateY(-3px);
    border-color: rgba(255, 111, 230, 0.48) !important;
    box-shadow: 0 16px 38px rgba(20, 14, 52, 0.52), 0 0 24px rgba(255, 111, 230, 0.22);
  }}

  /* Lavender light card variant with dark ink text for key results */
  .card-light {{
    background: linear-gradient(135deg, rgba(218, 213, 247, 0.95) 0%, rgba(255, 194, 238, 0.90) 100%);
    color: var(--ink);
    border: 1px solid rgba(255, 255, 255, 0.65);
    border-radius: 18px;
    padding: 1.35rem 1.5rem;
    margin-bottom: 1rem;
    box-shadow: 0 14px 36px rgba(20, 14, 52, 0.40);
    transition: transform 0.22s ease, box-shadow 0.22s ease;
    animation: fadeUp 0.55s ease-out both;
    overflow-wrap: anywhere;
  }}
  .card-light:hover {{
    transform: translateY(-3px);
    box-shadow: 0 18px 40px rgba(20, 14, 52, 0.50), 0 0 24px rgba(255, 194, 238, 0.35);
  }}
  .card-light .card-kicker {{
    color: #3F3178;
  }}
  .card-light .card-title {{
    color: var(--ink);
  }}
  .card-light .card-muted,
  .card-light p,
  .card-light li {{
    color: var(--ink);
  }}

  /* Card text helpers */
  .card-kicker {{
    font-size: 0.72rem;
    font-weight: 700;
    letter-spacing: 0.09em;
    text-transform: uppercase;
    color: var(--soft-pink);
    margin-bottom: 0.25rem;
  }}
  .card-title {{
    font-size: 1.08rem;
    font-weight: 700;
    color: var(--text-light);
    margin-bottom: 0.45rem;
  }}
  .card-sublabel {{
    font-size: 0.84rem;
    font-weight: 700;
    color: var(--soft-pink);
    margin-top: 0.6rem;
    margin-bottom: 0.25rem;
  }}
  .card-muted {{
    font-size: 0.92rem;
    color: var(--muted);
    line-height: 1.55;
    margin: 0;
  }}

  /* Styled st.metric boxes */
  div[data-testid="stMetric"] {{
    background: var(--glass);
    backdrop-filter: blur(14px);
    -webkit-backdrop-filter: blur(14px);
    border: 1px solid rgba(218, 213, 247, 0.20);
    border-radius: 18px;
    padding: 1rem 1.2rem;
    box-shadow: 0 10px 28px rgba(12, 8, 32, 0.45);
    animation: fadeUp 0.55s ease-out both;
  }}
  div[data-testid="stMetricLabel"] {{
    color: var(--muted) !important;
    font-size: 0.76rem !important;
    font-weight: 700 !important;
    text-transform: uppercase;
    letter-spacing: 0.07em;
  }}
  div[data-testid="stMetricValue"] {{
    color: var(--text-light) !important;
    font-weight: 800 !important;
    letter-spacing: -0.02em;
  }}

  /* Pill buttons with pink gradient */
  .stButton > button {{
    border-radius: 999px !important;
    font-weight: 700 !important;
    padding: 0.68rem 1.5rem !important;
    border: 1px solid rgba(218, 213, 247, 0.24) !important;
    background: rgba(34, 26, 82, 0.82) !important;
    color: var(--text-light) !important;
    box-shadow: 0 6px 20px rgba(12, 8, 32, 0.45) !important;
    transition: transform 0.16s ease, box-shadow 0.18s ease, filter 0.18s ease !important;
  }}
  .stButton > button:hover {{
    transform: translateY(-2px);
    border-color: rgba(255, 111, 230, 0.55) !important;
    box-shadow: 0 10px 26px rgba(255, 111, 230, 0.26) !important;
  }}
  .stButton > button:active {{
    transform: translateY(1px) scale(0.985) !important;
  }}
  .stButton > button[kind="primary"] {{
    background: linear-gradient(135deg, #FF6FE6 0%, #D946EF 52%, #4D3D8F 100%) !important;
    border: 1px solid rgba(255, 194, 238, 0.55) !important;
    color: #1F1747 !important;
    box-shadow: 0 8px 26px rgba(255, 111, 230, 0.38) !important;
  }}
  .stButton > button[kind="primary"]:hover {{
    filter: brightness(1.06);
    box-shadow: 0 12px 32px rgba(255, 111, 230, 0.52) !important;
  }}

  /* Dashed pink file uploader */
  [data-testid="stFileUploaderDropzone"] {{
    background: rgba(23, 17, 58, 0.72) !important;
    border: 2px dashed rgba(255, 111, 230, 0.55) !important;
    border-radius: 16px !important;
  }}

  /* Rounded inputs & selects */
  .stTextArea textarea,
  .stTextInput input,
  div[data-baseweb="select"] > div {{
    background: rgba(23, 17, 58, 0.78) !important;
    border: 1px solid rgba(218, 213, 247, 0.20) !important;
    border-radius: 14px !important;
    color: var(--text-light) !important;
  }}
  .stTextArea textarea:focus,
  .stTextInput input:focus {{
    border-color: var(--hot-pink) !important;
    box-shadow: 0 0 0 2px rgba(255, 111, 230, 0.28) !important;
  }}

  /* Pill-style tabs */
  div[data-baseweb="tab-list"] {{
    gap: 0.5rem;
    background: rgba(43, 34, 96, 0.5);
    padding: 0.35rem;
    border-radius: 999px;
    border: 1px solid rgba(218, 213, 247, 0.18);
  }}
  button[data-baseweb="tab"] {{
    border-radius: 999px !important;
    padding: 0.45rem 1.1rem !important;
    color: var(--lavender) !important;
    font-weight: 600 !important;
  }}
  button[data-baseweb="tab"][aria-selected="true"] {{
    background: linear-gradient(135deg, #FF6FE6, #6C58B5) !important;
    color: #1F1747 !important;
  }}

  /* Rounded expanders & alerts */
  [data-testid="stExpander"],
  [data-testid="stAlert"] {{
    border-radius: 16px !important;
    border: 1px solid rgba(218, 213, 247, 0.22) !important;
    backdrop-filter: blur(12px);
  }}

  /* Severity & status badges */
  .badge-pill {{
    display: inline-block;
    font-size: 0.74rem;
    font-weight: 700;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    padding: 0.28rem 0.85rem;
    border-radius: 999px;
    margin-bottom: 0.5rem;
  }}
  .badge-low {{
    background: rgba(52, 211, 153, 0.18);
    color: #6EE7B7;
    border: 1px solid rgba(52, 211, 153, 0.45);
  }}
  .badge-medium {{
    background: rgba(251, 191, 36, 0.18);
    color: #FDE68A;
    border: 1px solid rgba(251, 191, 36, 0.45);
  }}
  .badge-high {{
    background: rgba(251, 113, 133, 0.22);
    color: #FECDD3;
    border: 1px solid rgba(251, 113, 133, 0.55);
    animation: pulseHigh 2.2s ease-in-out infinite;
  }}
  .badge-pink {{
    background: linear-gradient(135deg, #FF6FE6, #FFC2EE);
    color: var(--ink);
    border: 1px solid rgba(255, 255, 255, 0.45);
  }}
  .badge-lavender {{
    background: rgba(218, 213, 247, 0.20);
    color: var(--text-light);
    border: 1px solid rgba(218, 213, 247, 0.38);
  }}
  .card-light .badge-low {{
    background: rgba(16, 185, 129, 0.18);
    color: #065F46;
    border-color: rgba(16, 185, 129, 0.45);
  }}
  .card-light .badge-medium {{
    background: rgba(245, 158, 11, 0.20);
    color: #92400E;
    border-color: rgba(245, 158, 11, 0.45);
  }}
  .card-light .badge-high {{
    background: rgba(244, 63, 94, 0.18);
    color: #9F1239;
    border-color: rgba(244, 63, 94, 0.48);
  }}

  .cost-range-text {{
    font-size: clamp(1.25rem, 2.5vw, 1.65rem);
    font-weight: 800;
    letter-spacing: -0.02em;
    margin: 0.15rem 0 0.35rem 0;
  }}

  .prevention-box {{
    background: rgba(218, 213, 247, 0.12);
    border: 1px solid rgba(218, 213, 247, 0.22);
    border-left: 4px solid var(--hot-pink);
    border-radius: 12px;
    padding: 0.75rem 0.95rem;
    margin-top: 0.7rem;
    color: var(--text-light);
    font-size: 0.9rem;
    line-height: 1.55;
    overflow-wrap: anywhere;
  }}
  .disclaimer-note {{
    background: rgba(255, 194, 238, 0.12);
    border: 1px solid rgba(255, 111, 230, 0.35);
    border-left: 4px solid var(--hot-pink);
    border-radius: 14px;
    padding: 0.95rem 1.15rem;
    margin-top: 1.25rem;
    color: var(--text-light);
    font-size: 0.92rem;
    line-height: 1.6;
    overflow-wrap: anywhere;
  }}

  @media (max-width: 900px) {{
    .iso-bricks {{
      display: none !important;
    }}
    div[data-testid="stHorizontalBlock"] {{
      flex-wrap: wrap !important;
      gap: 0.85rem !important;
    }}
    div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"] {{
      min-width: 100% !important;
      flex: 1 1 100% !important;
    }}
  }}
  @media (max-width: 640px) {{
    .block-container,
    [data-testid="stMainBlockContainer"] {{
      padding-top: 4.5rem !important;
      padding-left: 0.85rem;
      padding-right: 0.85rem;
      padding-bottom: 2rem;
    }}
    .hero-section {{
      padding: 1.4rem 1.2rem;
      border-radius: 16px;
    }}
  }}

  @media (prefers-reduced-motion: reduce) {{
    *, *::before, *::after {{
      animation: none !important;
      transition: none !important;
    }}
  }}
</style>
<div class="bg-blob bg-blob-pink" aria-hidden="true"></div>
<div class="bg-blob bg-blob-violet" aria-hidden="true"></div>
<div class="iso-bricks" aria-hidden="true">
  <div class="iso-brick b1"></div>
  <div class="iso-brick b2"></div>
  <div class="iso-brick b3"></div>
</div>
""",
        unsafe_allow_html=True,
    )


def badge(label: str, tone: str = "lavender") -> str:
    """Return HTML for a pill badge ('low', 'medium', 'high', 'pink', 'lavender')."""
    tone_cls = {
        "low": "badge-low",
        "medium": "badge-medium",
        "high": "badge-high",
        "pink": "badge-pink",
        "lavender": "badge-lavender",
    }.get(tone.lower(), "badge-lavender")
    return f'<span class="badge-pill {tone_cls}">{html.escape(label)}</span>'


def hero(title: str, tagline: str, badge_text: str = "") -> None:
    """Render the hero section with animated gradient headline and optional pill badge."""
    badge_html = f'<div class="hero-badge">{html.escape(badge_text)}</div>' if badge_text else ""
    st.markdown(
        f"""
<div class="hero-section">
  {badge_html}
  <h1 class="hero-title">{html.escape(title)}</h1>
  <p class="hero-tagline">{html.escape(tagline)}</p>
</div>
""",
        unsafe_allow_html=True,
    )


def section(title: str, subtitle: str = "") -> None:
    """Render a clear section heading and optional muted subtitle."""
    sub_html = f'<p class="section-subtitle">{html.escape(subtitle)}</p>' if subtitle else ""
    st.markdown(
        f"""
<div class="section-header">
  <h2 class="section-title">{html.escape(title)}</h2>
  {sub_html}
</div>
""",
        unsafe_allow_html=True,
    )


def card(
    title: str = "",
    body_html: str = "",
    kicker: str = "",
    variant: str = "glass",
    badge_html: str = "",
) -> None:
    """Render a frosted-glass ('glass') or lavender ink ('light') card."""
    cls = "card-light" if variant == "light" else "card"
    kicker_html = f'<div class="card-kicker">{html.escape(kicker)}</div>' if kicker else ""
    title_html = f'<div class="card-title">{html.escape(title)}</div>' if title else ""
    st.markdown(
        f"""
<div class="{cls}">
  {kicker_html}
  {title_html}
  {badge_html}
  {body_html}
</div>
""",
        unsafe_allow_html=True,
    )
