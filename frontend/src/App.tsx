import { useCallback, useEffect, useState } from "react";
import { api } from "./api/client";
import type { ChatMessage, Health, Lang, Language } from "./api/types";
import { isLang } from "./api/validate";
import { ChatPanel } from "./components/ChatPanel";
import { ErrorBoundary } from "./components/ErrorBoundary";
import { EducationSheet } from "./components/EducationSheet";
import { Header } from "./components/Header";
import { PrescriptionSheet } from "./components/PrescriptionSheet";
import { RemindersSection } from "./components/RemindersSection";
import { ReportSheet } from "./components/ReportSheet";
import { VisitSheet } from "./components/VisitSheet";
import { VoiceAssistant, type VoiceState } from "./components/VoiceAssistant";
import { usePersistentState, useSessionId } from "./hooks/usePersistentState";
import { useSpeechRecognition } from "./hooks/useSpeechRecognition";
import { useSpeechSynthesis } from "./hooks/useSpeechSynthesis";
import { STRINGS } from "./i18n/strings";

const SPEECH_CODES: Record<Lang, string> = { kn: "kn-IN", en: "en-IN", hi: "hi-IN" };
type SheetName = "prescription" | "report" | "education" | "visit" | null;

export default function App() {
  const sessionId = useSessionId();
  const [lang, setLang] = usePersistentState<Lang>("bolosakhi.lang", "kn", isLang);
  const t = STRINGS[lang];
  const speechCode = SPEECH_CODES[lang];

  const [languages, setLanguages] = useState<Language[]>([]);
  const [health, setHealth] = useState<Health | null>(null);
  const [serverDown, setServerDown] = useState(false);
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [sending, setSending] = useState(false);
  const [chatError, setChatError] = useState<string | null>(null);
  const [notice, setNotice] = useState<string | null>(null);
  const [toast, setToast] = useState<string | null>(null);
  const [sheet, setSheet] = useState<SheetName>(null);

  const stt = useSpeechRecognition();
  const tts = useSpeechSynthesis();

  useEffect(() => {
    document.documentElement.lang = lang;
  }, [lang]);

  useEffect(() => {
    // Each call is validated in the API client; on failure we keep the safe
    // initial values ([] / null) and tell the user the server is unreachable.
    api.languages().then(setLanguages).catch(() => undefined);
    api.health()
      .then((h) => { setHealth(h); setServerDown(false); })
      .catch(() => setServerDown(true));
    api.history(sessionId).then(setMessages).catch(() => undefined);
  }, [sessionId]);

  // Map speech-recognition errors to friendly messages.
  useEffect(() => {
    if (!stt.error) return;
    setNotice(
      { unsupported: t.voiceUnsupported, denied: t.voiceDenied, "no-match": t.voiceNoMatch, other: t.voiceNoMatch }[stt.error],
    );
  }, [stt.error, t]);

  const { supported: ttsSupported, speak: ttsSpeak } = tts;
  const speak = useCallback(
    (text: string) => {
      if (!ttsSupported || !ttsSpeak(text, speechCode)) setNotice(t.noVoiceForLang);
    },
    [ttsSupported, ttsSpeak, speechCode, t.noVoiceForLang],
  );

  const send = useCallback(
    async (text: string, speakReply = false) => {
      setChatError(null);
      setNotice(null);
      const tempId = -Date.now();
      const optimistic: ChatMessage = {
        id: tempId, role: "user", content: text, language: lang, is_emergency: false, created_at: new Date().toISOString(),
      };
      setMessages((m) => [...m, optimistic]);
      setSending(true);
      try {
        const res = await api.sendChat(sessionId, text, lang);
        setMessages((m) => [...m, res.reply]);
        if (speakReply || res.is_emergency) speak(res.reply.content);
      } catch (e) {
        setMessages((m) => m.filter((x) => x.id !== tempId));
        setChatError((e as Error).message);
      } finally {
        setSending(false);
      }
    },
    [lang, sessionId, speak],
  );

  const onMic = () => {
    tts.stop();
    if (!stt.supported) {
      setNotice(t.voiceUnsupported);
      return;
    }
    if (stt.listening) {
      stt.stop();
      return;
    }
    setNotice(null);
    stt.start(speechCode, (text) => {
      document.getElementById("chat")?.scrollIntoView({ behavior: "smooth" });
      void send(text, true);
    });
  };

  const changeLang = (l: Lang) => {
    tts.stop();
    stt.stop();
    setNotice(null);
    setLang(l);
  };

  const clearChat = async () => {
    try {
      await api.clearHistory(sessionId);
      setMessages([]);
      setChatError(null);
    } catch (e) {
      setChatError((e as Error).message);
    }
  };

  const onReminderDue = useCallback(
    (msg: string) => {
      setToast(msg);
      speak(msg);
    },
    [speak],
  );

  const voiceState: VoiceState = stt.listening ? "listening" : sending ? "thinking" : tts.speaking ? "speaking" : "idle";

  const cards: { id: Exclude<SheetName, null>; icon: string; title: string; desc: string; tone: string }[] = [
    { id: "prescription", icon: "💊", title: t.prescriptionTitle, desc: t.prescriptionDesc, tone: "from-teal-50 to-white" },
    { id: "report", icon: "🧪", title: t.reportTitle, desc: t.reportDesc, tone: "from-lavender-50 to-white" },
    { id: "education", icon: "📚", title: t.educationTitle, desc: t.educationDesc, tone: "from-emerald-50 to-white" },
    { id: "visit", icon: "🩺", title: t.visitTitle, desc: t.visitDesc, tone: "from-lavender-50 to-white" },
  ];

  return (
    <div className="min-h-screen bg-white pb-10">
      <ErrorBoundary message={t.sectionError} retryLabel={t.retry} resetKey={lang}>
        <Header t={t} lang={lang} languages={languages} onLang={changeLang} health={health} />
      </ErrorBoundary>

      <main className="mx-auto max-w-3xl space-y-6 px-4">
        {serverDown && (
          <p role="alert" className="relative z-10 -mt-10 rounded-2xl border border-amber-200 bg-amber-50 p-4 text-amber-900 shadow-card">
            ⚠️ {t.serverUnavailable}
          </p>
        )}
        <ErrorBoundary message={t.sectionError} retryLabel={t.retry} resetKey={lang}>
        <VoiceAssistant
          t={t}
          state={voiceState}
          interim={stt.interim}
          notice={notice}
          onMic={onMic}
          onStopSpeaking={tts.stop}
        />
        </ErrorBoundary>

        <ErrorBoundary message={t.sectionError} retryLabel={t.retry} resetKey={lang}>

        <ChatPanel
          t={t}
          messages={messages}
          sending={sending}
          error={chatError}
          onSend={(text) => void send(text)}
          onClear={clearChat}
          onListen={speak}
          onMic={onMic}
          listening={stt.listening}
          voiceSupported={stt.supported}
        />
        </ErrorBoundary>

        <section className="grid grid-cols-1 gap-4 sm:grid-cols-2" aria-label="features">
          {cards.map((c) => (
            <button
              key={c.id}
              onClick={() => setSheet(c.id)}
              className={`card group flex items-center gap-4 bg-gradient-to-br ${c.tone} p-5 text-left transition hover:-translate-y-0.5 hover:shadow-lg`}
            >
              <span className="flex h-14 w-14 flex-none items-center justify-center rounded-2xl bg-white text-3xl shadow-card" aria-hidden>
                {c.icon}
              </span>
              <span className="flex-1">
                <span className="block text-lg font-bold text-forest-800">{c.title}</span>
                <span className="block text-sm text-slate-500">{c.desc}</span>
              </span>
              <span className="text-2xl text-teal-500 transition group-hover:translate-x-1" aria-hidden>›</span>
            </button>
          ))}
        </section>

        <ErrorBoundary message={t.sectionError} retryLabel={t.retry} resetKey={lang}>
          <RemindersSection t={t} sessionId={sessionId} onDue={onReminderDue} />
        </ErrorBoundary>

        <footer className="space-y-3 rounded-3xl bg-forest-800 p-5 text-teal-50">
          <p className="flex flex-wrap items-center gap-3 text-lg font-bold">
            🚨 {t.emergency}:
            <a href="tel:112" className="rounded-xl bg-red-500 px-3 py-1 text-white">112</a>
            <a href="tel:108" className="rounded-xl bg-red-500 px-3 py-1 text-white">108</a>
            <a href="tel:104" className="rounded-xl bg-white/15 px-3 py-1 text-white">104</a>
          </p>
          <p className="text-sm">{t.disclaimer}</p>
        </footer>
      </main>

      {toast && (
        <div className="fixed inset-x-4 top-4 z-50 mx-auto flex max-w-md items-center gap-3 rounded-2xl bg-lavender-700 p-4 text-white shadow-2xl" role="alert">
          <span className="text-2xl" aria-hidden>⏰</span>
          <p className="flex-1 font-semibold">{toast}</p>
          <button className="rounded-xl bg-white/20 px-3 py-1" onClick={() => { setToast(null); tts.stop(); }}>{t.done}</button>
        </div>
      )}

      {/* resetKey includes the open sheet, so closing and reopening a failed sheet retries it. */}
      <ErrorBoundary message={t.sectionError} retryLabel={t.retry} resetKey={`${lang}-${sheet}`}>
        <PrescriptionSheet open={sheet === "prescription"} onClose={() => setSheet(null)} t={t} lang={lang} onListen={speak} />
        <ReportSheet open={sheet === "report"} onClose={() => setSheet(null)} t={t} lang={lang} onListen={speak} />
        <EducationSheet open={sheet === "education"} onClose={() => setSheet(null)} t={t} lang={lang} onListen={speak} />
        <VisitSheet open={sheet === "visit"} onClose={() => setSheet(null)} t={t} lang={lang} onAsk={(q) => void send(q)} />
      </ErrorBoundary>
    </div>
  );
}
