/** Generates storyboard.md and sources.md from episode.json + resolved timeline. tsx pipeline/docs-gen.ts d-day */
import fs from "node:fs";
import path from "node:path";
const slug = process.argv[2] ?? "d-day";
const dir = path.resolve("episodes", slug);
const ep = JSON.parse(fs.readFileSync(path.join(dir, "episode.json"), "utf8"));
const r = JSON.parse(fs.readFileSync(path.join(dir, "build", "resolved.json"), "utf8"));
const out = path.join(dir, "deliverables"); fs.mkdirSync(out, { recursive: true });
const desc: Record<string, string> = {
  GlobeFocus: "3D Earth (Natural Earth coastlines, no modern borders) with atmospheric glow; camera pushes in on the focus region; pulsing markers.",
  RegionMap: "Tilted 3D map plane with animated arrows / zones / paradrop particles; slow dolly; volumetric dust + fog.",
  AtmosphereTimeline: "Mood scene (storm / dawn coast / warm night) in 3D with an animated timeline rail.",
  StatBars: "3D columns rising on a grid; estimate ranges drawn as translucent boxes with an 'estimate' tag.",
};
let sb = `# Storyboard — ${ep.meta.title}\n\n${ep.meta.series} · ${r.meta.width}x${r.meta.height} · ${r.meta.fps} fps · 90 s · timing: **${r.timingSource}**\n\n`;
sb += `| # | Time | Scene | Visual treatment | Narration | On-screen text | SFX |\n|---|---|---|---|---|---|---|\n`;
r.scenes.forEach((s: any, i: number) => {
  const seg = r.segments.find((x: any) => x.id === s.segment);
  const p = s.props; const txt = [p.kicker, p.title, p.subtitle, p.stat && `${p.stat.prefix ?? ""}${p.stat.static ? "" : p.stat.value} ${p.stat.label}`, ...(p.events ?? []).map((e: any) => `${e.date}: ${e.label}`), ...(p.timeline ?? []).map((e: any) => `${e.date}: ${e.label}`), ...(p.bars ?? []).map((b: any) => `${b.label} ${b.display} (${b.tag})`)].filter(Boolean).join(" · ");
  sb += `| ${i + 1} | ${(s.fromFrame / 30).toFixed(1)}–${((s.fromFrame + s.durationFrames) / 30).toFixed(1)} s | ${s.component} | ${desc[s.component] ?? ""} | ${seg.display} | ${txt} | ${s.sfx.join(", ")} |\n`;
});
sb += `| end | ${(r.endCard.fromFrame / 30).toFixed(1)}–90 s | EndCard | Globe slow rotation + channel sign-off | — | ${r.endCard.title} · ${r.endCard.tagline} | — |\n`;
fs.writeFileSync(path.join(out, "storyboard.md"), sb);

const nc = JSON.parse(fs.readFileSync(path.resolve("config/narration.json"), "utf8")); const NP = process.env.NARRATION_PROVIDER ?? nc.provider; const npc = nc.providers[NP]; const NV = `“${npc.voiceName ?? npc.voice ?? "recorded clips"}” (${npc.model ?? "n/a"})`;
const src = new Map(ep.sources.map((s: any) => [s.id, s]));
let md = `# Sources & fact-check — ${ep.meta.title}\n\nFacts verified through: **${ep.meta.verifiedThrough}** · Ongoing conflict: ${ep.meta.ongoingConflict ? "yes" : "no"}\n\n## Fact-check log\n\n`;
for (const f of ep.factCheck) md += `- **${f.status.toUpperCase()}** — ${f.claim}\n  - Sources: ${f.sources.map((id: string) => (src.get(id) as any).publisher).join("; ")}${f.note ? `\n  - Note: ${f.note}` : ""}\n`;
md += `\n## Source list\n\n`;
for (const s of ep.sources as any[]) md += `- [${s.id}] ${s.title} — ${s.publisher} (${s.type}). ${s.url}  \n  Accessed ${s.accessed}${s.via ? ` · ${s.via}` : ""}\n`;
md += `\n## Asset licensing\n\n- Music and sound effects: procedurally synthesised for this project (pipeline/synth_audio.py) — original, no third-party samples.\n- Maps: Natural Earth (public domain) via world-atlas. Coastlines only; no political borders are drawn to avoid anachronistic borders.\n- Narration: text-to-speech via provider “${NP}” (config/narration.json), voice ${NV}. Check the provider plan's commercial-use terms before monetising.\n- Historical photographs: none used in this episode (no licensed photos could be verified/downloaded). No fabricated footage is presented as real.\n- Fonts: Inter (SIL OFL) and Bitstream Charter / DejaVu Serif (free licences).\n`;
fs.writeFileSync(path.join(out, "sources.md"), md);
fs.writeFileSync(path.join(out, "sources.json"), JSON.stringify({ verifiedThrough: ep.meta.verifiedThrough, sources: ep.sources, factCheck: ep.factCheck }, null, 2));
console.log("✓ storyboard.md, sources.md, sources.json");
