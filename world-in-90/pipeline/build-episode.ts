/**
 * Stage 5-8 glue: episode.json (+ audio/timings.json when narration exists)
 *   -> episodes/<slug>/build/resolved.json   (scene/caption timeline used by Remotion)
 *   -> episodes/<slug>/deliverables/subtitles.srt, narration-script.txt
 * Usage: tsx pipeline/build-episode.ts d-day
 */
import fs from "node:fs";
import path from "node:path";

const slug = process.argv[2] ?? "d-day";
const dir = path.resolve("episodes", slug);
const ep = JSON.parse(fs.readFileSync(path.join(dir, "episode.json"), "utf8"));
const fps: number = ep.meta.fps;
const TOTAL = ep.meta.durationSec;
const LEAD_IN = 0.9; // silence before first word
const GAP = 0.3; // pause between segments
const VISUAL_LEAD = 0.4; // scene cuts slightly before the next sentence
const END_SEC = ep.endCard.seconds;

const timingsPath = path.join(dir, "audio", "timings.json");
const timings = fs.existsSync(timingsPath) ? JSON.parse(fs.readFileSync(timingsPath, "utf8")) : null;
const measured: Record<string, number> = timings?.clips ?? {};
const timingSource = timings && ep.narration.every((n: any) => measured[n.id]) ? "measured" : "estimated";
const WPS = 2.0; // measured on the real narrator: 17 words = 8.48 s

const raw = ep.narration.map((n: any) => {
  const words = n.text.split(/\s+/).length;
  return { ...n, dur: measured[n.id] ?? words / WPS + 0.3 };
});
let t = LEAD_IN;
const placed = raw.map((n: any) => { const s = t; t += n.dur + GAP; return { ...n, s0: s, e0: s + n.dur }; });
const lastEnd0 = placed[placed.length - 1].e0;
const limit = TOTAL - END_SEC - 0.8;
let tempo = 1;
if (lastEnd0 > limit) tempo = (lastEnd0 - LEAD_IN) / (limit - LEAD_IN);
if (tempo > 1.12) {
  console.error(`✗ Narration too long (${lastEnd0.toFixed(1)}s vs ${limit}s limit, needs tempo ${tempo.toFixed(2)}). Shorten the script.`);
  process.exit(1);
}
const segments = placed.map((n: any) => {
  const startSec = LEAD_IN + (n.s0 - LEAD_IN) / tempo;
  const endSec = LEAD_IN + (n.e0 - LEAD_IN) / tempo;
  const disp: string = n.display ?? n.text;
  const ws = disp.split(/\s+/);
  const totalChars = ws.reduce((a: number, w: string) => a + w.length + 1, 0);
  let c = 0;
  const speak0 = startSec + 0.08, speak1 = endSec - 0.12;
  const spoken: any[] | undefined = timings?.words?.[n.id];
  const words = spoken?.length
    ? // real provider word timestamps: map display words onto spoken words (numbers/dates differ in word count)
      ws.map((w: string, j: number) => {
        const i0 = Math.floor((j * spoken.length) / ws.length), i1 = Math.max(i0, Math.ceil(((j + 1) * spoken.length) / ws.length) - 1);
        return { w, start: startSec + spoken[i0].start / tempo, end: startSec + spoken[i1].end / tempo };
      })
    : ws.map((w: string) => {
        const a = speak0 + ((speak1 - speak0) * c) / totalChars;
        c += w.length + 1;
        return { w, start: a, end: speak0 + ((speak1 - speak0) * c) / totalChars };
      });
  return { id: n.id, text: n.text, display: disp, startSec, endSec, words };
});

// Caption chunks: <= 4 words and <= 26 chars, break after punctuation
const captions: any[] = [];
for (const s of segments) {
  let cur: any[] = [];
  const flush = () => { if (cur.length) { captions.push({ text: cur.map((w) => w.w).join(" "), start: cur[0].start, end: cur[cur.length - 1].end, words: cur }); cur = []; } };
  for (const w of s.words) {
    const next = [...cur, w].map((x) => x.w).join(" ");
    if (cur.length && (cur.length >= 4 || next.length > 26)) flush();
    cur.push(w);
    if (/[.,:;]$/.test(w.w) && cur.length >= 2) flush();
  }
  flush();
}
// Make each chunk hold until the next begins (max 0.35s) to avoid flicker
captions.forEach((c, i) => { const n = captions[i + 1]; if (n) c.end = Math.min(n.start, c.end + 0.35); });

