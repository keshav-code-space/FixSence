import html
import io
import os
import re
from dotenv import load_dotenv
from PIL import Image
# pyrefly: ignore [missing-import]
import google.genai as genai
# pyrefly: ignore [missing-import]
from google.genai import types as genai_types
from langchain_chroma import Chroma
from langchain_google_genai import GoogleGenerativeAIEmbeddings
import streamlit as st

from styles import (
    CHROMA_DB_DIR,
    DATA_DIR,
    FAVICON_PATH,
    KNOWLEDGE_DIR,
    LOGO_PATH,
    REPAIR_DATA_PATH,
    badge,
    card,
    hero,
    inject_styles,
    load_repair_data,
    section,
)

# ─────────────────────────────────────────────
#  SETUP
# ─────────────────────────────────────────────
load_dotenv()


def get_secret(name: str) -> str | None:
    """Read a secret from environment variables first, falling back to st.secrets."""
    value = os.getenv(name)
    if value:
        return value
    try:
        secret_val = st.secrets.get(name)
        return str(secret_val) if secret_val else None
    except Exception:
        return None


GOOGLE_API_KEY = get_secret("GOOGLE_API_KEY")
ROBOFLOW_API_KEY = get_secret("ROBOFLOW_API_KEY")
_genai_client = genai.Client(api_key=GOOGLE_API_KEY) if GOOGLE_API_KEY else None

# ─────────────────────────────────────────────
#  PAGE CONFIG & BRANDING
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="FixSense — Smart Device Diagnosis",
    page_icon=FAVICON_PATH,
    layout="wide",
    initial_sidebar_state="expanded",
)

st.logo(LOGO_PATH, size="large", icon_image=FAVICON_PATH)
inject_styles()

st.session_state.setdefault("session_scans", 0)
st.session_state.setdefault("session_damages_detected", 0)
st.session_state.setdefault("session_estimated_costs", [])


# ─────────────────────────────────────────────
#  LOAD MODELS + VECTOR STORE (cached)
# ─────────────────────────────────────────────
@st.cache_resource(show_spinner=False)
def load_vectorstore():
    embedding_model = GoogleGenerativeAIEmbeddings(
        model="models/gemini-embedding-001",
        google_api_key=GOOGLE_API_KEY,
    )
    return Chroma(
        persist_directory=CHROMA_DB_DIR,
        embedding_function=embedding_model,
    )


# ─────────────────────────────────────────────
#  VISION ANALYSIS
# ─────────────────────────────────────────────
def analyze_image_with_gemini(image_bytes: bytes, user_issue: str) -> str:
    """Use Gemini Vision (google.genai SDK) to analyze the uploaded component image."""
    if _genai_client is None:
        raise ValueError("GOOGLE_API_KEY is not configured. Add it to your .env file.")

    vision_prompt = f"""
You are an expert electronics repair technician.

The user has reported this device issue: "{user_issue}"

Analyze the uploaded internal component image and provide:
1. What device/components are visible (e.g., motherboard, CPU, RAM, battery, etc.)
2. Any visually obvious damage, burn marks, swollen capacitors, corrosion, loose cables, or physical damage
3. Which specific components appear suspect or potentially faulty
4. Any component identifiers you can see (model numbers, chip names)

Be specific and technical. Format as a structured analysis.
"""
    image_part = genai_types.Part.from_bytes(data=image_bytes, mime_type="image/jpeg")
    response = _genai_client.models.generate_content(
        model="gemini-2.5-flash",
        contents=[vision_prompt, image_part],
    )
    return response.text


