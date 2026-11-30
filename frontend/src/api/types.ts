export type Lang = "kn" | "en" | "hi";

export interface Language {
  code: Lang;
  name: string;
  native_name: string;
  speech_code: string;
  greeting: string;
}

export interface ChatMessage {
  id: number;
  role: "user" | "assistant";
  content: string;
  language: string;
  is_emergency: boolean;
  created_at: string;
}

export interface ChatResponse {
  reply: ChatMessage;
  provider: string;
  is_emergency: boolean;
}

export interface Finding {
  term: string;
  explanation: string;
  kind: "medicine" | "abbreviation" | "instruction" | "term";
}

export interface PrescriptionResult {
  extracted_text: string;
  extraction_method: string;
  findings: Finding[];
  unclear_lines: string[];
  explanation: string;
  warnings: string[];
  provider: string;
}

export interface ReportParameter {
  name: string;
  value: number;
  unit: string;
  ref_low: number | null;
  ref_high: number | null;
  status: "low" | "high" | "normal" | "no_range";
  about: string;
}

export interface ReportResult {
  parameters: ReportParameter[];
  unparsed_lines: string[];
  explanation: string;
  disclaimer: string;
  provider: string;
  extracted_text: string;
}

export interface Reminder {
  id: number;
  kind: "medication" | "followup";
  title: string;
  note: string;
  time_of_day: string | null;
  date: string | null;
  done: boolean;
  created_at: string;
}

export interface Topic {
  id: string;
  icon: string;
  title: string;
  summary: string;
  symptoms: string[];
  warning_signs: string[];
  prevention: string[];
  when_to_seek_care: string;
}

export interface Health {
  status: string;
  ai: { requested: string; active: string; warning: string | null; model?: string };
}
