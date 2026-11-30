/**
 * Runtime validation of API responses. TypeScript types vanish at runtime, so
 * a response with a missing or null field (or not JSON at all) must be
 * normalised here, before any component calls .length / .map / .split on it.
 *
 * Rules: arrays default to [], strings to "", unknown enum values are dropped
 * or mapped to a safe value. Nothing is invented: no placeholder medical content.
 */
import type {
  ChatMessage, ChatResponse, Finding, Health, Lang, Language, PrescriptionResult, Reminder,
  ReportParameter, ReportResult, Topic,
} from "./types";

type Obj = Record<string, unknown>;

export class InvalidResponseError extends Error {}

const isObj = (v: unknown): v is Obj => typeof v === "object" && v !== null && !Array.isArray(v);
const str = (v: unknown, fallback = ""): string => (typeof v === "string" ? v : fallback);
const num = (v: unknown): number | null => (typeof v === "number" && Number.isFinite(v) ? v : null);
const bool = (v: unknown): boolean => v === true;
const strList = (v: unknown): string[] => (Array.isArray(v) ? v.filter((x): x is string => typeof x === "string") : []);
const objList = (v: unknown): Obj[] => (Array.isArray(v) ? v.filter(isObj) : []);
const oneOf = <T extends string>(v: unknown, allowed: readonly T[], fallback: T): T =>
  allowed.includes(v as T) ? (v as T) : fallback;

function requireObj(v: unknown, what: string): Obj {
  if (!isObj(v)) throw new InvalidResponseError(`Unexpected ${what} response from the server.`);
  return v;
}
function requireArray(v: unknown, what: string): unknown[] {
  if (!Array.isArray(v)) throw new InvalidResponseError(`Unexpected ${what} response from the server.`);
  return v;
}

const LANGS = ["kn", "en", "hi"] as const;
export const isLang = (v: unknown): v is Lang => LANGS.includes(v as Lang);

export function toLanguages(v: unknown): Language[] {
  return objList(requireArray(v, "languages"))
    .filter((l) => isLang(l.code))
    .map((l) => ({
      code: l.code as Lang,
      name: str(l.name, String(l.code)),
      native_name: str(l.native_name, str(l.name, String(l.code))),
      speech_code: str(l.speech_code, `${String(l.code)}-IN`),
      greeting: str(l.greeting),
    }));
}

export function toHealth(v: unknown): Health {
  const h = requireObj(v, "health");
  const ai = isObj(h.ai) ? h.ai : {};
  return {
    status: str(h.status, "unknown"),
    ai: {
      requested: str(ai.requested, "demo"),
      active: str(ai.active, "demo"),
      warning: typeof ai.warning === "string" ? ai.warning : null,
      model: typeof ai.model === "string" ? ai.model : undefined,
    },
  };
}

function toMessage(m: Obj): ChatMessage | null {
  const role = m.role === "user" || m.role === "assistant" ? m.role : null;
  const id = num(m.id);
  if (!role || id === null) return null; // unusable record: skip rather than guess
  return {
    id,
    role,
    content: str(m.content),
    language: str(m.language),
    is_emergency: bool(m.is_emergency),
    created_at: str(m.created_at),
  };
}

export function toMessages(v: unknown): ChatMessage[] {
  // Records without text would render as empty bubbles: skip them.
  return objList(requireArray(v, "chat history"))
    .map(toMessage)
    .filter((m): m is ChatMessage => m !== null && m.content.trim() !== "");
}

export function toChatResponse(v: unknown): ChatResponse {
  const r = requireObj(v, "chat");
  const reply = isObj(r.reply) ? toMessage(r.reply) : null;
  if (!reply || !reply.content) throw new InvalidResponseError("The server sent an empty answer. Please try again.");
  return { reply, provider: str(r.provider), is_emergency: bool(r.is_emergency) || reply.is_emergency };
}

const FINDING_KINDS = ["medicine", "abbreviation", "instruction", "term"] as const;

export function toPrescription(v: unknown): PrescriptionResult {
  const r = requireObj(v, "prescription");
  return {
    extracted_text: str(r.extracted_text),
    extraction_method: str(r.extraction_method),
    findings: objList(r.findings)
      .filter((f) => typeof f.term === "string" && f.term)
      .map((f): Finding => ({ term: str(f.term), explanation: str(f.explanation), kind: oneOf(f.kind, FINDING_KINDS, "term") })),
    unclear_lines: strList(r.unclear_lines),
    explanation: str(r.explanation),
    warnings: strList(r.warnings),
    provider: str(r.provider),
  };
}

const STATUSES = ["low", "high", "normal", "no_range"] as const;

export function toReport(v: unknown): ReportResult {
  const r = requireObj(v, "report");
  return {
    parameters: objList(r.parameters)
      .filter((p) => typeof p.name === "string" && num(p.value) !== null)
      .map((p): ReportParameter => ({
        name: str(p.name),
        value: num(p.value) as number,
        unit: str(p.unit),
        ref_low: num(p.ref_low),
        ref_high: num(p.ref_high),
        status: oneOf(p.status, STATUSES, "no_range"),
        about: str(p.about),
      })),
    unparsed_lines: strList(r.unparsed_lines),
    explanation: str(r.explanation),
    disclaimer: str(r.disclaimer),
    provider: str(r.provider),
    extracted_text: str(r.extracted_text),
  };
}

function toReminder(r: Obj): Reminder | null {
  const id = num(r.id);
  if (id === null) return null;
  return {
    id,
    kind: oneOf(r.kind, ["medication", "followup"] as const, "medication"),
    title: str(r.title),
    note: str(r.note),
    time_of_day: typeof r.time_of_day === "string" ? r.time_of_day : null,
    date: typeof r.date === "string" ? r.date : null,
    done: bool(r.done),
    created_at: str(r.created_at),
  };
}

export const toReminderOne = (v: unknown): Reminder => {
  const r = toReminder(requireObj(v, "reminder"));
  if (!r) throw new InvalidResponseError("Unexpected reminder response from the server.");
  return r;
};

export function toReminders(v: unknown): Reminder[] {
  return objList(requireArray(v, "reminders")).map(toReminder).filter((r): r is Reminder => r !== null);
}

export function toTopics(v: unknown): Topic[] {
  return objList(requireArray(v, "education"))
    .filter((t) => typeof t.id === "string" && typeof t.title === "string")
    .map((t) => ({
      id: str(t.id),
      icon: str(t.icon),
      title: str(t.title),
      summary: str(t.summary),
      symptoms: strList(t.symptoms),
      warning_signs: strList(t.warning_signs),
      prevention: strList(t.prevention),
      when_to_seek_care: str(t.when_to_seek_care),
    }));
}

export function toNavigation(v: unknown): { appointment_prep: string[]; doctor_questions: string[] } {
  const n = requireObj(v, "navigation");
  return { appointment_prep: strList(n.appointment_prep), doctor_questions: strList(n.doctor_questions) };
}
