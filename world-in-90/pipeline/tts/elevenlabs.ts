import fs from "node:fs";
import { requireKey } from "./env";
import type { SpokenWord, SynthRequest, SynthResult, TtsProvider } from "./types";

export function elevenlabs(cfg: any): TtsProvider {
  const base = process.env.ELEVENLABS_BASE_URL ?? "https://api.elevenlabs.io";
  return {
    name: "elevenlabs",
    wordTimestamps: !!cfg.wordTimestamps,
    fingerprint: () => JSON.stringify({ v: cfg.voiceId, m: cfg.model, s: cfg.voiceSettings, seed: cfg.seed, c: !!cfg.continuity }),
    async synthesize(req: SynthRequest): Promise<SynthResult> {
      const key = requireKey(cfg.apiKeyEnv);
      const body: any = { text: req.text, model_id: cfg.model, voice_settings: cfg.voiceSettings };
      if (cfg.seed != null) body.seed = cfg.seed;
      if (cfg.continuity) { if (req.previousText) body.previous_text = req.previousText; if (req.nextText) body.next_text = req.nextText; }
      const path = cfg.wordTimestamps ? "with-timestamps" : "";
      const url = `${base}/v1/text-to-speech/${cfg.voiceId}${path ? "/" + path : ""}?output_format=${cfg.outputFormat ?? "mp3_44100_128"}`;
      const res = await fetch(url, { method: "POST", headers: { "xi-api-key": key, "content-type": "application/json" }, body: JSON.stringify(body) });
      if (!res.ok) throw new Error(`ElevenLabs ${res.status}: ${(await res.text()).slice(0, 300)}`);
      if (!cfg.wordTimestamps) { fs.writeFileSync(req.outPath, Buffer.from(await res.arrayBuffer())); return { file: req.outPath }; }
      const j: any = await res.json();
      fs.writeFileSync(req.outPath, Buffer.from(j.audio_base64, "base64"));
      const al = j.normalized_alignment ?? j.alignment;
      return { file: req.outPath, words: al ? charsToWords(al.characters, al.character_start_times_seconds, al.character_end_times_seconds) : undefined };
    },
  };
}
export function charsToWords(chars: string[], st: number[], en: number[]): SpokenWord[] {
  const out: SpokenWord[] = []; let cur = "", s = 0, e = 0;
  chars.forEach((c, i) => {
    if (/\s/.test(c)) { if (cur) out.push({ w: cur, start: s, end: e }); cur = ""; return; }
    if (!cur) s = st[i]; cur += c; e = en[i];
  });
  if (cur) out.push({ w: cur, start: s, end: e });
  return out;
}
