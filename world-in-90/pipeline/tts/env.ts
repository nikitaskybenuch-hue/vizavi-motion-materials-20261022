import fs from "node:fs";
import path from "node:path";
/** Minimal .env loader (no dependency). Real environment variables win. Keys are read from env only. */
export function loadEnv(file = path.resolve(".env")) {
  if (!fs.existsSync(file)) return;
  for (const line of fs.readFileSync(file, "utf8").split(/\r?\n/)) {
    const m = line.match(/^\s*([A-Z0-9_]+)\s*=\s*(.*?)\s*$/i);
    if (!m || line.trim().startsWith("#")) continue;
    if (process.env[m[1]] === undefined) process.env[m[1]] = m[2].replace(/^['"]|['"]$/g, "");
  }
}
export function requireKey(envName: string): string {
  const v = process.env[envName];
  if (!v) throw new Error(`Missing credential: set ${envName} in your environment or in a git-ignored .env file (see .env.example).`);
  return v;
}
