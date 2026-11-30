import { useEffect, useState } from "react";
import { api } from "../api/client";
import type { Lang } from "../api/types";
import type { Strings } from "../i18n/strings";
import { ErrorBox, Sheet, Spinner } from "./ui";

type Nav = { appointment_prep: string[]; doctor_questions: string[] };

export function VisitSheet({
  open, onClose, t, lang, onAsk,
}: { open: boolean; onClose: () => void; t: Strings; lang: Lang; onAsk: (q: string) => void }) {
  const [nav, setNav] = useState<Nav | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [checked, setChecked] = useState<Record<number, boolean>>({});

  const load = () => {
    setError(null);
    api.navigation(lang).then(setNav).catch((e) => setError((e as Error).message));
  };
  useEffect(() => {
    if (open) load();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [open, lang]);

  return (
    <Sheet open={open} onClose={onClose} title={t.visitTitle} closeLabel={t.close}>
      {error && <ErrorBox message={error} onRetry={load} retryLabel={t.retry} />}
      {!nav && !error && <Spinner label="…" />}
      {nav && (
        <div className="space-y-6">
          {nav.appointment_prep.length > 0 && (
          <section>
            <h3 className="mb-3 text-lg font-bold text-forest-800">📋 {t.prepTitle}</h3>
            <ul className="space-y-2">
              {nav.appointment_prep.map((item, i) => (
                <li key={i}>
                  <label className="flex cursor-pointer items-start gap-3 rounded-2xl border border-slate-100 p-3 hover:bg-teal-50/50">
                    <input
                      type="checkbox"
                      className="mt-1 h-5 w-5 accent-teal-600"
                      checked={!!checked[i]}
                      onChange={() => setChecked({ ...checked, [i]: !checked[i] })}
                    />
                    <span className={checked[i] ? "text-slate-400 line-through" : ""}>{item}</span>
                  </label>
                </li>
              ))}
            </ul>
          </section>
          )}
          {nav.doctor_questions.length > 0 && (
          <section>
            <h3 className="mb-3 text-lg font-bold text-forest-800">❓ {t.questionsTitle}</h3>
            <ul className="space-y-2">
              {nav.doctor_questions.map((q, i) => (
                <li key={i} className="flex items-center justify-between gap-3 rounded-2xl bg-lavender-50 p-3">
                  <span>{q}</span>
                  <button className="flex-none text-sm font-semibold text-lavender-700 underline" onClick={() => { onAsk(q); onClose(); }}>
                    {t.askInChat}
                  </button>
                </li>
              ))}
            </ul>
          </section>
          )}
        </div>
      )}
    </Sheet>
  );
}
