import logging
import httpx
import json
from datetime import datetime, timezone
from typing import List, Optional, Dict

logger = logging.getLogger('ats_resume_scorer')

from backend.core.config import SUPABASE_URL, SUPABASE_KEY

_http_client: Optional[httpx.AsyncClient] = None


def _get_http_client() -> httpx.AsyncClient:
    global _http_client
    if _http_client is None or _http_client.is_closed:
        _http_client = httpx.AsyncClient(timeout=15.0)
    return _http_client


async def close_http_client() -> None:
    global _http_client
    if _http_client is not None and not _http_client.is_closed:
        await _http_client.aclose()
        _http_client = None


def _get_headers():
    if not SUPABASE_URL or not SUPABASE_KEY:
        return None
    headers = {
        "apikey": SUPABASE_KEY,
        "Content-Type": "application/json",
        "Prefer": "return=representation"
    }
    # Legacy service_role keys are JWTs and go in the Authorization header too.
    # New-format secret keys (sb_secret_...) are not JWTs and must only be sent as `apikey`.
    if SUPABASE_KEY.startswith("eyJ"):
        headers["Authorization"] = f"Bearer {SUPABASE_KEY}"
    return headers

async def save_analysis(user_id: str, filename: str, analysis_result: Dict) -> Optional[str]:
    headers = _get_headers()
    if not headers:
        return None

    def _json_default(o):
        if hasattr(o, 'model_dump'):
            return o.model_dump()
        return str(o)
    serializable_result = json.loads(json.dumps(analysis_result, default=_json_default))

    doc = {
        "user_id": user_id,
        "filename": filename,
        "ats_score": serializable_result.get("ats_score", 0),
        "keyword_match": serializable_result.get("keyword_match", 0),
        "missing_keywords": serializable_result.get("missing_keywords", []),
        "created_at": datetime.now(timezone.utc).isoformat(),
        "analysis_result": serializable_result,
    }

    url = f"{SUPABASE_URL.rstrip('/')}/rest/v1/analyses"
    
    try:
        client = _get_http_client()
        response = await client.post(url, headers=headers, json=doc)
        response.raise_for_status()
        data = response.json()
        if data and len(data) > 0:
            inserted_id = str(data[0].get("id"))
            logger.info(f"Saved analysis for user {user_id}: {inserted_id}")
            return inserted_id
        return None
    except Exception as exc:
        logger.error(f"Failed to save analysis to Supabase: {exc}")
        return None

async def get_user_history(user_id: str) -> List[Dict]:
    headers = _get_headers()
    if not headers:
        return []

    url = f"{SUPABASE_URL.rstrip('/')}/rest/v1/analyses"
    
    try:
        client = _get_http_client()
        response = await client.get(
            url, 
            headers=headers, 
            params={
                "user_id": f"eq.{user_id}",
                "order": "created_at.desc"
            }
        )
        response.raise_for_status()
        docs = response.json()
        
        results = []
        for doc in docs:
            results.append({
                "id": str(doc.get("id")),
                "filename": doc.get("filename", "resume"),
                "resume_name": doc.get("filename", "resume"),
                "job_title": "Software Engineer",
                "ats_score": doc.get("ats_score", 0),
                "keyword_match": doc.get("keyword_match", 0),
                "missing_keywords": doc.get("missing_keywords", []),
                "date": doc.get("created_at", ""),
                "created_at": doc.get("created_at", ""),
                "analysis_result": doc.get("analysis_result", {}),
            })
        return results
    except Exception as exc:
        logger.error(f"Failed to fetch history from Supabase: {exc}")
        return []

async def get_analysis_by_id(analysis_id: str, user_id: str) -> Optional[Dict]:
    headers = _get_headers()
    if not headers:
        return None

    url = f"{SUPABASE_URL.rstrip('/')}/rest/v1/analyses"
    try:
        client = _get_http_client()
        response = await client.get(
            url,
            headers=headers,
            params={
                "id": f"eq.{analysis_id}",
                "user_id": f"eq.{user_id}",
                "select": "analysis_result",
                "limit": "1",
            },
        )
        response.raise_for_status()
        docs = response.json()
        if docs:
            return docs[0].get("analysis_result")
        return None
    except Exception as exc:
        logger.error(f"Failed to fetch analysis {analysis_id}: {exc}")
        return None

async def delete_analysis(analysis_id: str, user_id: str) -> bool:
    headers = _get_headers()
    if not headers:
        return False

    url = f"{SUPABASE_URL.rstrip('/')}/rest/v1/analyses"
    
    try:
        client = _get_http_client()
        response = await client.delete(
            url, 
            headers=headers, 
            params={
                "id": f"eq.{analysis_id}",
                "user_id": f"eq.{user_id}"
            }
        )
        response.raise_for_status()
        return True
    except Exception as exc:
        logger.error(f"Failed to delete analysis {analysis_id}: {exc}")
        return False
