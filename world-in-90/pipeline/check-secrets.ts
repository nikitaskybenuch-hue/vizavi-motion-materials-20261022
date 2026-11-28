/** Fails if anything that looks like an API key/secret is tracked or about to be committed. tsx pipeline/check-secrets.ts */
import { execFileSync } from "node:child_process";
import fs from "node:fs";
const files = execFileSync("git", ["ls-files", "--cached", "--others", "--exclude-standard"], { encoding: "utf8" }).split("\n").filter(Boolean)
  .filter((f) => !f.endsWith("package-lock.json") && fs.existsSync(f) && fs.statSync(f).size < 3e6 && !/\.(png|jpe?g|mp4|wav|mp3|woff2?)$/.test(f));
const pats: [string, RegExp][] = [["sk- key", /\bsk-[A-Za-z0-9_-]{20,}/], ["ElevenLabs sk_", /\bsk_[a-f0-9]{30,}/], ["xi-api-key value", /xi-api-key["']?\s*[:=]\s*["'][A-Za-z0-9_-]{16,}/i], ["bearer token", /Bearer\s+[A-Za-z0-9._-]{30,}/], ["KEY= value", /(?:API_KEY|SECRET|TOKEN)\s*=\s*[A-Za-z0-9_-]{16,}/]];
let bad = 0;
for (const f of files) {
  if (/(^|\/)\.env$/.test(f)) { console.error(`✗ ${f} would be committed (.env must stay git-ignored)`); bad++; continue; }
  const t = fs.readFileSync(f, "utf8");
  for (const [n, re] of pats) if (re.test(t)) { console.error(`✗ ${f}: looks like a ${n}`); bad++; }
}
console.log(bad ? `✗ ${bad} problem(s)` : `✓ no secrets found in ${files.length} files`);
process.exit(bad ? 1 : 0);
