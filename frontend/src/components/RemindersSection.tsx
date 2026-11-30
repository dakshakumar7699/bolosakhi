import { useCallback, useEffect, useRef, useState, type FormEvent } from "react";
import { api } from "../api/client";
import type { Reminder } from "../api/types";
import type { Strings } from "../i18n/strings";
import { ErrorBox } from "./ui";

const todayISO = () => new Date().toLocaleDateString("en-CA"); // YYYY-MM-DD in local time
const nowHM = () => new Date().toTimeString().slice(0, 5);

export function RemindersSection({
  t, sessionId, onDue,
}: { t: Strings; sessionId: string; onDue: (text: string) => void }) {
  const [items, setItems] = useState<Reminder[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [kind, setKind] = useState<"medication" | "followup">("medication");
  const [title, setTitle] = useState("");
  const [note, setNote] = useState("");
  const [time, setTime] = useState("08:00");
  const [date, setDate] = useState(todayISO());
  const [saving, setSaving] = useState(false);
  const fired = useRef<Set<string>>(new Set());
  const [notifPerm, setNotifPerm] = useState<NotificationPermission | "unsupported">(
    typeof Notification === "undefined" ? "unsupported" : Notification.permission,
  );

  const load = useCallback(() => {
    api.reminders(sessionId).then(setItems).catch((e) => setError((e as Error).message));
  }, [sessionId]);
  useEffect(load, [load]);

  // Demo scheduler: checks every 20s while the page is open.
  useEffect(() => {
    const check = () => {
      const hm = nowHM();
      const day = todayISO();
      for (const r of items) {
        if (r.done) continue;
        const due = r.kind === "medication" ? r.time_of_day === hm : r.date === day && (!r.time_of_day || r.time_of_day === hm);
        const key = `${r.id}-${day}-${r.kind === "medication" ? hm : "d"}`;
        if (due && !fired.current.has(key)) {
          fired.current.add(key);
          const msg = `${t.reminderDue}: ${r.title}${r.note ? " — " + r.note : ""}`;
          onDue(msg);
          if (notifPerm === "granted") new Notification("BoloSakhi", { body: msg, icon: "/logo.svg" });
        }
      }
    };
    check();
    const id = window.setInterval(check, 20000);
    return () => window.clearInterval(id);
  }, [items, notifPerm, onDue, t.reminderDue]);

  const add = async (e: FormEvent) => {
    e.preventDefault();
    if (!title.trim()) return;
    setSaving(true);
    setError(null);
    try {
      await api.addReminder({
        session_id: sessionId, kind, title: title.trim(), note: note.trim(),
        time_of_day: kind === "medication" ? time : time || null,
        date: kind === "followup" ? date : null,
      });
      setTitle("");
      setNote("");
      load();
    } catch (err) {
      setError((err as Error).message);
    } finally {
      setSaving(false);
    }
  };

  const toggle = async (r: Reminder) => {
    try {
      await api.toggleReminder(sessionId, r.id, !r.done);
      load();
    } catch (e) {
      setError((e as Error).message);
    }
  };
  const remove = async (r: Reminder) => {
    try {
      await api.deleteReminder(sessionId, r.id);
      load();
    } catch (e) {
      setError((e as Error).message);
    }
  };

  return (
    <section className="card p-5" id="reminders">
      <div className="mb-1 flex flex-wrap items-center justify-between gap-2">
        <h2 className="flex items-center gap-2 text-xl font-bold text-forest-800"><span aria-hidden>⏰</span> {t.remindersTitle}</h2>
        {notifPerm === "default" && (
          <button className="btn-soft !py-2 text-sm" onClick={() => Notification.requestPermission().then(setNotifPerm)}>
            🔔 {t.enableNotifications}
          </button>
        )}
      </div>
      <p className="mb-4 text-sm text-lavender-700">{t.demoBadge}</p>

      {error && <div className="mb-3"><ErrorBox message={error} /></div>}

      {items.length === 0 ? (
        <p className="mb-4 rounded-2xl bg-slate-50 p-4 text-slate-500">{t.noReminders}</p>
      ) : (
        <ul className="mb-4 space-y-2">
          {items.map((r) => (
            <li key={r.id} className={`flex items-center gap-3 rounded-2xl border p-3 ${r.done ? "border-slate-100 bg-slate-50" : "border-teal-100"}`}>
              <input type="checkbox" className="h-6 w-6 accent-teal-600" checked={r.done} onChange={() => toggle(r)} aria-label={t.done} />
              <span className="text-2xl" aria-hidden>{r.kind === "medication" ? "💊" : "🩺"}</span>
              <div className="flex-1">
                <p className={`font-semibold ${r.done ? "text-slate-400 line-through" : ""}`}>{r.title}</p>
                <p className="text-sm text-slate-500">
                  {r.kind === "medication" ? `${t.medication} · ${r.time_of_day}` : `${t.followup} · ${r.date}${r.time_of_day ? " " + r.time_of_day : ""}`}
                  {r.note && ` · ${r.note}`}
                </p>
              </div>
              <button className="btn-ghost h-10 w-10 !p-0 text-red-500" onClick={() => remove(r)} aria-label={t.remove}>✕</button>
            </li>
          ))}
        </ul>
      )}

      <form onSubmit={add} className="space-y-3 rounded-2xl bg-teal-50/50 p-3">
        <div className="grid grid-cols-2 gap-2" role="radiogroup">
          {(["medication", "followup"] as const).map((k) => (
            <button
              type="button"
              key={k}
              role="radio"
              aria-checked={kind === k}
              onClick={() => setKind(k)}
              className={`btn !py-2 ${kind === k ? "bg-teal-600 text-white" : "bg-white text-teal-800"}`}
            >
              {k === "medication" ? `💊 ${t.medication}` : `🩺 ${t.followup}`}
            </button>
          ))}
        </div>
        <input className="input" required maxLength={120} placeholder={t.reminderTitle} value={title} onChange={(e) => setTitle(e.target.value)} />
        <input className="input" maxLength={300} placeholder={t.note} value={note} onChange={(e) => setNote(e.target.value)} />
        <div className="grid grid-cols-2 gap-2">
          {kind === "followup" && (
            <label className="text-sm text-slate-600">
              {t.date}
              <input type="date" className="input mt-1" required value={date} min={todayISO()} onChange={(e) => setDate(e.target.value)} />
            </label>
          )}
          <label className="text-sm text-slate-600">
            {t.time}
            <input type="time" className="input mt-1" required={kind === "medication"} value={time} onChange={(e) => setTime(e.target.value)} />
          </label>
        </div>
        <button className="btn-primary w-full" disabled={saving || !title.trim()}>+ {t.addReminder}</button>
      </form>
    </section>
  );
}
