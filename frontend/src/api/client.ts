import type {
  ChatMessage, ChatResponse, Health, Lang, Language, PrescriptionResult, Reminder, ReportResult, Topic,
} from "./types";

// Empty = same origin (Docker/nginx, Vite dev proxy). For a separately hosted API
// (e.g. Vercel frontend + Render backend) set VITE_API_BASE=https://your-api.onrender.com at build time.
const BASE = ((import.meta.env.VITE_API_BASE as string | undefined) ?? "").trim().replace(/\/+$/, "");

export class ApiError extends Error {
  constructor(message: string, public status: number) {
    super(message);
  }
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  let res: Response;
  try {
    res = await fetch(`${BASE}${path}`, init);
  } catch {
    throw new ApiError("Cannot reach the BoloSakhi server. Check your connection and try again.", 0);
  }
  if (res.status === 204) return undefined as T;
  const body = await res.json().catch(() => null);
  if (!res.ok) {
    const detail = body && typeof body.detail === "string" ? body.detail : `Request failed (${res.status})`;
    throw new ApiError(detail, res.status);
  }
  return body as T;
}

const json = (method: string, data: unknown): RequestInit => ({
  method,
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify(data),
});

export const api = {
  health: () => request<Health>("/api/health"),
  languages: () => request<Language[]>("/api/languages"),

  sendChat: (session_id: string, message: string, language: Lang) =>
    request<ChatResponse>("/api/chat", json("POST", { session_id, message, language })),
  history: (session_id: string) =>
    request<ChatMessage[]>(`/api/chat/history?session_id=${encodeURIComponent(session_id)}`),
  clearHistory: (session_id: string) =>
    request<{ deleted: number }>(`/api/chat/history?session_id=${encodeURIComponent(session_id)}`, { method: "DELETE" }),

  explainPrescription: (language: Lang, file: File | null, text: string) => {
    const form = new FormData();
    form.append("language", language);
    if (file) form.append("file", file);
    if (text.trim()) form.append("text", text);
    return request<PrescriptionResult>("/api/prescription/explain", { method: "POST", body: form });
  },

  explainReportText: (language: Lang, text: string, parameters: unknown[] = []) =>
    request<ReportResult>("/api/report/explain", json("POST", { language, text: text || null, parameters })),
  uploadReport: (language: Lang, file: File) => {
    const form = new FormData();
    form.append("language", language);
    form.append("file", file);
    return request<ReportResult>("/api/report/upload", { method: "POST", body: form });
  },

  reminders: (session_id: string) => request<Reminder[]>(`/api/reminders?session_id=${session_id}`),
  addReminder: (data: Omit<Reminder, "id" | "done" | "created_at"> & { session_id: string }) =>
    request<Reminder>("/api/reminders", json("POST", data)),
  toggleReminder: (session_id: string, id: number, done: boolean) =>
    request<Reminder>(`/api/reminders/${id}?session_id=${session_id}`, json("PATCH", { done })),
  deleteReminder: (session_id: string, id: number) =>
    request<void>(`/api/reminders/${id}?session_id=${session_id}`, { method: "DELETE" }),

  topics: (language: Lang) => request<Topic[]>(`/api/education?language=${language}`),
  navigation: (language: Lang) =>
    request<{ appointment_prep: string[]; doctor_questions: string[] }>(`/api/navigation?language=${language}`),
};