# ─────────────────────────────────────────────
#  RAG DIAGNOSIS
# ─────────────────────────────────────────────
def run_rag_diagnosis(user_issue: str, vision_analysis: str, vectorstore) -> dict:
    """Retrieve relevant docs and generate structured diagnosis."""
    if _genai_client is None:
        raise ValueError("GOOGLE_API_KEY is not configured. Add it to your .env file.")

    combined_query = f"{user_issue}. Components identified: {vision_analysis[:300]}"

    retriever = vectorstore.as_retriever(search_kwargs={"k": 5})
    docs = retriever.invoke(combined_query)
    context = "\n\n---\n\n".join([doc.page_content for doc in docs])

    diagnosis_prompt = f"""
You are FixSense, an expert device repair assistant.

USER'S REPORTED ISSUE:
{user_issue}

COMPONENT IMAGE ANALYSIS (from AI vision):
{vision_analysis}

RETRIEVED REPAIR KNOWLEDGE BASE:
{context}

Based on all the above information, generate a STRUCTURED DIAGNOSIS REPORT.

Return your response in EXACTLY this format (use these exact headers):

## POSSIBLE CAUSES
List 3-5 most likely causes of the issue, ordered from most to least likely.
For each cause, briefly explain why it could be responsible.

## RECOMMENDED FIXES
For each cause, provide numbered step-by-step repair instructions.
Be specific with tools needed, settings to check, parts to replace.
Include difficulty level for each fix: [EASY] [MEDIUM] [HARD]

## VERDICT
Start with either:
✅ USER CAN FIX THIS — if the issue can be resolved by the user at home
🏥 GO TO SERVICE CENTER — if professional repair is required

Then explain the reasoning for your verdict in 2-3 sentences.
If user can fix it, mention the approximate cost of parts/tools needed.
If service center is needed, explain what the technician will likely do.

## ADDITIONAL TIPS
2-3 preventive tips to avoid this issue in the future.
"""

    response = _genai_client.models.generate_content(
        model="gemini-2.5-flash",
        contents=diagnosis_prompt,
        config=genai_types.GenerateContentConfig(temperature=0.3),
    )
    full_text = response.text

    sections = {
        "causes": "",
        "fixes": "",
        "verdict": "",
        "tips": "",
        "raw": full_text,
    }

    lines = full_text.split("\n")
    current_section = None
    buffer = []

    for line in lines:
        if "## POSSIBLE CAUSES" in line:
            current_section = "causes"
            buffer = []
        elif "## RECOMMENDED FIXES" in line:
            if current_section:
                sections[current_section] = "\n".join(buffer).strip()
            current_section = "fixes"
            buffer = []
        elif "## VERDICT" in line:
            if current_section:
                sections[current_section] = "\n".join(buffer).strip()
            current_section = "verdict"
            buffer = []
        elif "## ADDITIONAL TIPS" in line:
            if current_section:
                sections[current_section] = "\n".join(buffer).strip()
            current_section = "tips"
            buffer = []
        else:
            if current_section:
                buffer.append(line)

    if current_section and buffer:
        sections[current_section] = "\n".join(buffer).strip()

    return sections


# ─────────────────────────────────────────────
#  DAMAGE CATALOG & MATCHING
# ─────────────────────────────────────────────
DAMAGE_KEYWORDS = {
    "burn_marks": [
        "burn mark", "burn marks", "burnt", "scorch", "scorched",
        "charred", "charring", "blister", "thermal damage", "smoke stain",
    ],
    "swollen_capacitors": [
        "swollen capacitor", "bulging capacitor", "leaking capacitor",
        "blown capacitor", "domed capacitor", "bulging cap", "swollen cap",
    ],
    "swollen_battery": [
        "swollen battery", "bloated battery", "puffed battery",
        "bulging battery", "swollen lithium", "swollen cell", "battery swell",
    ],
    "corrosion": [
        "corrosion", "corroded", "rust", "oxidized", "oxidation",
        "liquid damage", "water damage", "mineral deposit", "green residue",
        "white residue",
    ],
    "loose_cables": [
        "loose cable", "loose cables", "disconnected cable", "unseated",
        "detached ribbon", "loose ribbon", "loose connector", "dislodged",
        "partially detached",
    ],
    "physical_damage": [
        "cracked", "crack", "fractured", "shattered", "chipped",
        "physical damage", "dented", "snapped", "broken housing", "broken screen",
    ],
    "bent_pins": [
        "bent pin", "bent pins", "damaged pin", "damaged pins",
        "pushed-back pin", "bent contact", "deformed pin", "broken pin",
    ],
    "dust_thermal": [
        "dust buildup", "dust clogging", "clogged fan", "clogged vent",
        "dried thermal paste", "blocked fan", "heavy dust", "dust mat",
    ],
    "blown_fuse_ic": [
        "blown fuse", "damaged ic", "burnt ic", "cracked ic",
        "pitted ic", "failed mosfet", "shorted ic", "shorted mosfet",
    ],
}

_NEGATION_RE = re.compile(
    r"\b(?:no|not|none|without|absent|free of|neither|nor|never)\b",
    re.IGNORECASE,
)


def load_damage_catalog() -> list[dict]:
    if not os.path.isfile(REPAIR_DATA_PATH):
        return []
    try:
        return load_repair_data(REPAIR_DATA_PATH)
    except Exception:
        return []


