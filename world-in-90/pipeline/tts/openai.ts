import fs from "node:fs";
import { requireKey } from "./env";
import type { SynthRequest, SynthResult, TtsProvider } from "./types";
export function openai(cfg: any): TtsProvider {
  const base = process.env.OPENAI_BASE_URL ?? "https://api.openai.com";
  return {
    name: "openai", wordTimestamps: false,
    fingerprint: () => JSON.stringify({ m: cfg.model, v: cfg.voice, i: cfg.instructions }),
    async synthesize(req: SynthRequest): Promise<SynthResult> {
      const res = await fetch(`${base}/v1/audio/speech`, { method: "POST", headers: { authorization: `Bearer ${requireKey(cfg.apiKeyEnv)}`, "content-type": "application/json" },
        body: JSON.stringify({ model: cfg.model, voice: cfg.voice, input: req.text, instructions: cfg.instructions, response_format: "mp3" }) });
      if (!res.ok) throw new Error(`OpenAI TTS ${res.status}: ${(await res.text()).slice(0, 300)}`);
      fs.writeFileSync(req.outPath, Buffer.from(await res.arrayBuffer())); return { file: req.outPath };
    },
  };
}
