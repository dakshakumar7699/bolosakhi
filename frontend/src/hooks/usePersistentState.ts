import { useEffect, useState } from "react";

/**
 * State mirrored to localStorage. Stored values are untrusted (older app
 * versions, manual edits, "null"), so `isValid` decides whether to use them;
 * anything invalid falls back to `initial`.
 */
export function usePersistentState<T>(key: string, initial: T | (() => T), isValid: (v: unknown) => v is T) {
  const [value, setValue] = useState<T>(() => {
    const fallback = typeof initial === "function" ? (initial as () => T)() : initial;
    try {
      const raw = localStorage.getItem(key);
      if (raw === null) return fallback;
      const parsed: unknown = JSON.parse(raw);
      return isValid(parsed) ? parsed : fallback;
    } catch {
      return fallback;
    }
  });
  useEffect(() => {
    try {
      localStorage.setItem(key, JSON.stringify(value));
    } catch {
      /* storage may be unavailable (private mode) */
    }
  }, [key, value]);
  return [value, setValue] as const;
}

function newSessionId(): string {
  if (typeof crypto !== "undefined" && "randomUUID" in crypto) return crypto.randomUUID();
  // randomUUID needs a secure context; fall back for plain-http LAN access.
  return "s" + Date.now().toString(36) + Math.random().toString(36).slice(2, 12);
}

// Must match the backend's session_id rule.
const isSessionId = (v: unknown): v is string => typeof v === "string" && /^[A-Za-z0-9_-]{8,64}$/.test(v);

export function useSessionId(): string {
  const [id] = usePersistentState<string>("bolosakhi.session", newSessionId, isSessionId);
  return id;
}
