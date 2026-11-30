import type { Health, Lang, Language } from "../api/types";
import type { Strings } from "../i18n/strings";

function greetingFor(t: Strings): string {
  const h = new Date().getHours();
  if (h < 12) return t.greetingMorning;
  if (h < 17) return t.greetingAfternoon;
  return t.greetingEvening;
}

const FALLBACK_LANGS: Language[] = [
  { code: "kn", name: "Kannada", native_name: "ಕನ್ನಡ", speech_code: "kn-IN", greeting: "ನಮಸ್ಕಾರ" },
  { code: "en", name: "English", native_name: "English", speech_code: "en-IN", greeting: "Hello" },
  { code: "hi", name: "Hindi", native_name: "हिन्दी", speech_code: "hi-IN", greeting: "नमस्ते" },
];

export function Header({
  t, lang, languages, onLang, health,
}: { t: Strings; lang: Lang; languages: Language[]; onLang: (l: Lang) => void; health: Health | null }) {
  const langs = languages.length ? languages : FALLBACK_LANGS;
  const live = health?.ai.active === "anthropic";
  return (
    <header className="relative overflow-hidden bg-gradient-to-br from-teal-600 via-teal-700 to-forest-800 px-5 pb-20 pt-6 text-white">
      <div className="pointer-events-none absolute -right-16 -top-16 h-56 w-56 rounded-full bg-lavender-300/30 blur-2xl" />
      <div className="relative mx-auto max-w-3xl">
        <div className="flex items-center justify-between gap-3">
          <div className="flex items-center gap-3">
            <img src="/logo.svg" alt="" className="h-12 w-12 rounded-2xl shadow-lg ring-2 ring-white/30" />
            <div>
              <h1 className="text-2xl font-extrabold leading-tight tracking-tight">
                BoloSakhi <span className="font-semibold text-teal-100">ಬೋಲೋಸಖಿ</span>
              </h1>
              <p className="text-sm text-teal-100">{t.tagline}</p>
            </div>
          </div>
          {health && (
            <span
              className={`chip hidden sm:inline-flex ${live ? "bg-lavender-100 text-lavender-700" : "bg-white/15 text-white"}`}
              title={health.ai.warning ?? undefined}
            >
              {live ? `● ${t.liveMode}` : `○ ${t.demoMode}`}
            </span>
          )}
        </div>

        <p className="mt-6 text-3xl font-bold">
          {greetingFor(t)} <span aria-hidden>🙏</span>
        </p>
        <p className="mt-1 text-lg text-teal-50">{t.howCanIHelp}</p>

        <div className="mt-5" role="radiogroup" aria-label={t.language}>
          <p className="mb-2 text-sm font-medium text-teal-100">{t.language}</p>
          <div className="inline-flex rounded-2xl bg-white/15 p-1 backdrop-blur">
            {langs.map((l) => (
              <button
                key={l.code}
                role="radio"
                aria-checked={lang === l.code}
                onClick={() => onLang(l.code)}
                className={`min-w-[88px] rounded-xl px-4 py-2.5 text-lg font-semibold transition ${
                  lang === l.code ? "bg-white text-teal-800 shadow" : "text-white hover:bg-white/10"
                }`}
              >
                {l.native_name}
              </button>
            ))}
          </div>
        </div>
        {health?.ai.warning && (
          <p className="mt-3 rounded-xl bg-amber-100/95 px-3 py-2 text-sm text-amber-900">⚙️ {health.ai.warning}</p>
        )}
      </div>
    </header>
  );
}