def detect_damage_from_vision(vision_analysis: str, damage_types: list[dict]) -> dict | None:
    """Match non-negated visual damage cues from Gemini Vision output to repair_data.json."""
    if not vision_analysis or not damage_types:
        return None

    clauses = re.split(r"[\n.;,()]+|\b(?:but|however|although|except)\b", vision_analysis, flags=re.IGNORECASE)
    active_clauses = [c.lower() for c in clauses if c.strip() and not _NEGATION_RE.search(c)]
    if not active_clauses:
        return None

    scores: dict[str, int] = {}
    for damage_id, keywords in DAMAGE_KEYWORDS.items():
        hits = sum(1 for clause in active_clauses for kw in keywords if kw in clause)
        if hits > 0:
            scores[damage_id] = hits

    if not scores:
        return None

    by_id = {d["id"]: d for d in damage_types if "id" in d}
    best_id = max(scores, key=lambda did: scores[did])
    return by_id.get(best_id)


# ─────────────────────────────────────────────
#  SIDEBAR (App Info & Environment Status)
# ─────────────────────────────────────────────
def _count_files(directory: str, suffix: str) -> int:
    if not os.path.isdir(directory):
        return 0
    return sum(1 for f in os.listdir(directory) if f.lower().endswith(suffix))


with st.sidebar:
    st.markdown("## 🔧 FixSense")
    st.caption("See the fault. Know the fix.")
    st.divider()

    st.markdown("### How It Works")
    st.markdown(
        """
1. **Describe** your device's symptoms.
2. **Upload** an internal component photo *(optional)*.
3. **Analyze** with Gemini Vision + ChromaDB repair manuals to get causes, fixes, and a repair verdict.
"""
    )

    st.divider()
    st.markdown("### System Status")
    has_api_key = bool(GOOGLE_API_KEY)
    has_roboflow_key = bool(ROBOFLOW_API_KEY)
    has_chroma = os.path.isdir(CHROMA_DB_DIR) and bool(os.listdir(CHROMA_DB_DIR))
    pdf_count = _count_files(DATA_DIR, ".pdf")
    txt_count = _count_files(KNOWLEDGE_DIR, ".txt")

    st.markdown(
        badge("● Gemini API Key Loaded", "low") if has_api_key else badge("● Missing GOOGLE_API_KEY", "medium"),
        unsafe_allow_html=True,
    )
    st.markdown(
        badge("● Roboflow Key Loaded", "low") if has_roboflow_key else badge("○ Roboflow Key Optional", "lavender"),
        unsafe_allow_html=True,
    )
    st.markdown(
        badge("● Knowledge Base Ready", "low") if has_chroma else badge("● Run build_db.py First", "medium"),
        unsafe_allow_html=True,
    )
    st.caption(f"Sources: {pdf_count} PDF manuals · {txt_count} text guides")

    st.divider()
    st.markdown("### Tech Stack")
    st.markdown(
        """
- **Vision & LLM:** Gemini 2.5 Flash
- **Embeddings:** `gemini-embedding-001`
- **Vector Store:** ChromaDB (local)
- **RAG Framework:** LangChain
"""
    )
    st.info("Supported image formats: JPG, JPEG, PNG, WEBP, BMP. Use clear, well-lit photos of the PCB or component.")
    st.caption("🚀 Roboflow object detection integration coming soon.")


# ─────────────────────────────────────────────
#  HERO & SESSION OVERVIEW
# ─────────────────────────────────────────────
hero(
    badge_text="FixSense · Multimodal Hardware Diagnostics",
    title="FixSense — Smart Hardware Diagnostics",
    tagline="See the fault. Know the fix. Describe the symptom and upload an internal photo to pinpoint visual component damage, retrieve grounded repair manuals, and get a clear DIY vs. service verdict.",
)

section(
    title="Session Overview",
    subtitle="Live diagnostics telemetry across your current session.",
)
stats_slot = st.empty()


# ─────────────────────────────────────────────
#  DIAGNOSIS WORKSPACE
# ─────────────────────────────────────────────
section(
    title="Diagnosis Workspace",
    subtitle="Upload a component image on the left and review your structured report on the right.",
)
col_left, col_right = st.columns([1, 1.15], gap="large")

