import type { Strings } from "../i18n/strings";

export type VoiceState = "idle" | "listening" | "thinking" | "speaking";

export function VoiceAssistant({
  t, state, interim, notice, onMic, onStopSpeaking,
}: {
  t: Strings;
  state: VoiceState;
  interim: string;
  notice: string | null;
  onMic: () => void;
  onStopSpeaking: () => void;
}) {
  const label = {
    idle: t.tapToSpeak,
    listening: t.listening,
    thinking: t.thinking,
    speaking: t.speaking,
  }[state];

  return (
    <section className="card relative -mt-14 flex flex-col items-center px-5 py-7 text-center" aria-live="polite">
      <div className="relative flex h-40 w-40 items-center justify-center">
        {state === "listening" && (
          <>
            <span className="absolute inset-4 animate-ripple rounded-full bg-teal-400" />
            <span className="absolute inset-4 animate-ripple rounded-full bg-teal-300 [animation-delay:0.8s]" />
          </>
        )}
        {state === "speaking" && <span className="absolute inset-2 animate-pulse rounded-full bg-lavender-200" />}
        <button
          onClick={state === "speaking" ? onStopSpeaking : onMic}
          disabled={state === "thinking"}
          aria-label={state === "listening" ? t.stopListening : state === "speaking" ? t.stopSpeaking : t.tapToSpeak}
          className={`relative z-10 flex h-32 w-32 items-center justify-center rounded-full text-white shadow-xl transition active:scale-95 ${
            state === "listening"
              ? "bg-red-500"
              : state === "speaking"
                ? "bg-lavender-500"
                : "bg-gradient-to-br from-teal-500 to-forest-700 hover:shadow-glow"
          }`}
        >
          {state === "thinking" ? (
            <span className="h-12 w-12 animate-spin rounded-full border-4 border-white/40 border-t-white" />
          ) : state === "speaking" ? (
            <span className="flex h-12 items-center gap-1.5" aria-hidden>
              {[0, 0.15, 0.3, 0.45, 0.6].map((d) => (
                <span key={d} className="h-full w-2 origin-center animate-bar rounded-full bg-white" style={{ animationDelay: `${d}s` }} />
              ))}
            </span>
          ) : state === "listening" ? (
            <span className="h-10 w-10 rounded-lg bg-white" aria-hidden />
          ) : (
            <svg viewBox="0 0 24 24" className="h-14 w-14" fill="currentColor" aria-hidden>
              <path d="M12 15a3.5 3.5 0 0 0 3.5-3.5v-6a3.5 3.5 0 1 0-7 0v6A3.5 3.5 0 0 0 12 15Z" />
              <path d="M18.5 11.5a.9.9 0 1 0-1.8 0 4.7 4.7 0 0 1-9.4 0 .9.9 0 1 0-1.8 0 6.5 6.5 0 0 0 5.6 6.43V20.5H8.8a.9.9 0 1 0 0 1.8h6.4a.9.9 0 1 0 0-1.8h-2.3v-2.57a6.5 6.5 0 0 0 5.6-6.43Z" />
            </svg>
          )}
        </button>
      </div>

      <p className="mt-3 text-xl font-bold text-forest-800">{label}</p>
      {interim && <p className="mt-2 max-w-md text-lg italic text-slate-600">“{interim}”</p>}
      {state === "speaking" && (
        <button className="btn-soft mt-3" onClick={onStopSpeaking}>■ {t.stopSpeaking}</button>
      )}
      {notice && <p className="mt-3 max-w-md rounded-xl bg-lavender-50 px-3 py-2 text-sm text-lavender-700">{notice}</p>}
    </section>
  );
}
