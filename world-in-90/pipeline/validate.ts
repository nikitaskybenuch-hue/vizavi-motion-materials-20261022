/** Stages 2-3 gate: schema, fact-check and editorial-safety validation. tsx pipeline/validate.ts d-day */
import fs from "node:fs";
import path from "node:path";
const slug = process.argv[2] ?? "d-day";
const ep = JSON.parse(fs.readFileSync(path.resolve("episodes", slug, "episode.json"), "utf8"));
const errs: string[] = [], warns: string[] = [];
const src = new Map<string, any>(ep.sources.map((s: any) => [s.id, s]));
const facts = new Map<string, any>(ep.factCheck.map((f: any) => [f.id, f]));
const m = ep.meta;
if (m.fps !== 30 || m.width !== 1080 || m.height !== 1920 || m.durationSec !== 90) errs.push("meta must be 1080x1920, 30fps, 90s");
if (m.language !== "en") errs.push("language must be 'en'");
if (!m.verifiedThrough) errs.push("meta.verifiedThrough required");
if (m.ongoingConflict && !m.verifiedThrough) errs.push("ongoing conflict needs verifiedThrough date on screen");
for (const n of ep.narration) {
  if (!n.facts?.length) warns.push(`${n.id}: narration line has no linked facts`);
  for (const f of n.facts ?? []) if (!facts.has(f)) errs.push(`${n.id}: unknown fact ${f}`);
}
for (const f of ep.factCheck) {
  if (!["confirmed", "disputed", "estimate"].includes(f.status)) errs.push(`${f.id}: bad status`);
  if (!f.sources?.length) errs.push(`${f.id}: no sources`);
  for (const s of f.sources ?? []) if (!src.has(s)) errs.push(`${f.id}: unknown source ${s}`);
  if (f.status === "confirmed" && (f.sources ?? []).length < 2) warns.push(`${f.id}: 'confirmed' with a single source — add a second to meet the multi-source rule`);
  if (f.status !== "confirmed" && !f.note) errs.push(`${f.id}: disputed/estimate facts need a note on how they are presented`);
}
for (const s of ep.sources) { if (s.type === "pending") errs.push(`${s.id}: source still pending`); }
const text = ep.narration.map((n: any) => n.text).join(" ");
const banned = [/glorif/i, /heroic slaughter/i, /gore/i, /bloodbath/i, /\bwe won\b/i, /"[^"]{15,}"/];
for (const b of banned) if (b.test(text)) errs.push(`editorial rule: narration matches ${b}`);
if (/"[^"]{3,}"|“[^”]{3,}”/.test(text)) warns.push("narration contains a quotation: it must be a verified, sourced quote (never invented)");
const words = text.split(/\s+/).length;
if (words > 175) errs.push(`script too long (${words} words)`);
const scn = new Set(ep.scenes.map((s: any) => s.segment));
for (const n of ep.narration) if (!scn.has(n.id)) errs.push(`${n.id}: no scene`);
console.log(`words: ${words} · sources: ${ep.sources.length} · facts: ${ep.factCheck.length}`);
warns.forEach((w) => console.warn("⚠", w)); errs.forEach((e) => console.error("✗", e));
if (errs.length) process.exit(1);
console.log("✓ validation passed");
