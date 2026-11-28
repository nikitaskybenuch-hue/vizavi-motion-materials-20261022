/**
 * Stages 7-9: narration placement, music/SFX synthesis, mixing.
 * Expects (optional) narration clips at episodes/<slug>/audio/raw/<segmentId>.mp3|wav
 * Usage: tsx pipeline/audio.ts d-day
 */
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";

const slug = process.argv[2] ?? "d-day";
const dir = path.resolve("episodes", slug);
const audioDir = path.join(dir, "audio");
const rawDir = path.join(audioDir, "raw");
const ep = JSON.parse(fs.readFileSync(path.join(dir, "episode.json"), "utf8"));
const sh = (cmd: string, args: string[]) => execFileSync(cmd, args, { stdio: ["ignore", "pipe", "pipe"] }).toString();
const probe = (f: string) => parseFloat(sh("ffprobe", ["-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f]).trim());

const clipFor = (id: string) => ["mp3", "wav", "m4a"].map((e) => path.join(rawDir, `${id}.${e}`)).find(fs.existsSync);
const clips = ep.narration.map((n: any) => ({ id: n.id, file: clipFor(n.id) }));
const haveAll = clips.every((c: any) => c.file);

if (haveAll) {
  // Trim each clip to its speech. With provider word timestamps the cut is exact and the per-word times
  // are stored (relative to the trimmed clip) for frame-accurate subtitles; otherwise silence-trim + proportional timing.
  const measured: Record<string, number> = {}; const words: Record<string, any[]> = {};
  fs.mkdirSync(path.join(audioDir, "trimmed"), { recursive: true });
  for (const c of clips) {
    const out = path.join(audioDir, "trimmed", `${c.id}.wav`);
    const wf = path.join(rawDir, `${c.id}.words.json`);
    if (fs.existsSync(wf)) {
      const w = JSON.parse(fs.readFileSync(wf, "utf8")); const lead = Math.max(0, w[0].start - 0.04); const end = w[w.length - 1].end + 0.12;
      sh("ffmpeg", ["-y", "-i", c.file, "-ss", String(lead), "-t", String(end - lead), "-ar", "44100", "-ac", "1", out]);
      measured[c.id] = probe(out); words[c.id] = w.map((x: any) => ({ w: x.w, start: Math.max(0, x.start - lead), end: x.end - lead }));
    } else {
      sh("ffmpeg", ["-y", "-i", c.file, "-af", "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.05,areverse,silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.08,areverse", "-ar", "44100", "-ac", "1", out]);
      measured[c.id] = probe(out);
    }
  }
  fs.writeFileSync(path.join(audioDir, "timings.json"), JSON.stringify({ clips: measured, words, narrationFile: "narration.wav" }, null, 1));
} else {
  console.warn(`⚠ narration clips missing (${clips.filter((c: any) => !c.file).map((c: any) => c.id).join(", ")}) — building a MUSIC + SFX ONLY preview mix`);
  const tp = path.join(audioDir, "timings.json");
  if (fs.existsSync(tp)) fs.unlinkSync(tp);
}
sh("npx", ["tsx", "pipeline/build-episode.ts", slug]);
const resolved = JSON.parse(fs.readFileSync(path.join(dir, "build", "resolved.json"), "utf8"));
sh("python3", ["pipeline/synth_audio.py", path.join(dir, "build", "resolved.json"), audioDir]);

const T = resolved.meta.durationSec;
const mixOut = path.join(audioDir, "mix.wav");
if (haveAll) {
  // place each trimmed clip at its start time (tempo-adjusted if needed)
  const inputs: string[] = []; const filt: string[] = [];
  resolved.segments.forEach((s: any, i: number) => {
    inputs.push("-i", path.join(audioDir, "trimmed", `${s.id}.wav`));
    const tempo = resolved.tempo > 1.0001 ? `atempo=${resolved.tempo.toFixed(4)},` : "";
    filt.push(`[${i}:a]${tempo}adelay=${Math.round(s.startSec * 1000)}|${Math.round(s.startSec * 1000)}[a${i}]`);
  });
  const labels = resolved.segments.map((_: any, i: number) => `[a${i}]`).join("");
  filt.push(`${labels}amix=inputs=${resolved.segments.length}:normalize=0,apad=whole_dur=${T},atrim=0:${T},aformat=channel_layouts=stereo[narr]`);
  sh("ffmpeg", ["-y", ...inputs, "-filter_complex", filt.join(";"), "-map", "[narr]", "-ar", "44100", path.join(audioDir, "narration.wav")]);
  // duck music under narration, add sfx, loudness-normalise to -14 LUFS (short-form platforms)
  const fc = [
    "[0:a]asplit=2[nar][nsc]", "[1:a]volume=0.9[mus]", "[2:a]volume=0.8[sfx]",
    "[mus][nsc]sidechaincompress=threshold=0.02:ratio=9:attack=40:release=600:makeup=1[musd]",
    "[nar]acompressor=threshold=-18dB:ratio=3:attack=10:release=120,highpass=f=70,volume=1.15[narc]",
    "[narc][musd][sfx]amix=inputs=3:normalize=0:duration=longest[m]",
    "[m]alimiter=limit=0.95,loudnorm=I=-14:TP=-1.5:LRA=9[out]",
  ].join(";");
  sh("ffmpeg", ["-y", "-i", path.join(audioDir, "narration.wav"), "-i", path.join(audioDir, "music.wav"), "-i", path.join(audioDir, "sfx.wav"), "-filter_complex", fc, "-map", "[out]", "-t", String(T), "-ar", "44100", mixOut]);
} else {
  const fc = "[0:a]volume=1.0[mus];[1:a]volume=0.8[sfx];[mus][sfx]amix=inputs=2:normalize=0[m];[m]alimiter=limit=0.95,loudnorm=I=-16:TP=-1.5:LRA=9[out]";
  sh("ffmpeg", ["-y", "-i", path.join(audioDir, "music.wav"), "-i", path.join(audioDir, "sfx.wav"), "-filter_complex", fc, "-map", "[out]", "-t", String(T), "-ar", "44100", mixOut]);
}
const stats = sh("ffmpeg", ["-hide_banner", "-i", mixOut, "-af", "volumedetect", "-f", "null", "-"]);
console.log(`✓ mix.wav (${haveAll ? "with narration" : "music+sfx only — NO NARRATION"})`, (stats.match(/mean_volume.*|max_volume.*/g) ?? []).join(" | "));
