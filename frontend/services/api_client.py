import os
from typing import Any, Dict, List

import requests
import streamlit as st


@st.cache_resource
def _get_session() -> requests.Session:
    return requests.Session()


def _backend_url() -> str | None:
    """URL of a separately running backend, if one is configured.

    run.bat sets BACKEND_URL for local use. When nothing is set (e.g. on
    Streamlit Community Cloud), the backend runs inside this app instead.
    """
    url = os.getenv("BACKEND_URL")
    if url:
        return url.rstrip("/")
    try:
        return st.secrets["backend"]["url"].rstrip("/")
    except (KeyError, FileNotFoundError, AttributeError):
        return None


@st.cache_resource(show_spinner="Loading the AI models — the first visit takes about a minute...")
def _embedded_backend():
    """Start the FastAPI backend inside this process (loads the models once)."""
    from fastapi.testclient import TestClient
    from backend.main import app

    client = TestClient(app, raise_server_exceptions=False)
    client.__enter__()  # runs the app's startup: loads spaCy + SentenceTransformer
    return client


def _as_requests_response(r) -> requests.Response:
    """Wrap the embedded backend's response so callers can treat it like `requests`."""
    resp = requests.Response()
    resp.status_code = r.status_code
    resp._content = r.content
    resp.headers.update(r.headers)
    resp.url = str(r.url)
    resp.encoding = r.encoding
    return resp


def _request(method: str, path: str, timeout: int = 60, **kwargs) -> requests.Response:
    url = _backend_url()
    if url:
        return _get_session().request(method, f"{url}{path}", timeout=timeout, **kwargs)
    try:
        client = _embedded_backend()
    except Exception as exc:  # model download/load failed
        raise requests.ConnectionError(f"The analysis engine failed to start: {exc}") from exc
    return _as_requests_response(client.request(method, path, **kwargs))


def _auth_headers(access_token: str | None) -> Dict[str, str]:
    # Guests have no token; the analysis still works, it just isn't saved.
    return {"Authorization": f"Bearer {access_token}"} if access_token else {}


def health_check() -> Dict[str, Any]:
    response = _request("GET", "/api/v1/health", timeout=10)
    response.raise_for_status()
    return response.json()


def analyze_resume(
    resume_file,
    access_token: str | None,
    job_description: str = "",
) -> Dict[str, Any]:
    files = {
        "resume": (resume_file.name, resume_file.getvalue(), resume_file.type),
    }
    data = {"job_description": job_description}
    response = _request("POST", "/api/v1/analyze-resume",
        files=files,
        data=data,
        headers=_auth_headers(access_token),
        timeout=180,
    )
    response.raise_for_status()
    return response.json()


def get_history(access_token: str) -> List[Dict[str, Any]]:
    response = _request("GET", "/api/v1/history",
        headers=_auth_headers(access_token),
        timeout=30,
    )
    response.raise_for_status()
    return response.json()


def delete_history_entry(analysis_id: str, access_token: str) -> None:
    response = _request("DELETE", f"/api/v1/history/{analysis_id}",
        headers=_auth_headers(access_token),
        timeout=30,
    )
    response.raise_for_status()


def generate_pdf(analysis_data: Dict[str, Any], access_token: str | None) -> bytes:
    response = _request("POST", "/api/v1/generate-pdf",
        json=analysis_data,
        headers=_auth_headers(access_token),
        timeout=60,
    )
    response.raise_for_status()
    return response.content


def get_history_pdf(analysis_id: str, access_token: str) -> bytes:
    response = _request("GET", f"/api/v1/history/{analysis_id}/pdf",
        headers=_auth_headers(access_token),
        timeout=60,
    )
    response.raise_for_status()
    return response.content
