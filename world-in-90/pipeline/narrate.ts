/**
 * Stage 7: narration for every segment via the configured provider (config/narration.json, NARRATION_PROVIDER).
 *   tsx pipeline/narrate.ts <slug> [--skip-test] [--force]
 * - Requires a passing voice test for the current voice config (pipeline/narrate-test.ts) unless --skip-test.
 * - Caches by (text + neighbours + voice fingerprint): unchanged segments are never re-generated (no repeat spend).
 * - Credentials come from environment variables only (.env is git-ignored).
 */
import fs from "node:fs";
import path from "node:path";
import { getProvider, sha } from "./tts";
for (const ev of ["unhandledRejection", "uncaughtException"]) process.on(ev, (e: any) => { console.error("✗ " + (e?.message ?? e)); process.exit(1); });

const slug = process.argv[2] ?? "d-day";
const force = process.argv.includes("--force"), skipTest = process.argv.includes("--skip-test");
const { provider, config, configHash, name } = getProvider();
const dir = path.resolve("episodes", slug);
const ep = JSON.parse(fs.readFileSync(path.join(dir, "episode.json"), "utf8"));
if (!skipTest) {
  const g = fs.existsSync("audio-tests/latest.json") ? JSON.parse(fs.readFileSync("audio-tests/latest.json", "utf8")) : null;
  if (!g || g.configHash !== configHash || !g.pass) { console.error("✗ No passing voice test for this voice config. Run: npm run narrate:test -- " + slug); process.exit(1); }
}
const raw = path.join(dir, "audio", "raw"); fs.mkdirSync(raw, { recursive: true });
const mp = path.join(raw, "manifest.json");
const manifest: Record<string, string> = fs.existsSync(mp) ? JSON.parse(fs.readFileSync(mp, "utf8")) : {};
for (let i = 0; i < ep.narration.length; i++) {
  const n = ep.narration[i]; const out = path.join(raw, `${n.id}.mp3`);
  const prev = ep.narration[i - 1]?.text, next = ep.narration[i + 1]?.text;
  const key = sha([name, provider.fingerprint(), n.text, prev, next].join("|"));
  if (!force && manifest[n.id] === key && fs.existsSync(out)) { console.log("cached", n.id); continue; }
  const r = await provider.synthesize({ id: n.id, text: n.text, previousText: prev, nextText: next, outPath: out, slug });
  if (r.words) fs.writeFileSync(path.join(raw, `${n.id}.words.json`), JSON.stringify(r.words));
  else if (fs.existsSync(path.join(raw, `${n.id}.words.json`))) fs.unlinkSync(path.join(raw, `${n.id}.words.json`));
  manifest[n.id] = key; fs.writeFileSync(mp, JSON.stringify(manifest, null, 1));
  console.log("✓", n.id, r.words ? `(${r.words.length} word timestamps)` : "(no word timestamps — subtitles use proportional timing)");
}
console.log(`✓ narration ready (${name}). Next: npm run audio -- ${slug} && npm run build:episode -- ${slug}`);
