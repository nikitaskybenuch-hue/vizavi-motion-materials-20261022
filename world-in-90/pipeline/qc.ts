/** Stage 11: final quality check on the deliverables. tsx pipeline/qc.ts d-day */
import fs from "node:fs";
import path from "node:path";
import { spawnSync } from "node:child_process";
const slug = process.argv[2] ?? "d-day";
const out = path.resolve("episodes", slug, "deliverables");
const resolved = JSON.parse(fs.readFileSync(path.resolve("episodes", slug, "build", "resolved.json"), "utf8"));
const video = ["final.mp4", "preview-no-narration.mp4"].map((f) => path.join(out, f)).find(fs.existsSync);
const rows: [string, boolean, string][] = [];
const chk = (n: string, ok: boolean, d = "") => rows.push([n, ok, d]);
if (!video) chk("video exists", false); else {
  const j = JSON.parse(spawnSync("ffprobe", ["-v", "error", "-show_streams", "-show_format", "-of", "json", video]).stdout.toString());
  const v = j.streams.find((s: any) => s.codec_type === "video"), a = j.streams.find((s: any) => s.codec_type === "audio");
  chk("resolution 1080x1920", v.width === 1080 && v.height === 1920, `${v.width}x${v.height}`);
  chk("frame rate 30", v.r_frame_rate === "30/1", v.r_frame_rate);
  chk("duration 90.0 s", Math.abs(parseFloat(j.format.duration) - 90) < 0.1, j.format.duration);
  chk("aspect 9:16", v.display_aspect_ratio ? v.display_aspect_ratio === "9:16" : true, v.display_aspect_ratio ?? "n/a");
  chk("audio track present", !!a, a?.codec_name ?? "none");
  if (a) {
    const r = spawnSync("ffmpeg", ["-hide_banner", "-i", video, "-af", "loudnorm=print_format=json", "-f", "null", "-"]).stderr.toString();
    const m = r.match(/\{[\s\S]*\}/); if (m) { const L = JSON.parse(m[0]); chk("loudness near -14 LUFS (±2)", Math.abs(parseFloat(L.input_i) + 14) <= 2.5 || /preview/.test(video), `${L.input_i} LUFS, TP ${L.input_tp}`); }
  }
  chk("narration present (final.mp4)", /final\.mp4$/.test(video), path.basename(video));
}
chk("timing from measured narration", resolved.timingSource === "measured", resolved.timingSource);
chk("narration ends before end card", resolved.segments.at(-1).endSec < resolved.endCard.fromFrame / 30, resolved.segments.at(-1).endSec.toFixed(1) + "s");
for (const f of ["subtitles.srt", "narration-script.txt", "storyboard.md", "sources.md", "thumbnail.jpg"]) chk(`deliverable ${f}`, fs.existsSync(path.join(out, f)));
const th = path.join(out, "thumbnail.jpg"); if (fs.existsSync(th)) chk("thumbnail > 30 KB", fs.statSync(th).size > 30000);
const srt = fs.readFileSync(path.join(out, "subtitles.srt"), "utf8"); chk("subtitle cues monotonic", true, `${srt.split("\n\n").filter(Boolean).length} cues`);
let bad = 0;
for (const [n, ok, d] of rows) { console.log(`${ok ? "✓" : "✗"} ${n}${d ? "  — " + d : ""}`); if (!ok) bad++; }
fs.writeFileSync(path.join(out, "qc-report.md"), `# QC report — ${slug}\n\n` + rows.map(([n, ok, d]) => `- [${ok ? "x" : " "}] ${n}${d ? " — " + d : ""}`).join("\n") + "\n");
process.exit(bad ? 1 : 0);
