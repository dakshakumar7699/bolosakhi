import { useState } from "react";
import { api } from "../api/client";
import type { Lang, PrescriptionResult } from "../api/types";
import type { Strings } from "../i18n/strings";
import { BulletList, ErrorBox, FileDrop, RichText, Sheet, Spinner } from "./ui";

const KIND_STYLE: Record<string, string> = {
  medicine: "bg-teal-100 text-teal-800",
  abbreviation: "bg-lavender-100 text-lavender-700",
  instruction: "bg-amber-100 text-amber-800",
  term: "bg-slate-100 text-slate-700",
};

export function PrescriptionSheet({
  open, onClose, t, lang, onListen,
}: { open: boolean; onClose: () => void; t: Strings; lang: Lang; onListen: (text: string) => void }) {
  const [file, setFile] = useState<File | null>(null);
  const [text, setText] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<PrescriptionResult | null>(null);

  const run = async () => {
    setLoading(true);
    setError(null);
    setResult(null);
    try {
      setResult(await api.explainPrescription(lang, file, text));
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <Sheet open={open} onClose={onClose} title={t.prescriptionTitle} closeLabel={t.close}>
      <div className="space-y-4">
        <FileDrop label={t.uploadFile} buttonLabel={t.chooseFile} accept="image/jpeg,image/png,image/webp,application/pdf" file={file} onFile={setFile} />
        <label className="block">
          <span className="mb-1 block text-sm font-medium text-slate-600">{t.orTypeText}</span>
          <textarea
            className="input min-h-[96px]"
            value={text}
            maxLength={20000}
            onChange={(e) => setText(e.target.value)}
            placeholder="Tab Paracetamol 650 mg 1-0-1 PC x 5 days"
          />
        </label>
        <button className="btn-primary w-full" disabled={loading || (!file && !text.trim())} onClick={run}>
          {t.explain}
        </button>

        {loading && <Spinner label={t.explaining} />}
        {error && <ErrorBox message={error} onRetry={run} retryLabel={t.retry} />}

        {result && (
          <div className="space-y-5 pt-2">
            {result.warnings.length > 0 && (
              <div className="rounded-2xl border border-amber-200 bg-amber-50 p-4">
                <h3 className="mb-2 font-bold text-amber-900">⚠️ {t.importantNotes}</h3>
                <BulletList items={result.warnings} tone="red" />
              </div>
            )}

            {result.explanation.trim() && (
              <div className="rounded-2xl bg-teal-50/60 p-4">
                <div className="mb-2 flex items-center justify-between">
                  <h3 className="font-bold text-forest-800">{t.explanation}</h3>
                  <button className="text-sm font-semibold text-teal-700" onClick={() => onListen(result.explanation)}>🔊 {t.listen}</button>
                </div>
                <RichText text={result.explanation} />
              </div>
            )}

            {result.findings.length > 0 && (
              <div>
                <h3 className="mb-2 font-bold text-forest-800">{t.whatWeFound}</h3>
                <ul className="space-y-2">
                  {result.findings.map((f) => (
                    <li key={f.term} className="rounded-2xl border border-slate-100 p-3">
                      <span className={`chip mb-1 ${KIND_STYLE[f.kind]}`}>{f.term}</span>
                      <p>{f.explanation}</p>
                    </li>
                  ))}
                </ul>
              </div>
            )}

            {result.unclear_lines.length > 0 && (
              <div>
                <h3 className="mb-2 font-bold text-red-700">{t.unclearLines}</h3>
                <BulletList items={result.unclear_lines} tone="red" />
              </div>
            )}

            <details className="rounded-2xl border border-slate-100 p-3">
              <summary className="cursor-pointer font-medium text-slate-600">
                {t.extractedText} <span className="text-xs">({result.extraction_method})</span>
              </summary>
              <pre className="mt-2 whitespace-pre-wrap font-sans text-sm text-slate-700">{result.extracted_text || t.noText}</pre>
            </details>
          </div>
        )}
      </div>
    </Sheet>
  );
}