with col_left:
    with st.container(border=True):
        st.markdown('<div class="card-kicker">Step 1 · Photo</div>', unsafe_allow_html=True)
        st.markdown('<div class="card-title">📸 Upload Internal Component Image</div>', unsafe_allow_html=True)
        uploaded_file = st.file_uploader(
            label="component_image",
            label_visibility="collapsed",
            type=["jpg", "jpeg", "png", "webp", "bmp"],
            help="Upload a photo of the internal components (motherboard, PCB, battery area, etc.)",
        )
        if uploaded_file:
            img = Image.open(uploaded_file)
            st.image(img, caption="Uploaded Component Preview", use_container_width=True)
        else:
            st.caption("Optional — uploading a photo enables Gemini Vision component & damage inspection.")

    with st.container(border=True):
        st.markdown('<div class="card-kicker">Step 2 · Symptoms</div>', unsafe_allow_html=True)
        st.markdown('<div class="card-title">📝 Describe the Issue</div>', unsafe_allow_html=True)
        user_issue = st.text_area(
            label="issue_input",
            label_visibility="collapsed",
            placeholder="e.g., My laptop suddenly stopped turning on. The charging LED was blinking but now it's completely dead...",
            height=170,
            key="issue_text",
        )

    diagnose_btn = st.button(
        "🔍 Run AI Diagnosis",
        key="diagnose_btn",
        type="primary",
        use_container_width=True,
    )

