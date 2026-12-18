import os
from datetime import UTC, datetime
from uuid import uuid4

from supabase import create_client


def _get_client():
    url = os.environ.get("SUPABASE_URL")
    key = os.environ.get("SUPABASE_SERVICE_ROLE_KEY")
    if not url or not key:
        raise RuntimeError(
            "SUPABASE_URL 또는 SUPABASE_SERVICE_ROLE_KEY 환경변수가 없습니다."
        )
    return create_client(url, key)


def create_chat(
    user_id: str, question: str, answer: str, model: str = "openai"
) -> dict:
    client = _get_client()
    payload = {
        "id": str(uuid4()),
        "user_id": user_id,
        "question": question,
        "answer": answer,
        "model": model,
        "created_at": datetime.now(UTC).isoformat(),
    }
    res = client.table("aichat").insert(payload).execute()
    return res.data[0] if res.data else payload


def list_chat(user_id: str, limit: int = 20) -> list[dict]:
    client = _get_client()
    res = (
        client.table("aichat")
        .select("*")
        .eq("user_id", user_id)
        .order("created_at", desc=True)
        .limit(limit)
        .execute()
    )
    return res.data or []


def list_all_chats(limit: int = 50):
    safe_limit = max(1, min(int(limit), 200))
    res = (
        get_supabase()
        .table("aichat")
        .select("*")
        .order("created_at", desc=True)
        .limit(safe_limit)
        .execute()
    )
    return res.data or []


def verify_admin(admin_id: str, admin_key: str) -> bool:
    clean_id = (admin_id or "").strip()
    clean_key = (admin_key or "").strip()
    if not clean_id or not clean_key:
        return False

    res = (
        get_supabase()
        .table("admin_users")
        .select("id, admin_id, is_active")
        .eq("admin_id", clean_id)
        .eq("admin_key", clean_key)
        .eq("is_active", True)
        .limit(1)
        .execute()
    )
    return bool(res.data)


def list_all_chats(limit: int = 50):
    safe_limit = max(1, min(int(limit), 200))
    res = (
        get_supabase()
        .table("aichat")
        .select("*")
        .order("created_at", desc=True)
        .limit(safe_limit)
        .execute()
    )
    return res.data or []
