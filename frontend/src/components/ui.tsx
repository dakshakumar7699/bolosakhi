import { useEffect, useRef, type ReactNode } from "react";

export function Sheet({
  open, title, onClose, closeLabel, children,
}: { open: boolean; title: string; onClose: () => void; closeLabel: string; children: ReactNode }) {
  const panelRef = useRef<HTMLDivElement>(null);
  useEffect(() => {
    if (!open) return;
    const onKey = (e: KeyboardEvent) => e.key === "Escape" && onClose();
    document.addEventListener("keydown", onKey);
    document.body.style.overflow = "hidden";
    panelRef.current?.focus();
    return () => {
      document.removeEventListener("keydown", onKey);
      document.body.style.overflow = "";
    };
  }, [open, onClose]);
  if (!open) return null;
  return (
    <div className="fixed inset-0 z-40 flex items-end justify-center sm:items-center" role="dialog" aria-modal="true" aria-label={title}>
      <div className="absolute inset-0 bg-forest-900/40 backdrop-blur-sm" onClick={onClose} />
      <div
        ref={panelRef}
        tabIndex={-1}
        className="relative z-10 flex max-h-[92vh] w-full max-w-2xl flex-col rounded-t-3xl bg-white shadow-2xl outline-none sm:rounded-3xl"
      >
        <div className="flex items-center justify-between gap-3 border-b border-slate-100 px-5 py-4">
          <h2 className="text-xl font-bold text-forest-800">{title}</h2>
          <button className="btn-ghost h-11 w-11 !p-0 text-2xl" onClick={onClose} aria-label={closeLabel}>×</button>
        </div>
        <div className="overflow-y-auto px-5 py-5">{children}</div>
      </div>
    </div>
  );
}

export function ErrorBox({ message, onRetry, retryLabel }: { message: string; onRetry?: () => void; retryLabel?: string }) {
  return (
    <div role="alert" className="flex items-start gap-3 rounded-2xl border border-red-200 bg-red-50 p-4 text-red-800">
      <span aria-hidden className="text-xl">⚠️</span>
      <div className="flex-1">
        <p>{message}</p>
        {onRetry && (
          <button className="mt-2 font-semibold underline" onClick={onRetry}>{retryLabel}</button>
        )}
      </div>
    </div>
  );
}

export function Spinner({ label }: { label: string }) {
  return (
    <div className="flex items-center gap-3 text-teal-700" role="status">
      <span className="h-5 w-5 animate-spin rounded-full border-[3px] border-teal-200 border-t-teal-600" />
      <span>{label}</span>
    </div>
  );
}

export function BulletList({ items, tone = "teal" }: { items: string[] | null | undefined; tone?: "teal" | "red" | "lavender" }) {
  if (!items?.length) return null;
  const dot = { teal: "bg-teal-500", red: "bg-red-500", lavender: "bg-lavender-500" }[tone];
  return (
    <ul className="space-y-2">
      {items.map((it, i) => (
        <li key={i} className="flex gap-3">
          <span className={`mt-2.5 h-2 w-2 flex-none rounded-full ${dot}`} />
          <span>{it}</span>
        </li>
      ))}
    </ul>
  );
}

export function FileDrop({
  label, buttonLabel, accept, file, onFile,
}: { label: string; buttonLabel: string; accept: string; file: File | null; onFile: (f: File | null) => void }) {
  const inputRef = useRef<HTMLInputElement>(null);
  return (
    <div
      className="flex flex-col items-center gap-3 rounded-3xl border-2 border-dashed border-teal-200 bg-teal-50/50 p-6 text-center"
      onDragOver={(e) => e.preventDefault()}
      onDrop={(e) => {
        e.preventDefault();
        onFile(e.dataTransfer.files?.[0] ?? null);
      }}
    >
      <span className="text-4xl" aria-hidden>📄</span>
      <p className="font-medium text-forest-800">{label}</p>
      <input
        ref={inputRef}
        type="file"
        accept={accept}
        className="hidden"
        onChange={(e) => onFile(e.target.files?.[0] ?? null)}
      />
      <button type="button" className="btn-soft" onClick={() => inputRef.current?.click()}>{buttonLabel}</button>
      {file && (
        <p className="flex items-center gap-2 text-sm text-slate-600">
          <span className="truncate max-w-[220px]">{file.name}</span>
          <button className="text-red-600 underline" onClick={() => { onFile(null); if (inputRef.current) inputRef.current.value = ""; }}>✕</button>
        </p>
      )}
    </div>
  );
}

/** Renders AI text: keeps line breaks and turns "•" / "-" lines into bullets. */
export function RichText({ text }: { text: string | null | undefined }) {
  const blocks = (text ?? "").split(/\n{2,}/).filter((b) => b.trim());
  return (
    <div className="space-y-3">
      {blocks.map((b, i) => {
        const lines = b.split("\n").filter(Boolean);
        const bullets = lines.filter((l) => /^\s*([•\-*]|\d+\.)\s+/.test(l));
        if (bullets.length && bullets.length === lines.length - 1 && !/^\s*([•\-*]|\d+\.)\s+/.test(lines[0])) {
          return (
            <div key={i}>
              <p className="font-medium">{lines[0].replace(/\*\*/g, "")}</p>
              <BulletList items={bullets.map((l) => l.replace(/^\s*([•\-*]|\d+\.)\s+/, "").replace(/\*\*/g, ""))} />
            </div>
          );
        }
        if (bullets.length === lines.length) {
          return <BulletList key={i} items={lines.map((l) => l.replace(/^\s*([•\-*]|\d+\.)\s+/, "").replace(/\*\*/g, ""))} />;
        }
        return <p key={i} className="whitespace-pre-line">{b.replace(/\*\*/g, "")}</p>;
      })}
    </div>
  );
}
