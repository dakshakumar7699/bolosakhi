import type { ChatMessage, ChatResponse, Health, Lang, Language, PrescriptionResult, Reminder, ReportResult, Topic } from "./types";
import {
  InvalidResponseError, toChatResponse, toHealth, toLanguages, toMessages, toNavigation, toPrescription,
  toReminderOne, toReminders, toReport, toTopics,
} from "./validate";

// Empty = same origin (Docker/nginx, Vite dev proxy). For a separately hosted API
// (e.g. Vercel frontend + Render backend) set VITE_API_BASE=https://your-api.onrender.com at build time.
const BASE = ((import.meta.env.VITE_API_BASE as string | undefined) ?? "").trim().replace(/\/+$/, "");

const UNREACHABLE = "Cannot reach the BoloSakhi server right now. Please check your connection and try again.";

export class ApiError extends Error {
  constructor(message: string, public status: number) {
    super(message);
  }
}

/** Fetches JSON. Throws ApiError unless the server really answered with JSON:
 *  a 200 HTML page (e.g. a static host's SPA fallback when the API URL is
 *  misconfigured) is an error, never a successful "null" result. */
async function request(path: string, init?: RequestInit): Promise<unknown> {
  let res: Response;
  try {
    res = await fetch(`${BASE}${path}`, init);
  } catch {
    throw new ApiError(UNREACHABLE, 0);
  }
  if (res.status === 204) return undefined;

  const isJson = (res.headers.get("content-type") ?? "").includes("application/json");
  const body: unknown = isJson ? await res.json().catch(() => undefined) : undefined;

  if (!res.ok) {
    const detail = body && typeof body === "object" && typeof (body as { detail?: unknown }).detail === "string"
      ? (body as { detail: string }).detail
      : res.status === 404 && !isJson ? UNREACHABLE : `Request failed (${res.status})`;
    throw new ApiError(detail, res.status);
  }
  if (!isJson || body === undefined) {
    // Developer hint in the console; a plain message for the user.
    console.error(
      `[BoloSakhi] ${path} returned ${res.headers.get("content-type") || "no content type"} instead of JSON. ` +
        `The API base URL is "${BASE || "(same origin)"}": for a separately hosted frontend, set VITE_API_BASE at build time.`,
    );
    throw new ApiError(UNREACHABLE, res.status);
  }
  return body;
}

/** Runs a validator; a malformed response becomes a normal ApiError the UI can show. */
async function validated<T>(promise: Promise<unknown>, parse: (v: unknown) => T): Promise<T> {
  const data = await promise;
  try {
    return parse(data);
  } catch (e) {
    if (e instanceof InvalidResponseError) {
      console.error("[BoloSakhi] invalid API response:", data);
      throw new ApiError(e.message, 200);
    }
    throw e;
  }
}

const json = (method: string, data: unknown): RequestInit => ({
  method,
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify(data),
});

const sid = (s: string) => encodeURIComponent(s);

export const api = {
  health: (): Promise<Health> => validated(request("/api/health"), toHealth),
  languages: (): Promise<Language[]> => validated(request("/api/languages"), toLanguages),

  sendChat: (session_id: string, message: string, language: Lang): Promise<ChatResponse> =>
    validated(request("/api/chat", json("POST", { session_id, message, language })), toChatResponse),
  history: (session_id: string): Promise<ChatMessage[]> =>
    validated(request(`/api/chat/history?session_id=${sid(session_id)}`), toMessages),
  clearHistory: async (session_id: string): Promise<void> => {
    await request(`/api/chat/history?session_id=${sid(session_id)}`, { method: "DELETE" });
  },

  explainPrescription: (language: Lang, file: File | null, text: string): Promise<PrescriptionResult> => {
    const form = new FormData();
    form.append("language", language);
    if (file) form.append("file", file);
    if (text.trim()) form.append("text", text);
    return validated(request("/api/prescription/explain", { method: "POST", body: form }), toPrescription);
  },

  explainReportText: (language: Lang, text: string, parameters: unknown[] = []): Promise<ReportResult> =>
    validated(request("/api/report/explain", json("POST", { language, text: text || null, parameters })), toReport),
  uploadReport: (language: Lang, file: File): Promise<ReportResult> => {
    const form = new FormData();
    form.append("language", language);
    form.append("file", file);
    return validated(request("/api/report/upload", { method: "POST", body: form }), toReport);
  },

  reminders: (session_id: string): Promise<Reminder[]> =>
    validated(request(`/api/reminders?session_id=${sid(session_id)}`), toReminders),
  addReminder: (data: Omit<Reminder, "id" | "done" | "created_at"> & { session_id: string }): Promise<Reminder> =>
    validated(request("/api/reminders", json("POST", data)), toReminderOne),
  toggleReminder: (session_id: string, id: number, done: boolean): Promise<Reminder> =>
    validated(request(`/api/reminders/${id}?session_id=${sid(session_id)}`, json("PATCH", { done })), toReminderOne),
  deleteReminder: async (session_id: string, id: number): Promise<void> => {
    await request(`/api/reminders/${id}?session_id=${sid(session_id)}`, { method: "DELETE" });
  },

  topics: (language: Lang): Promise<Topic[]> => validated(request(`/api/education?language=${language}`), toTopics),
  navigation: (language: Lang) => validated(request(`/api/navigation?language=${language}`), toNavigation),
};
