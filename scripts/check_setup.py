"""Checks that every package and model the project needs can be loaded."""
import importlib
import warnings

warnings.filterwarnings("ignore")

MODULES = [
    "fastapi", "uvicorn", "pydantic", "multipart", "dotenv", "spacy",
    "sentence_transformers", "numpy", "rapidfuzz", "pdfplumber", "PyPDF2",
    "docx", "magic", "jinja2", "httpx", "groq", "jwt", "streamlit",
    "requests", "supabase",
]

ok = True
for name in MODULES:
    try:
        importlib.import_module(name)
        print(f"[OK]   {name}")
    except Exception as exc:
        ok = False
        print(f"[FAIL] {name}: {exc}")

import spacy
for model in ("en_core_web_md", "en_core_web_sm"):
    try:
        spacy.load(model)
        print(f"[OK]   spaCy model {model}")
    except Exception as exc:
        ok = False
        print(f"[FAIL] spaCy model {model}: {exc}")

try:
    from sentence_transformers import SentenceTransformer
    SentenceTransformer("all-MiniLM-L6-v2")
    print("[OK]   SentenceTransformer all-MiniLM-L6-v2")
except Exception as exc:
    ok = False
    print(f"[FAIL] SentenceTransformer all-MiniLM-L6-v2: {exc}")

try:
    from weasyprint import HTML
    HTML(string="<p>test</p>").write_pdf()
    print("[OK]   weasyprint (PDF export works)")
except Exception as exc:
    print(f"[WARN] weasyprint can't render PDFs: {exc}")
    print("       PDF export needs the GTK/Pango libraries on Windows. Scoring still works.")

print("\nRESULT:", "ALL REQUIRED PACKAGES OK" if ok else "SOME PACKAGES FAILED")
