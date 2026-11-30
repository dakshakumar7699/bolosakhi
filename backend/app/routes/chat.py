from __future__ import annotations

from fastapi import APIRouter, Depends, Query

from ..database import get_conn
from ..models.schemas import ChatMessageOut, ChatRequest, ChatResponse
from ..services.ai import get_provider
from ..services.ai import safety
from ..services.rate_limit import rate_limited
from .errors import ai_errors

router = APIRouter(prefix="/api/chat", tags=["chat"])


def _row_to_out(row) -> ChatMessageOut:
    return ChatMessageOut(
        id=row["id"], role=row["role"], content=row["content"], language=row["language"],
        is_emergency=bool(row["is_emergency"]), created_at=row["created_at"],
    )


@router.post("", response_model=ChatResponse, dependencies=[Depends(rate_limited)])
def send_message(req: ChatRequest) -> ChatResponse:
    provider = get_provider()
    emergency = safety.is_emergency(req.message)

    # Deterministic safety layer runs first, independent of the AI provider.
    if emergency:
        reply, source = safety.EMERGENCY_MESSAGES[req.language], "safety"
    elif safety.asks_medication_change(req.message):
        reply, source = safety.MED_CHANGE_MESSAGES[req.language], "safety"
    elif safety.asks_for_prescription(req.message):
        reply, source = safety.NO_PRESCRIBE_MESSAGES[req.language], "safety"
    else:
        with get_conn() as conn:
            rows = conn.execute(
                "SELECT role, content FROM chat_messages WHERE session_id=? ORDER BY id DESC LIMIT 20",
                (req.session_id,),
            ).fetchall()
        history = [{"role": r["role"], "content": r["content"]} for r in reversed(rows)]
        with ai_errors():
            reply = provider.chat(history, req.message, req.language)
        source = provider.name

    # Persist only after a successful reply so history always alternates.
    with get_conn() as conn:
        conn.execute(
            "INSERT INTO chat_messages(session_id, role, content, language, is_emergency) VALUES (?,?,?,?,?)",
            (req.session_id, "user", req.message, req.language, int(emergency)),
        )
        cur = conn.execute(
            "INSERT INTO chat_messages(session_id, role, content, language, is_emergency) VALUES (?,?,?,?,?)",
            (req.session_id, "assistant", reply, req.language, int(emergency)),
        )
        row = conn.execute("SELECT * FROM chat_messages WHERE id=?", (cur.lastrowid,)).fetchone()
    return ChatResponse(reply=_row_to_out(row), provider=source, is_emergency=emergency)


@router.get("/history", response_model=list[ChatMessageOut])
def history(session_id: str = Query(min_length=8, max_length=64, pattern=r"^[A-Za-z0-9_-]+$")):
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT * FROM chat_messages WHERE session_id=? ORDER BY id ASC LIMIT 200", (session_id,)
        ).fetchall()
    return [_row_to_out(r) for r in rows]


@router.delete("/history")
def clear_history(session_id: str = Query(min_length=8, max_length=64, pattern=r"^[A-Za-z0-9_-]+$")):
    with get_conn() as conn:
        cur = conn.execute("DELETE FROM chat_messages WHERE session_id=?", (session_id,))
    return {"deleted": cur.rowcount}
