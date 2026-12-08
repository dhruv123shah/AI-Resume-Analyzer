"""Shared test setup.

The scoring maths doesn't need the heavy NLP models, so spaCy and
Sentence Transformers are replaced with light stand-ins. This keeps the
tests fast and lets them run on any machine without downloading models.
"""
import sys
import types
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

if "spacy" not in sys.modules:
    spacy_stub = types.ModuleType("spacy")
    spacy_stub.Language = object
    spacy_stub.load = lambda *args, **kwargs: None
    sys.modules["spacy"] = spacy_stub

if "sentence_transformers" not in sys.modules:
    st_stub = types.ModuleType("sentence_transformers")

    class SentenceTransformer:  # noqa: D401 - simple stand-in
        def __init__(self, *args, **kwargs):
            pass

    st_stub.SentenceTransformer = SentenceTransformer
    sys.modules["sentence_transformers"] = st_stub
