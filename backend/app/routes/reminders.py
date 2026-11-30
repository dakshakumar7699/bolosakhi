from __future__ import annotations

from fastapi import APIRouter, HTTPException, Query

from ..database import get_conn
from ..models.schemas import ReminderIn, ReminderOut, ReminderPatch

router = APIRouter(prefix="/api/reminders", tags=["reminders"])
SESSION_Q = dict(min_length=8, max_length=64, pattern=r"^[A-Za-z0-9_-]+$")


def _out(r) -> ReminderOut:
    return ReminderOut(
        id=r["id"], kind=r["kind"], title=r["title"], note=r["note"], time_of_day=r["time_of_day"],
        date=r["date"], done=bool(r["done"]), created_at=r["created_at"],
    )


@router.get("", response_model=list[ReminderOut])
def list_reminders(session_id: str = Query(**SESSION_Q)):
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT * FROM reminders WHERE session_id=? ORDER BY done, COALESCE(date,''), COALESCE(time_of_day,''), id",
            (session_id,),
        ).fetchall()
    return [_out(r) for r in rows]


@router.post("", response_model=ReminderOut, status_code=201)
def create_reminder(body: ReminderIn):
    if body.kind == "medication" and not body.time_of_day:
        raise HTTPException(422, "A medication reminder needs a time (HH:MM).")
    if body.kind == "followup" and not body.date:
        raise HTTPException(422, "A follow-up reminder needs a date (YYYY-MM-DD).")
    with get_conn() as conn:
        count = conn.execute("SELECT COUNT(*) FROM reminders WHERE session_id=?", (body.session_id,)).fetchone()[0]
        if count >= 50:
            raise HTTPException(429, "Reminder limit reached (50). Delete some first.")
        cur = conn.execute(
            "INSERT INTO reminders(session_id, kind, title, note, time_of_day, date) VALUES (?,?,?,?,?,?)",
            (body.session_id, body.kind, body.title.strip(), body.note.strip(), body.time_of_day, body.date),
        )
        row = conn.execute("SELECT * FROM reminders WHERE id=?", (cur.lastrowid,)).fetchone()
    return _out(row)


@router.patch("/{reminder_id}", response_model=ReminderOut)
def update_reminder(reminder_id: int, body: ReminderPatch, session_id: str = Query(**SESSION_Q)):
    with get_conn() as conn:
        cur = conn.execute(
            "UPDATE reminders SET done=? WHERE id=? AND session_id=?", (int(body.done), reminder_id, session_id)
        )
        if cur.rowcount == 0:
            raise HTTPException(404, "Reminder not found.")
        row = conn.execute("SELECT * FROM reminders WHERE id=?", (reminder_id,)).fetchone()
    return _out(row)


@router.delete("/{reminder_id}", status_code=204)
def delete_reminder(reminder_id: int, session_id: str = Query(**SESSION_Q)):
    with get_conn() as conn:
        cur = conn.execute("DELETE FROM reminders WHERE id=? AND session_id=?", (reminder_id, session_id))
    if cur.rowcount == 0:
        raise HTTPException(404, "Reminder not found.")
