import { useEffect, useState } from "react";

export function usePersistentState<T>(key: string, initial: T) {
  const [value, setValue] = useState<T>(() => {
    try {
      const raw = localStorage.getItem(key);
      return raw !== null ? (JSON.parse(raw) as T) : initial;
    } catch {
      return initial;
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

export function useSessionId(): string {
  const [id] = usePersistentState<string>("bolosakhi.session", newSessionId());
  return id;
}