with col_right:
    if diagnose_btn:
        if not user_issue.strip():
            st.error("⚠️ Please describe your device issue before running diagnosis.")
            st.stop()

        if _genai_client is None:
            st.error("❌ `GOOGLE_API_KEY` is missing. Add it to your `.env` file and restart the app.")
            st.stop()

        with st.spinner("Loading knowledge base..."):
            try:
                vectorstore = load_vectorstore()
            except Exception as e:
                st.error(f"❌ Could not load knowledge base. Run `build_db.py` first.\n\nError: {e}")
                st.stop()

        vision_analysis = ""
        if uploaded_file:
            with st.spinner("🔬 Analyzing component image with AI Vision..."):
                try:
                    uploaded_file.seek(0)
                    image_bytes = uploaded_file.read()
                    img = Image.open(io.BytesIO(image_bytes)).convert("RGB")
                    buf = io.BytesIO()
                    img.save(buf, format="JPEG", quality=85)
                    vision_analysis = analyze_image_with_gemini(buf.getvalue(), user_issue)
                except Exception as e:
                    st.warning(f"⚠️ Vision analysis failed: {e}. Proceeding with text-only diagnosis.")
                    vision_analysis = "Image analysis unavailable."
        else:
            vision_analysis = "No image provided. Diagnosis based on text description only."

        with st.spinner("🧠 Retrieving repair knowledge & generating diagnosis..."):
            try:
                sections = run_rag_diagnosis(user_issue, vision_analysis, vectorstore)
            except Exception as e:
                st.error(f"❌ Diagnosis failed: {e}")
                st.stop()

        damage_catalog = load_damage_catalog()
        vision_ran = bool(uploaded_file and vision_analysis and "unavailable" not in vision_analysis)
        detected_damage = (
            detect_damage_from_vision(vision_analysis, damage_catalog)
            if vision_ran
            else None
        )

        st.session_state["session_scans"] += 1
        if detected_damage:
            st.session_state["session_damages_detected"] += 1
            sev_key = detected_damage.get("severity", "medium").lower()
            sev_est = detected_damage.get("cost_estimates", {}).get(sev_key)
            if sev_est:
                mid_cost = (
                    int(sev_est["parts_min"])
                    + int(sev_est["labour_min"])
                    + int(sev_est["parts_max"])
                    + int(sev_est["labour_max"])
                ) // 2
                st.session_state["session_estimated_costs"].append(mid_cost)

        st.session_state["detected_damage_id"] = detected_damage["id"] if detected_damage else None
        st.session_state["last_diagnosis"] = {
            "vision_ran": vision_ran,
            "vision_analysis": vision_analysis,
            "sections": sections,
            "detected_damage": detected_damage,
        }

    last_diag = st.session_state.get("last_diagnosis")

    if last_diag:
        vision_ran = last_diag["vision_ran"]
        vision_analysis = last_diag["vision_analysis"]
        sections = last_diag["sections"]
        detected_damage = last_diag.get("detected_damage")

        if vision_ran:
            with st.container(border=True):
                st.markdown('<div class="card-kicker">Vision Inspection</div>', unsafe_allow_html=True)
                st.markdown('<div class="card-title">🔬 Component Image Analysis</div>', unsafe_allow_html=True)
                st.markdown(vision_analysis)

                if detected_damage:
                    st.info(
                        f"Detected damage type: **{detected_damage.get('icon', '🔧')} {detected_damage['name']}**"
                    )
                    if st.button(
                        "💰 See repair cost",
                        key="see_repair_cost_btn",
                        type="primary",
                        use_container_width=True,
                    ):
                        st.session_state["selected_damage_id"] = detected_damage["id"]
                        st.switch_page("pages/2_Repair_Cost.py")

        if sections["verdict"]:
            verdict_text = sections["verdict"]
            is_user_fix = "USER CAN FIX" in verdict_text or "✅" in verdict_text
            verdict_tone = "low" if is_user_fix else "high"
            badge_text = "✅ User Can Fix This" if is_user_fix else "🏥 Go To Service Center"
            cleaned_verdict = (
                verdict_text.replace("USER CAN FIX THIS", "")
                .replace("GO TO SERVICE CENTER", "")
                .replace("✅", "")
                .replace("🏥", "")
                .strip()
            )
            verdict_html = (
                f'<p class="card-muted">{html.escape(cleaned_verdict).replace(chr(10), "<br>")}</p>'
                if cleaned_verdict
                else ""
            )
            card(
                kicker="Key Result · Recommendation",
                title="📋 Repair Verdict",
                variant="light",
                badge_html=badge(badge_text, verdict_tone),
                body_html=verdict_html,
            )

        if sections["causes"]:
            with st.container(border=True):
                st.markdown('<div class="card-kicker">Root Causes</div>', unsafe_allow_html=True)
                st.markdown('<div class="card-title">⚠️ Possible Causes</div>', unsafe_allow_html=True)
                st.markdown(sections["causes"])

        if sections["fixes"]:
            with st.container(border=True):
                st.markdown('<div class="card-kicker">Action Plan</div>', unsafe_allow_html=True)
                st.markdown('<div class="card-title">🛠️ Recommended Fixes</div>', unsafe_allow_html=True)
                st.markdown(sections["fixes"])

        if sections["tips"]:
            with st.container(border=True):
                st.markdown('<div class="card-kicker">Maintenance</div>', unsafe_allow_html=True)
                st.markdown('<div class="card-title">💡 Prevention Tips</div>', unsafe_allow_html=True)
                st.markdown(sections["tips"])

        if not any([sections["causes"], sections["fixes"], sections["verdict"]]):
            with st.container(border=True):
                st.markdown('<div class="card-title">🧠 AI Diagnosis</div>', unsafe_allow_html=True)
                st.markdown(sections["raw"])

    else:
        with st.container(border=True):
            st.markdown('<div class="card-kicker">Diagnosis Workspace</div>', unsafe_allow_html=True)
            st.markdown('<div class="card-title">Ready to Diagnose</div>', unsafe_allow_html=True)
            st.markdown(
                "Upload a component image and describe what happened on the left, then click **Run AI Diagnosis** to view your structured report here."
            )
            st.markdown("")
            g1, g2, g3 = st.columns(3, gap="small")
            with g1:
                card(
                    kicker="Step 1",
                    title="1. Photo",
                    body_html='<p class="card-muted">Detects burnt parts, loose cables, or swollen capacitors.</p>',
                )
            with g2:
                card(
                    kicker="Step 2",
                    title="2. RAG Search",
                    body_html='<p class="card-muted">Retrieves matching guidance from local repair manuals.</p>',
                )
            with g3:
                card(
                    kicker="Step 3",
                    title="3. Verdict",
                    body_html='<p class="card-muted">Ranked causes, difficulty-tagged steps, and DIY safety verdict.</p>',
                )


# ─────────────────────────────────────────────
#  POPULATE LIVE SESSION STATS STRIP
# ─────────────────────────────────────────────
catalog_count = len(load_damage_catalog())
estimated_costs = st.session_state["session_estimated_costs"]
avg_cost = round(sum(estimated_costs) / len(estimated_costs)) if estimated_costs else None

with stats_slot.container():
    m1, m2, m3, m4 = st.columns(4, gap="medium")
    with m1:
        st.metric("Scans This Session", st.session_state["session_scans"])
    with m2:
        st.metric("Damages Detected", st.session_state["session_damages_detected"])
    with m3:
        st.metric("Avg. Est. Repair", f"₹{avg_cost:,}" if avg_cost is not None else "—")
    with m4:
        st.metric("Catalog Faults", catalog_count)
    st.markdown("")

st.divider()
st.caption("FixSense · See the fault. Know the fix.")
