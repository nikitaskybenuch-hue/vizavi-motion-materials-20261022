import { spawnSync } from "node:child_process";
const run = (cmd: string, args: string[]) => spawnSync(cmd, args, { encoding: "utf8", maxBuffer: 1 << 26 });
export function analyzeAudio(file: string) {
  const dur = parseFloat(run("ffprobe", ["-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", file]).stdout.trim());
  const sil = run("ffmpeg", ["-hide_banner", "-i", file, "-af", "silencedetect=noise=-40dB:d=0.12", "-f", "null", "-"]).stderr;
  const starts = [...sil.matchAll(/silence_start: ([\d.]+)/g)].map((m) => +m[1]);
  const ends = [...sil.matchAll(/silence_end: ([\d.]+) \| silence_duration: ([\d.]+)/g)].map((m) => ({ end: +m[1], dur: +m[2] }));
  const lead = starts.length && starts[0] < 0.05 && ends.length ? ends[0].end : 0;
  const lastStart = starts.at(-1) ?? dur; const trail = ends.length === starts.length - 1 || ends.at(-1)?.end === undefined ? Math.max(0, dur - lastStart) : 0;
  const pauses = ends.filter((e) => e.end - e.dur > 0.15 && e.end < dur - 0.05).map((e) => +e.dur.toFixed(2));
  const ln = run("ffmpeg", ["-hide_banner", "-i", file, "-af", "loudnorm=print_format=json", "-f", "null", "-"]).stderr.match(/\{[\s\S]*\}/);
  const L = ln ? JSON.parse(ln[0]) : {};
  return { durationSec: +dur.toFixed(2), leadSilenceSec: +lead.toFixed(2), trailSilenceSec: +trail.toFixed(2), pausesSec: pauses, loudnessLUFS: +parseFloat(L.input_i ?? "NaN").toFixed(1), truePeakDb: +parseFloat(L.input_tp ?? "NaN").toFixed(1) };
}
