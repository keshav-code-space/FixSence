# 🔧 FixSense

> **See the fault. Know the fix.**

An AI-powered multimodal hardware diagnostics assistant that analyzes device symptoms and internal component photos to pinpoint faults, browse detectable damage types, and estimate repair costs in Indian Rupees (₹).

![Python](https://img.shields.io/badge/Python-3.10%2B-blue?style=flat-square&logo=python)
![Streamlit](https://img.shields.io/badge/Streamlit-1.x-red?style=flat-square&logo=streamlit)
![LangChain](https://img.shields.io/badge/LangChain-RAG-green?style=flat-square)
![Gemini](https://img.shields.io/badge/Google-Gemini_2.5_Flash-orange?style=flat-square&logo=google)
![ChromaDB](https://img.shields.io/badge/ChromaDB-Vector_Store-purple?style=flat-square)

---

## 📌 Features

1. **AI Diagnosis (`app.py`)**
   - Combines symptom descriptions with **Gemini 2.5 Flash Vision** component inspection.
   - Retrieves grounded repair procedures from a local **ChromaDB** knowledge base (`models/gemini-embedding-001`).
   - Returns structured **Possible Causes**, **Recommended Fixes** (`[EASY]`, `[MEDIUM]`, `[HARD]`), **Repair Verdict** (`User Can Fix` vs. `Go To Service Center`), and **Prevention Tips**.
   - Automatically matches visually detected faults to jump straight into the **Repair Cost** page via `st.session_state`.
2. **Damage Info (`pages/1_Damage_Info.py`)**
   - Searchable, severity-filtered reference catalog of detectable hardware damage types loaded from `data/repair_data.json`.
3. **Repair Cost Estimator (`pages/2_Repair_Cost.py`)**
   - Estimates parts vs. labour ranges in Indian Rupees (`₹`) across `Low`, `Medium`, and `High` severity levels with a breakdown bar chart and DIY vs. professional comparison.

---

## 📂 Project Structure

```text
├── app.py                      # Main FixSense Streamlit diagnosis page
├── styles.py                   # Shared theme, background, cards, and UI helpers
├── build_db.py                 # Builds the local ChromaDB vector store
├── requirements.txt            # Python dependencies
├── .gitignore                  # Excludes .env, .venv/, __pycache__/, secrets, chroma_db/
├── .streamlit/
│   └── config.toml             # Streamlit theme and client toolbar config
├── assets/
│   ├── logo.svg                # FixSense brand logo
│   └── favicon.svg             # FixSense square favicon
├── pages/
│   ├── 1_Damage_Info.py        # Detectable hardware damage catalog
│   └── 2_Repair_Cost.py        # INR (₹) repair cost estimator
├── data/
│   ├── repair_data.json        # Structured damage & cost catalog
│   └── *.pdf                   # Repair manuals for RAG
├── knowledge/
│   └── *.txt                   # Curated hardware troubleshooting guides
└── chroma_db/                  # Generated vector store (not committed)
```

---

## ⚙️ Local Setup

### 1. Create & Activate a Virtual Environment

```bash
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS / Linux
source .venv/bin/activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure API Keys

FixSense reads `GOOGLE_API_KEY` and `ROBOFLOW_API_KEY` from environment variables (`os.getenv`) or Streamlit secrets (`st.secrets`).

Create a `.env` file in the project root (never commit it):

```env
GOOGLE_API_KEY=your_actual_google_api_key_here
ROBOFLOW_API_KEY=your_actual_roboflow_api_key_here
```

- **`GOOGLE_API_KEY`** *(required)* — used for Gemini Vision, Gemini 2.5 Flash diagnosis, and `gemini-embedding-001` embeddings. Get one at [aistudio.google.com](https://aistudio.google.com).
- **`ROBOFLOW_API_KEY`** *(optional)* — reserved for Roboflow object-detection integration.

### 4. Build the Vector Database

Index the PDFs in `data/` and text guides in `knowledge/` into `chroma_db/` (resumable if rate-limited):

```bash
python build_db.py
```

### 5. Run the App

```bash
streamlit run app.py
```

---

## 🚀 Deploying on Render

1. Push your repository to GitHub (confirm `.env`, `.venv/`, `__pycache__/`, and `.streamlit/secrets.toml` are ignored and no keys are committed).
2. Create a new **Web Service** on [Render](https://render.com) connected to your repo.
3. Configure the service settings:
   - **Environment:** `Python 3`
   - **Build Command:**
     ```bash
     pip install -r requirements.txt
     ```
   - **Start Command:**
     ```bash
     streamlit run app.py --server.port $PORT --server.address 0.0.0.0 --server.headless true
     ```
4. Add Environment Variables in Render's **Environment** tab:
   - `GOOGLE_API_KEY` = your Google Gemini API key
   - `ROBOFLOW_API_KEY` = your Roboflow API key *(optional)*
5. **Note on `chroma_db/`:** Because `chroma_db/` is excluded from Git and `build_db.py` indexes large PDFs over the Gemini Embedding API (which can take 20–40 minutes on free-tier rate limits), either mount a Render persistent disk and run `python build_db.py` once via the Render shell, or pre-build `chroma_db/` on a persistent volume before running diagnoses.

---

## 🙏 Credits

Based on [AI-Repair-Assistant](https://github.com/Gagan-AIML/AI-Repair-Assistant) by Gagan-AIML.
