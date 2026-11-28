import fs from "node:fs";
import path from "node:path";
import type { SynthRequest, SynthResult, TtsProvider } from "./types";
export function localFiles(cfg: any): TtsProvider {
  return {
    name: "local-files", wordTimestamps: false, fingerprint: () => "local",
    async synthesize(req: SynthRequest): Promise<SynthResult> {
      const dir = path.resolve(String(cfg.dir).replace("{slug}", req.slug));
      const f = ["mp3", "wav", "m4a"].map((e) => path.join(dir, `${req.id}.${e}`)).find(fs.existsSync);
      if (!f) throw new Error(`local-files: no recording for ${req.id} in ${dir}`);
      fs.copyFileSync(f, req.outPath); return { file: req.outPath };
    },
  };
}
