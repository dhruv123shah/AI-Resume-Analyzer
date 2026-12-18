"""Guests can analyze a resume; only History needs an account."""
import pytest
from fastapi import Depends, FastAPI, HTTPException
from fastapi.security import HTTPAuthorizationCredentials
from fastapi.testclient import TestClient

from backend.api import auth
from backend.api.auth import get_current_user, get_optional_user


def test_guest_gets_none():
    assert get_optional_user(None) is None


def test_bad_token_is_still_rejected(monkeypatch):
    monkeypatch.setattr(auth, "SUPABASE_URL", "https://example.supabase.co")
    creds = HTTPAuthorizationCredentials(scheme="Bearer", credentials="not-a-real-token")
    with pytest.raises(HTTPException) as exc:
        get_optional_user(creds)
    assert exc.value.status_code == 401


def test_routes_guest_vs_history():
    app = FastAPI()

    @app.get("/analyze")
    def analyze(user=Depends(get_optional_user)):
        return {"user": user}

    @app.get("/history")
    def history(user=Depends(get_current_user)):
        return {"user": user}

    client = TestClient(app)
    assert client.get("/analyze").json() == {"user": None}
    assert client.get("/history").status_code == 401
