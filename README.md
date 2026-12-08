# AI Resume Analyzer (ATS Resume Scorer)

[![Live Demo](https://img.shields.io/badge/Live_Demo-Open_the_app-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)](https://dhruv-resume-analyzer.streamlit.app/)

![Python](https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white) ![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=flat-square&logo=fastapi&logoColor=white) ![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=flat-square&logo=streamlit&logoColor=white) ![spaCy](https://img.shields.io/badge/spaCy-09A3D5?style=flat-square&logo=spacy&logoColor=white) ![Sentence Transformers](https://img.shields.io/badge/Sentence_Transformers-F7931E?style=flat-square) ![Groq LLM](https://img.shields.io/badge/Groq_LLM-F54703?style=flat-square) ![Supabase](https://img.shields.io/badge/Supabase-3ECF8E?style=flat-square&logo=supabase&logoColor=white)

A web app that scores how well a resume matches a job description and returns actionable feedback. Built with FastAPI + Streamlit, using spaCy and Sentence Transformers for NLP and the Groq API for LLM-generated suggestions.

## What it does

1. Upload a resume (PDF / DOC / DOCX) and paste a job description.
2. The backend parses the resume, extracts skills and experience, and compares them to the JD using semantic similarity.
3. You get an ATS score, a breakdown by category (formatting, keywords, content, skill validation, ATS compatibility), and LLM-written suggestions for what to improve.
4. Past analyses are saved to your account so you can revisit them.

## Tech stack

- **Frontend:** Streamlit
- **Backend:** FastAPI (Python)
- **NLP:** spaCy (`en_core_web_md`), Sentence Transformers (`all-MiniLM-L6-v2`)
- **LLM:** Groq API (`openai/gpt-oss-120b` by default)
- **Auth + Database:** Supabase (email/password and Google OAuth)
- **PDF report export:** WeasyPrint + Jinja2

## Project structure

```
ai-resume-ats/
├── backend/              FastAPI app, NLP services, API routes
├── frontend/             Streamlit app, views, components
├── jupyter notebooks/    Research and dataset prep (not used at runtime)
├── requirements.txt      Combined backend + frontend dependencies
└── .env.example          Template for environment variables
```

## Quick start (Windows)

1. Double-click **`install.bat`**. It sets up Python, installs every package and model, and creates a `.env` file for your keys (it opens in Notepad — fill it in and save).
2. Double-click **`run.bat`**. It starts the backend and the website and opens `http://localhost:8501` in your browser. Close the two server windows to stop the app.

## Manual setup

### 1. Clone and create a virtual environment

```bash
git clone <repo-url>
cd ai-resume-ats
python -m venv venv
source venv/bin/activate         # Windows: venv\Scripts\activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
python -m spacy download en_core_web_md
```

WeasyPrint needs system libraries on Linux:

```bash
# Fedora
sudo dnf install -y cairo pango gdk-pixbuf2 libffi

# Debian / Ubuntu
sudo apt install -y libcairo2 libpango-1.0-0 libpangoft2-1.0-0 libffi-dev
```

### 3. Configure environment variables

Copy the template and fill in your keys:

```bash
cp .env.example .env
```

You need:

- A **Supabase** project — grab `SUPABASE_URL`, `SUPABASE_KEY` (service role), and `SUPABASE_ANON_KEY` from Project Settings → API.
- A **Groq** API key from [console.groq.com](https://console.groq.com).
- (Optional) Google OAuth set up in the Supabase dashboard if you want Google sign-in.
- (When deployed) `ALLOWED_ORIGINS` set to your frontend's URL so the API accepts its requests.

The Streamlit frontend also reads Supabase config from `frontend/.streamlit/secrets.toml`. Copy `frontend/.streamlit/secrets.toml.example` to `frontend/.streamlit/secrets.toml` and fill it in.

### 4. Run the backend

From the project root:

```bash
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

The API is now at `http://localhost:8000`.

### 5. Run the frontend

In a new terminal (with the venv activated):

```bash
streamlit run frontend/streamlit_app.py
```

The app opens at `http://localhost:8501`.

## Deploy for free (Streamlit Community Cloud)

The website runs the analysis engine inside itself when no separate backend
address is set, so the whole app deploys as one free Streamlit app.

1. Push this repository to GitHub.
2. At https://share.streamlit.io choose **Create app → Deploy a public app from GitHub**.
3. Pick this repository, branch `main`, main file `frontend/streamlit_app.py`,
   and a custom URL. Under **Advanced settings** choose Python 3.12 and paste
   your secrets (see below).
4. In Supabase → Authentication → URL Configuration, set the Site URL to your
   `https://<name>.streamlit.app` address and add `http://localhost:8501` as a
   Redirect URL.

Secrets (TOML):

```toml
SUPABASE_URL = "https://<project>.supabase.co"
SUPABASE_KEY = "sb_secret_..."
SUPABASE_ANON_KEY = "sb_publishable_..."
GROQ_API_KEY = "gsk_..."
AUTH_REDIRECT_URL = "https://<name>.streamlit.app"
```

`packages.txt` installs the Linux libraries needed for PDF export and file-type detection.

## Notes

- **Never commit `.env` or `secrets.toml`** — they hold API keys. Both are in `.gitignore`; check before you push.
- The first run downloads the Sentence Transformer model (~80 MB). It's cached afterwards.
- A Groq key is required: the backend uses it to read the resume and job description. The default model is `openai/gpt-oss-120b`; set `GROQ_MODEL` in `.env` to change it.
- `jupyter notebooks/` is for experimentation and isn't required to run the app.
