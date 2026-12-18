# AI Resume Analyzer (ATS Resume Scorer)

[![Live Demo](https://img.shields.io/badge/Live_Demo-Open_the_app-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)](https://dhruv-resume-analyzer.streamlit.app/)

![Python](https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white) ![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=flat-square&logo=fastapi&logoColor=white) ![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=flat-square&logo=streamlit&logoColor=white) ![spaCy](https://img.shields.io/badge/spaCy-09A3D5?style=flat-square&logo=spacy&logoColor=white) ![Sentence Transformers](https://img.shields.io/badge/Sentence_Transformers-F7931E?style=flat-square) ![Groq LLM](https://img.shields.io/badge/Groq_LLM-F54703?style=flat-square) ![Supabase](https://img.shields.io/badge/Supabase-3ECF8E?style=flat-square&logo=supabase&logoColor=white) [![CI](https://github.com/dhruv123shah/AI-Resume-Analyzer/actions/workflows/ci.yml/badge.svg)](https://github.com/dhruv123shah/AI-Resume-Analyzer/actions/workflows/ci.yml)

### Find out why your resume isn't getting replies

## Why I built it

Most companies use software called an **ATS** (applicant tracking system) to filter resumes before a person ever reads them. If your resume doesn't use the right words for the job, or the software can't read it properly, it gets rejected and you never find out why.

**AI Resume Analyzer** shows you what that software sees. Upload your resume, paste the job post, and you get a score plus a clear list of what to fix.

## What it does

1. **Upload your resume** (PDF, DOC or DOCX) and **paste the job description**.
2. The app **reads your resume**: your skills, experience, education and sections.
3. It **compares your resume with the job** by meaning, not just exact words. For example, it knows "built REST APIs" is close to "backend API development".
4. You get:
   - ✅ An **ATS score**, with a breakdown for formatting, keywords, content, skills and ATS readability
   - 🔍 **Skills the job asks for that your resume is missing**
   - ✍️ **Suggestions written by AI** on what to change, section by section
   - 📄 A **PDF report** you can download
   - 🕓 **Saved history** (if you sign in), so you can compare versions of your resume

## How it works

| Step | What happens | Tool |
|---|---|---|
| Read the file | Pulls the text out of your PDF or Word file | pdfplumber, python-docx |
| Understand the text | Finds skills, job titles and sections | spaCy, Groq LLM |
| Compare with the job | Measures how close the meaning is | Sentence Transformers (`all-MiniLM-L6-v2`) |
| Score it | Combines everything into one ATS score | Python scoring rules |
| Explain it | Writes clear, specific suggestions | Groq API (`openai/gpt-oss-120b`) |
| Save it | Stores your account and past results | Supabase (Postgres + login) |

## Tech stack

- **Website:** Streamlit
- **Backend:** FastAPI (Python)
- **Language understanding:** spaCy (`en_core_web_md`), Sentence Transformers
- **AI suggestions:** Groq API
- **Login and database:** Supabase (email and password; Google sign-in can be turned on)
- **PDF reports:** WeasyPrint + Jinja2

## Try it

**Online:** open the [live demo](https://dhruv-resume-analyzer.streamlit.app/) and upload a resume. No account is needed; create a free one only if you want your results saved to History. If the app is asleep, click the wake-up button and wait about 30 seconds.

**On Windows (easiest):**

1. Double-click **`install.bat`**. It sets up Python, installs every package and model, and creates a `.env` file for your keys (it opens in Notepad: fill it in and save).
2. Double-click **`run.bat`**. It starts the backend and the website and opens `http://localhost:8501` in your browser. Close the two server windows to stop the app.

<details>
<summary><b>Manual setup (any system)</b></summary>

### 1. Clone and create a virtual environment

```bash
git clone https://github.com/dhruv123shah/AI-Resume-Analyzer.git
cd AI-Resume-Analyzer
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
- (Optional) Google sign-in: set up the Google provider in the Supabase dashboard, then add `GOOGLE_SIGNIN_ENABLED=true` to `.env` (or Streamlit secrets) to show the button.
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

</details>

<details>
<summary><b>Deploy your own copy for free (Streamlit Community Cloud)</b></summary>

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

</details>

## Tests

The scoring rules and skill matching have unit tests. They run in a second and don't need the NLP models or any API keys:

```bash
pip install -r requirements-dev.txt
pytest
```

They also run automatically on GitHub for every push.

## Good to know

- **Never commit `.env` or `secrets.toml`**: they hold API keys. Both are in `.gitignore`; check before you push.
- The first run downloads the Sentence Transformer model (~80 MB). It's cached afterwards.
- A Groq key is required: the backend uses it to read the resume and job description. The default model is `openai/gpt-oss-120b`; set `GROQ_MODEL` in `.env` to change it.
- `notebooks/` holds the experiments behind the model choices (data exploration, BERT embeddings and fine-tuning). They aren't needed to run the app.

## What I'd add next

- A tailored cover letter for each job post
- Side-by-side comparison of two resume versions
- Support for more languages