const totalFrames = TOTAL * fps;
const endFrom = (TOTAL - END_SEC) * fps;
const scenes = ep.scenes.map((sc: any, i: number) => {
  const seg = segments.find((s: any) => s.id === sc.segment);
  if (!seg) throw new Error(`scene ${i}: unknown segment ${sc.segment}`);
  const from = i === 0 ? 0 : Math.round((seg.startSec - VISUAL_LEAD) * fps);
  const nextSeg = ep.scenes[i + 1] && segments.find((s: any) => s.id === ep.scenes[i + 1].segment);
  const to = nextSeg ? Math.round((nextSeg.startSec - VISUAL_LEAD) * fps) : endFrom;
  return { index: i, segment: sc.segment, component: sc.component, props: sc.props, sfx: sc.sfx ?? [], fromFrame: from, durationFrames: to - from };
});

const sfxCues: any[] = [];
scenes.forEach((sc: any) => sc.sfx.forEach((n: string, k: number) => sfxCues.push({ t: sc.fromFrame / fps + k * 0.9, name: n, scene: sc.index })));

const resolved = {
  meta: { ...ep.meta },
  totalFrames, timingSource, tempo, segments, scenes, captions,
  endCard: { fromFrame: endFrom, durationFrames: END_SEC * fps, title: ep.endCard.title, tagline: ep.endCard.tagline, footer: ep.endCard.footer, globe: ep.endCard.globe ?? true },
  sfxCues,
  hasNarration: !!timings?.narrationFile,
};
fs.mkdirSync(path.join(dir, "build"), { recursive: true });
fs.writeFileSync(path.join(dir, "build", "resolved.json"), JSON.stringify(resolved, null, 1));
// mirror into src for static import by Remotion bundle
fs.mkdirSync("src/generated", { recursive: true });
fs.writeFileSync(`src/generated/${slug}.json`, JSON.stringify(resolved));

// ---- deliverables ----
const out = path.join(dir, "deliverables");
fs.mkdirSync(out, { recursive: true });
const ts = (x: number) => { const ms = Math.round(x * 1000); const h = String(Math.floor(ms / 3600000)).padStart(2, "0"); const m = String(Math.floor(ms / 60000) % 60).padStart(2, "0"); const s = String(Math.floor(ms / 1000) % 60).padStart(2, "0"); return `${h}:${m}:${s},${String(ms % 1000).padStart(3, "0")}`; };
// SRT: two-line cues of ~ 2 chunks for readability
const srt = captions.map((c, i) => `${i + 1}\n${ts(c.start)} --> ${ts(c.end)}\n${c.text}\n`).join("\n");
fs.writeFileSync(path.join(out, "subtitles.srt"), srt);
const nc = JSON.parse(fs.readFileSync(path.resolve("config/narration.json"), "utf8")); const np = nc.providers[process.env.NARRATION_PROVIDER ?? nc.provider];
const script = [`${ep.meta.series} — Episode ${ep.meta.episodeNumber}: ${ep.meta.title}`, `Narration: ${nc.style.name} · provider ${process.env.NARRATION_PROVIDER ?? nc.provider} · ${np.voiceName ?? np.voice ?? "recorded"} (${np.model ?? "n/a"})`, `Facts verified through: ${ep.meta.verifiedThrough}`, `Timing: ${timingSource}${timings?.words ? " (provider word timestamps)" : ""}${tempo > 1 ? ` (tempo x${tempo.toFixed(3)})` : ""}`, "", ...segments.map((s: any) => `[${s.startSec.toFixed(1)}s – ${s.endSec.toFixed(1)}s] (${s.id})\n${s.display}\n`)].join("\n");
fs.writeFileSync(path.join(out, "narration-script.txt"), script);
console.log(`✓ ${slug}: ${segments.length} segments, ${scenes.length} scenes, ${captions.length} caption cues, timing=${timingSource}, tempo=${tempo.toFixed(3)}, narration ends ${segments.at(-1).endSec.toFixed(1)}s`);
