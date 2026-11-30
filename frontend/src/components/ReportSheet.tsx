import { useState } from "react";
import { api } from "../api/client";
import type { Lang, ReportResult } from "../api/types";
import type { Strings } from "../i18n/strings";
import { BulletList, ErrorBox, FileDrop, RichText, Sheet, Spinner } from "./ui";

interface ManualRow { name: string; value: string; unit: string; ref_low: string; ref_high: string }
const EMPTY_ROW: ManualRow = { name: "", value: "", unit: "", ref_low: "", ref_high: "" };

const SAMPLE = `Hemoglobin 10.2 g/dL 12.0 - 15.5
Total WBC 11500 cells/cumm 4000 - 11000
Platelet Count 2,10,000 /cumm 1,50,000 - 4,50,000
Fasting Blood Sugar 132 mg/dL 70 - 100
HbA1c 6.9 % < 5.7
Serum Creatinine 0.9 mg/dL 0.6 - 1.2`;

const STATUS_STYLE = {
  low: "bg-amber-100 text-amber-800 border-amber-200",
  high: "bg-red-100 text-red-800 border-red-200",
  normal: "bg-teal-100 text-teal-800 border-teal-200",
  no_range: "bg-slate-100 text-slate-600 border-slate-200",
};
const STATUS_ICON = { low: "↓", high: "↑", normal: "✓", no_range: "?" };

const num = (s: string) => (s.trim() === "" ? null : Number(s));

export function ReportSheet({
  open, onClose, t, lang, onListen,
}: { open: boolean; onClose: () => void; t: Strings; lang: Lang; onListen: (text: string) => void }) {
  const [file, setFile] = useState<File | null>(null);
  const [text, setText] = useState("");
  const [rows, setRows] = useState<ManualRow[]>([]);
  const [draft, setDraft] = useState<ManualRow>(EMPTY_ROW);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<ReportResult | null>(null);

  const draftValid = draft.name.trim() !== "" && draft.value.trim() !== "" && !Number.isNaN(Number(draft.value))
    && [draft.ref_low, draft.ref_high].every((v) => v.trim() === "" || !Number.isNaN(Number(v)));

  const run = async () => {
    setLoading(true);
    setError(null);
    setResult(null);
    try {
      if (file) {
        setResult(await api.uploadReport(lang, file));
      } else {
        const params = rows.map((r) => ({
          name: r.name.trim(), value: Number(r.value), unit: r.unit.trim(), ref_low: num(r.ref_low), ref_high: num(r.ref_high),
        }));
        setResult(await api.explainReportText(lang, text, params));
      }
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <Sheet open={open} onClose={onClose} title={t.reportTitle} closeLabel={t.close}>
      <div className="space-y-4">
        <FileDrop label={t.uploadFile} buttonLabel={t.chooseFile} accept="application/pdf,image/jpeg,image/png,image/webp,text/plain" file={file} onFile={setFile} />

        {!file && (
          <>
            <label className="block">
              <span className="mb-1 flex items-center justify-between text-sm font-medium text-slate-600">
                {t.reportPaste}
                <button type="button" className="text-teal-700 underline" onClick={() => setText(SAMPLE)}>{t.sample}</button>
              </span>
              <textarea className="input min-h-[120px] font-mono text-sm" value={text} maxLength={20000} onChange={(e) => setText(e.target.value)} />
            </label>

            <fieldset className="rounded-2xl border border-slate-100 p-3">
              <legend className="px-1 text-sm font-medium text-slate-600">{t.reportManual}</legend>
              <div className="grid grid-cols-2 gap-2 sm:grid-cols-5">
                <input className="input col-span-2 sm:col-span-1" placeholder={t.testName} value={draft.name} onChange={(e) => setDraft({ ...draft, name: e.target.value })} />
                <input className="input" inputMode="decimal" placeholder={t.value} value={draft.value} onChange={(e) => setDraft({ ...draft, value: e.target.value })} />
                <input className="input" placeholder={t.unit} value={draft.unit} onChange={(e) => setDraft({ ...draft, unit: e.target.value })} />
                <input className="input" inputMode="decimal" placeholder={t.refLow} value={draft.ref_low} onChange={(e) => setDraft({ ...draft, ref_low: e.target.value })} />
                <input className="input" inputMode="decimal" placeholder={t.refHigh} value={draft.ref_high} onChange={(e) => setDraft({ ...draft, ref_high: e.target.value })} />
              </div>
              <button
                type="button"
                className="btn-soft mt-2"
                disabled={!draftValid}
                onClick={() => { setRows([...rows, draft]); setDraft(EMPTY_ROW); }}
              >
                + {t.add}
              </button>
              {rows.length > 0 && (
                <ul className="mt-3 space-y-1 text-sm">
                  {rows.map((r, i) => (
                    <li key={i} className="flex items-center justify-between rounded-xl bg-slate-50 px-3 py-2">
                      <span>{r.name}: {r.value} {r.unit} {r.ref_low || r.ref_high ? `(${r.ref_low}–${r.ref_high})` : ""}</span>
                      <button className="text-red-600" onClick={() => setRows(rows.filter((_, j) => j !== i))} aria-label={t.remove}>✕</button>
                    </li>
                  ))}
                </ul>
              )}
            </fieldset>
          </>
        )}

        <button className="btn-primary w-full" disabled={loading || (!file && !text.trim() && !rows.length)} onClick={run}>
          {t.explain}
        </button>
        {loading && <Spinner label={t.explaining} />}
        {error && <ErrorBox message={error} onRetry={run} retryLabel={t.retry} />}

        {result && (
          <div className="space-y-5 pt-2">
            <p className="rounded-2xl bg-lavender-50 p-3 text-sm font-medium text-lavender-700">🎓 {t.educational}</p>
            <div>
              <h3 className="mb-2 font-bold text-forest-800">{t.results}</h3>
              <ul className="space-y-2">
                {result.parameters.map((p, i) => (
                  <li key={i} className={`rounded-2xl border p-3 ${p.status === "normal" ? "border-slate-100" : STATUS_STYLE[p.status].split(" ")[2]}`}>
                    <div className="flex flex-wrap items-center justify-between gap-2">
                      <span className="font-semibold">{p.name}</span>
                      <span className={`chip border ${STATUS_STYLE[p.status]}`}>
                        {STATUS_ICON[p.status]} {t.status[p.status]}
                      </span>
                    </div>
                    <p className="text-lg">
                      <strong>{p.value}</strong> {p.unit}
                      {(p.ref_low !== null || p.ref_high !== null) && (
                        <span className="text-sm text-slate-500"> · ref {p.ref_low ?? ""}–{p.ref_high ?? ""}</span>
                      )}
                    </p>
                    <p className="mt-1 text-sm text-slate-600">{p.about}</p>
                  </li>
                ))}
              </ul>
            </div>

            {result.explanation.trim() && (
              <div className="rounded-2xl bg-teal-50/60 p-4">
                <div className="mb-2 flex items-center justify-between">
                  <h3 className="font-bold text-forest-800">{t.explanation}</h3>
                  <button className="text-sm font-semibold text-teal-700" onClick={() => onListen(result.explanation)}>🔊 {t.listen}</button>
                </div>
                <RichText text={result.explanation} />
              </div>
            )}

            {result.unparsed_lines.length > 0 && (
              <div>
                <h3 className="mb-2 font-bold text-slate-600">{t.unparsed}</h3>
                <BulletList items={result.unparsed_lines} tone="lavender" />
              </div>
            )}
            <p className="text-sm text-slate-500">{result.disclaimer}</p>
          </div>
        )}
      </div>
    </Sheet>
  );
}
