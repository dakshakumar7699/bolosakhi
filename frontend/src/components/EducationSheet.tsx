import { useEffect, useState } from "react";
import { api } from "../api/client";
import type { Lang, Topic } from "../api/types";
import type { Strings } from "../i18n/strings";
import { BulletList, ErrorBox, Sheet, Spinner } from "./ui";

export function EducationSheet({
  open, onClose, t, lang, onListen,
}: { open: boolean; onClose: () => void; t: Strings; lang: Lang; onListen: (text: string) => void }) {
  const [topics, setTopics] = useState<Topic[] | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [selected, setSelected] = useState<string | null>(null);

  const load = () => {
    setError(null);
    api.topics(lang).then(setTopics).catch((e) => setError((e as Error).message));
  };
  useEffect(() => {
    if (open) load();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [open, lang]);

  const topic = topics?.find((x) => x.id === selected);
  const speakTopic = (x: Topic) =>
    onListen([x.title, x.summary, t.warningSigns, ...x.warning_signs, t.whenToSeek, x.when_to_seek_care].join(". "));

  return (
    <Sheet open={open} onClose={() => { setSelected(null); onClose(); }} title={topic ? topic.title : t.educationTitle} closeLabel={t.close}>
      {error && <ErrorBox message={error} onRetry={load} retryLabel={t.retry} />}
      {!topics && !error && <Spinner label="…" />}

      {topics && !topic && (
        <div className="grid grid-cols-2 gap-3">
          {topics.map((x) => (
            <button
              key={x.id}
              onClick={() => setSelected(x.id)}
              className={`card flex flex-col items-start gap-2 p-4 text-left transition hover:-translate-y-0.5 ${x.id === "emergency" ? "border-red-200 bg-red-50" : ""}`}
            >
              <span className="text-3xl" aria-hidden>{x.icon}</span>
              <span className="font-bold text-forest-800">{x.title}</span>
              <span className="line-clamp-2 text-sm text-slate-500">{x.summary}</span>
            </button>
          ))}
        </div>
      )}

      {topic && (
        <article className="space-y-5">
          <div className="flex items-center justify-between">
            <button className="btn-ghost !px-2" onClick={() => setSelected(null)}>← {t.back}</button>
            <button className="btn-soft" onClick={() => speakTopic(topic)}>🔊 {t.listen}</button>
          </div>
          {/* Sections with no content are hidden rather than shown as empty headings. */}
          {topic.summary && <p className="text-lg">{topic.summary}</p>}
          {topic.symptoms.length > 0 && (
            <section>
              <h3 className="mb-2 font-bold text-forest-800">{t.symptoms}</h3>
              <BulletList items={topic.symptoms} />
            </section>
          )}
          {topic.warning_signs.length > 0 && (
            <section className="rounded-2xl border border-red-200 bg-red-50 p-4">
              <h3 className="mb-2 font-bold text-red-700">🚨 {t.warningSigns}</h3>
              <BulletList items={topic.warning_signs} tone="red" />
            </section>
          )}
          {topic.prevention.length > 0 && (
            <section>
              <h3 className="mb-2 font-bold text-forest-800">{t.prevention}</h3>
              <BulletList items={topic.prevention} tone="lavender" />
            </section>
          )}
          {topic.when_to_seek_care && (
            <section className="rounded-2xl bg-teal-50 p-4">
              <h3 className="mb-1 font-bold text-forest-800">{t.whenToSeek}</h3>
              <p>{topic.when_to_seek_care}</p>
            </section>
          )}
        </article>
      )}
    </Sheet>
  );
}
