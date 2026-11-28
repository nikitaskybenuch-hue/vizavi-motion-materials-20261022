/**
 * Short voice test — run BEFORE producing a full episode.
 *   tsx pipeline/narrate-test.ts [slug]
 * Synthesises ~15 s of representative narration (dates, numbers, names), measures pace / silence /
 * loudness against config/narration.json "targets", projects the full-episode length, and writes a
 * pass/fail gate that `narrate.ts` requires. Listen to the file too — numbers can't judge tone.
 */
import fs from "node:fs";
import path from "node:path";
import { getProvider, sha } from "./tts";
for (const ev of ["unhandledRejection", "uncaughtException"]) process.on(ev, (e: any) => { console.error("✗ " + (e?.message ?? e)); process.exit(1); });
import { analyzeAudio } from "./tts/analyze";

const slug = process.argv[2] ?? "d-day";
const { provider, config, configHash, name } = getProvider();
const TEXT = "June sixth, nineteen forty-four. Before sunrise, one of the largest military operations in history was about to begin. Over four thousand Allied dead are confirmed. Paris was liberated on August twenty-fifth.";
const outDir = path.resolve("audio-tests"); fs.mkdirSync(outDir, { recursive: true });
const file = path.join(outDir, `voice-test-${name}-${configHash}.mp3`);
const res = await provider.synthesize({ id: "test", text: TEXT, outPath: file, slug });
const a = analyzeAudio(file);
const words = TEXT.split(/\s+/).length;
const speech = a.durationSec - a.leadSilenceSec - a.trailSilenceSec;
const wps = +(words / speech).toFixed(2);
const t = config.style.targets;
const ep = JSON.parse(fs.readFileSync(path.resolve("episodes", slug, "episode.json"), "utf8"));
const epWords = ep.narration.reduce((n: number, s: any) => n + s.text.split(/\s+/).length, 0);
const projected = +(0.9 + epWords / wps + 0.3 * (ep.narration.length - 1)).toFixed(1);
const budget = ep.meta.durationSec - ep.endCard.seconds - 0.8;
const checks: [string, boolean, string][] = [
  ["pace within target", wps >= t.wordsPerSecond.min && wps <= t.wordsPerSecond.max, `${wps} words/s (target ${t.wordsPerSecond.min}–${t.wordsPerSecond.max})`],
  ["lead silence short", a.leadSilenceSec <= t.maxLeadSilenceSec, `${a.leadSilenceSec}s`],
  ["loudness in range", Number.isFinite(a.loudnessLUFS) && a.loudnessLUFS >= t.loudnessLUFS.min && a.loudnessLUFS <= t.loudnessLUFS.max, `${a.loudnessLUFS} LUFS`],
  ["natural pauses present", a.pausesSec.length >= 2, `${a.pausesSec.length} pauses: ${a.pausesSec.join(", ")}s`],
  [`${slug} narration fits ${budget}s budget`, projected <= budget, `projected ${projected}s for ${epWords} words`],
];
const pass = checks.every((c) => c[1]);
fs.writeFileSync(path.join(outDir, "latest.json"), JSON.stringify({ provider: name, configHash, pass, wps, file: path.basename(file), at: new Date().toISOString(), analysis: a, projected }, null, 2));
console.log(`provider=${name} config=${configHash}  file=${path.relative(process.cwd(), file)}`);
for (const [n, ok, d] of checks) console.log(`${ok ? "✓" : "✗"} ${n} — ${d}`);
console.log(pass ? "✓ voice test passed — listen to the file, then run: npm run narrate -- " + slug : "✗ voice test failed — adjust config/narration.json (voiceSettings / provider) or the script, then re-run");
process.exit(pass ? 0 : 1);
