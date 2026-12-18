from fastapi import FastAPI, Header, HTTPException, Query
from pydantic import BaseModel, Field

from src.app.llm_api import ask_llm
from src.db.aichat import create_chat, list_all_chats, list_chat, verify_admin

app = FastAPI(title="AI Chat API")


@app.get("/api/admin/chats")
def get_admin_all_chats(
    limit: int = Query(default=50, ge=1, le=200),
    x_admin_id: str | None = Header(default=None),
    x_admin_key: str | None = Header(default=None),
):
    if not verify_admin(x_admin_id or "", x_admin_key or ""):
        raise HTTPException(status_code=401, detail="관리자 인증에 실패했습니다.")

    try:
        items = list_all_chats(limit=limit)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    return {"count": len(items), "items": items}


class ChatModel(BaseModel):
    user_id: str = Field(..., min_length=1, max_length=100)
    question: str = Field(..., min_length=1, max_length=4000)


def build_prompt(question: str) -> str:
    return f"다음 질문에 명확하고 정확하게 답변하세요.\n\n질문: {question}"


@app.post("/api/chat")
def run_chat(payload: ChatModel) -> dict:
    prompt = build_prompt(payload.question)
    try:
        result = ask_llm(prompt, provider="openai")
        answer = result["answer"]
        model = result["model"]
        saved = create_chat(
            user_id=payload.user_id,
            question=payload.question,
            answer=answer,
            model=model,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    return {
        "user_id": payload.user_id,
        "question": payload.question,
        "answer": answer,
        "model": model,
        "saved": saved,
    }


@app.get("/api/chat/{user_id}")
def get_chats(user_id: str, limit: int = Query(default=20, ge=1, le=100)) -> dict:
    try:
        items = list_chat(user_id=user_id, limit=limit)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    return {
        "user_id": user_id,
        "count": len(items),
        "items": items,
    }


@app.get("/api/chat")
def get_all_chats(limit: int = Query(default=50, ge=1, le=200)) -> dict:
    try:
        items = list_all_chats(limit=limit)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    return {"count": len(items), "items": items}
