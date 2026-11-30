import { useCallback, useEffect, useState } from "react";

const synth = typeof window !== "undefined" && "speechSynthesis" in window ? window.speechSynthesis : null;

/** Removes symbols that sound bad when read aloud. */
function cleanForSpeech(text: string): string {
  return text
    .replace(/[•*#_>`]/g, " ")
    .replace(/⚠️|🚨/g, "")
    .replace(/\s+/g, " ")
    .trim();
}

/** Splits long text so Chrome doesn't cut off utterances after ~15 seconds. */
function chunks(text: string, max = 180): string[] {
  const parts = text.split(/(?<=[.!?।|])\s+/);
  const out: string[] = [];
  let cur = "";
  for (const p of parts) {
    if ((cur + " " + p).length > max && cur) {
      out.push(cur);
      cur = p;
    } else cur = cur ? `${cur} ${p}` : p;
  }
  if (cur) out.push(cur);
  return out;
}

export function useSpeechSynthesis() {
  const [voices, setVoices] = useState<SpeechSynthesisVoice[]>(() => synth?.getVoices() ?? []);
  const [speaking, setSpeaking] = useState(false);

  useEffect(() => {
    if (!synth) return;
    const load = () => setVoices(synth.getVoices());
    load();
    synth.addEventListener("voiceschanged", load);
    return () => {
      synth.removeEventListener("voiceschanged", load);
      synth.cancel();
    };
  }, []);

  const voiceFor = useCallback(
    (speechCode: string) => {
      const base = speechCode.split("-")[0];
      return (
        voices.find((v) => v.lang.replace("_", "-") === speechCode) ??
        voices.find((v) => v.lang.toLowerCase().startsWith(base))
      );
    },
    [voices],
  );

  const stop = useCallback(() => {
    synth?.cancel();
    setSpeaking(false);
  }, []);

  /** Returns false when no voice exists for the language (caller shows text fallback). */
  const speak = useCallback(
    (text: string, speechCode: string): boolean => {
      if (!synth) return false;
      const voice = voiceFor(speechCode);
      // English can fall back to any default voice; Indic languages need a matching voice.
      if (!voice && !speechCode.startsWith("en")) return false;
      synth.cancel();
      const pieces = chunks(cleanForSpeech(text));
      pieces.forEach((piece, i) => {
        const u = new SpeechSynthesisUtterance(piece);
        u.lang = speechCode;
        if (voice) u.voice = voice;
        u.rate = 0.92; // slightly slower for elderly listeners
        if (i === 0) u.onstart = () => setSpeaking(true);
        if (i === pieces.length - 1) {
          u.onend = () => setSpeaking(false);
          u.onerror = () => setSpeaking(false);
        }
        synth.speak(u);
      });
      return true;
    },
    [voiceFor],
  );

  return { supported: !!synth, speaking, speak, stop };
}
