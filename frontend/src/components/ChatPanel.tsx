import { useEffect, useRef, useState, type FormEvent } from "react";
import type { ChatMessage } from "../api/types";
import type { Strings } from "../i18n/strings";
import { ErrorBox, RichText, Spinner } from "./ui";

export function ChatPanel({
  t, messages, sending, error, onSend, onClear, onListen, onMic, listening, voiceSupported,
}: {
  t: Strings;
  messages: ChatMessage[];
  sending: boolean;
  error: string | null;
  onSend: (text: string) => void;
  onClear: () => void;
  onListen: (text: string) => void;
  onMic: () => void;
  listening: boolean;
  voiceSupported: boolean;
}) {
  const [draft, setDraft] = useState("");
  const listRef = useRef<HTMLDivElement>(null);

  // Scroll only the message list, never the page: scrollIntoView moved the whole
  // window on load, hiding the header and the mic button.
  useEffect(() => {
    const el = listRef.current;
    if (el) el.scrollTo({ top: el.scrollHeight, behavior: "smooth" });
  }, [messages.length, sending]);

  const submit = (e?: FormEvent) => {
    e?.preventDefault();
    const text = draft.trim();
    if (!text || sending) return;
    onSend(text);
    setDraft("");
  };

  return (
    <section id="chat" className="card overflow-hidden">
      <div className="flex items-center justify-between border-b border-slate-100 px-5 py-4">
        <h2 className="flex items-center gap-2 text-xl font-bold text-forest-800">
          <span aria-hidden>💬</span> {t.askTitle}
        </h2>
        <button
          className="btn-ghost !py-2 text-sm"
          disabled={!messages.length || sending}
          onClick={() => window.confirm(t.clearConfirm) && onClear()}
        >
          🗑 {t.clear}
        </button>
      </div>

      <div ref={listRef} className="max-h-[440px] min-h-[160px] space-y-4 overflow-y-auto bg-gradient-to-b from-white to-teal-50/40 px-4 py-5" aria-live="polite">
        {!messages.length && !sending && (
          <div>
            <p className="mb-3 text-slate-500">{t.emptyChat}</p>
            <div className="flex flex-wrap gap-2">
              {t.suggestions.map((s) => (
                <button key={s} className="chip bg-lavender-50 py-2 text-left text-base text-lavender-700 hover:bg-lavender-100" onClick={() => onSend(s)}>
                  {s}
                </button>
              ))}
            </div>
          </div>
        )}
        {messages.map((m) =>
          m.role === "user" ? (
            <div key={m.id} className="flex justify-end">
              <p className="max-w-[85%] rounded-3xl rounded-br-lg bg-teal-600 px-4 py-3 text-white">{m.content}</p>
            </div>
          ) : (
            <div key={m.id} className="flex gap-2">
              <img src="/logo.svg" alt="" className="mt-1 h-8 w-8 flex-none rounded-xl" />
              <div
                className={`max-w-[85%] rounded-3xl rounded-tl-lg px-4 py-3 ${
                  m.is_emergency ? "border-2 border-red-300 bg-red-50 text-red-900" : "border border-slate-100 bg-white"
                }`}
              >
                {m.is_emergency && (
                  <p className="mb-1 flex items-center gap-2 font-bold text-red-700">
                    🚨 {t.emergency} · <a href="tel:112" className="underline">112</a> / <a href="tel:108" className="underline">108</a>
                  </p>
                )}
                <RichText text={m.content} />
                <button className="mt-2 text-sm font-semibold text-teal-700 hover:underline" onClick={() => onListen(m.content)}>
                  🔊 {t.listen}
                </button>
              </div>
            </div>
          ),
        )}
        {sending && <Spinner label={t.thinking} />}
        {error && <ErrorBox message={`${t.errorPrefix} ${error}`} />}
      </div>

      <form onSubmit={submit} className="flex items-center gap-2 border-t border-slate-100 p-3">
        {voiceSupported && (
          <button
            type="button"
            onClick={onMic}
            className={`btn h-12 w-12 flex-none !p-0 ${listening ? "bg-red-500 text-white" : "bg-teal-50 text-teal-700"}`}
            aria-label={listening ? t.stopListening : t.tapToSpeak}
          >
            🎤
          </button>
        )}
        <input
          className="input"
          value={draft}
          maxLength={2000}
          onChange={(e) => setDraft(e.target.value)}
          placeholder={t.askPlaceholder}
          aria-label={t.askPlaceholder}
        />
        <button type="submit" className="btn-primary h-12 flex-none" disabled={!draft.trim() || sending}>
          {t.send}
        </button>
      </form>
    </section>
  );
}
