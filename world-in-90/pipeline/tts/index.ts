import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";
import { loadEnv } from "./env";
import { elevenlabs } from "./elevenlabs";
import { openai } from "./openai";
import { localFiles } from "./localFiles";
import type { TtsProvider } from "./types";

export const loadNarrationConfig = () => JSON.parse(fs.readFileSync(path.resolve("config/narration.json"), "utf8"));
const FACTORIES: Record<string, (cfg: any) => TtsProvider> = { elevenlabs, openai, "local-files": localFiles };

/** Provider is chosen by NARRATION_PROVIDER or config/narration.json. Add a provider = add a file + one line here. */
export function getProvider() {
  loadEnv();
  const config = loadNarrationConfig();
  const name = process.env.NARRATION_PROVIDER ?? config.provider;
  const factory = FACTORIES[name];
  if (!factory) throw new Error(`Unknown narration provider '${name}'. Available: ${Object.keys(FACTORIES).join(", ")}`);
  const provider = factory(config.providers[name]);
  const configHash = crypto.createHash("sha1").update(name + provider.fingerprint() + JSON.stringify(config.style.direction)).digest("hex").slice(0, 12);
  return { provider, config, configHash, name };
}
export const sha = (s: string) => crypto.createHash("sha1").update(s).digest("hex").slice(0, 12);
