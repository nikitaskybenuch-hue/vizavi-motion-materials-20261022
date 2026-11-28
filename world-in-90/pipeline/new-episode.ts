/** Scaffold a new episode: tsx pipeline/new-episode.ts <slug> "<Title>" */
import fs from "node:fs";
import path from "node:path";
const [slug, title = "Untitled"] = process.argv.slice(2);
if (!slug) { console.error('usage: npm run new -- <slug> "<Title>"'); process.exit(1); }
const dir = path.resolve("episodes", slug);
if (fs.existsSync(dir)) { console.error("episode exists"); process.exit(1); }
fs.mkdirSync(dir, { recursive: true });
const tpl = JSON.parse(fs.readFileSync(path.resolve("episodes", "template", "episode.json"), "utf8"));
tpl.meta.slug = slug; tpl.meta.id = `ep-${slug}`; tpl.meta.title = title;
fs.writeFileSync(path.join(dir, "episode.json"), JSON.stringify(tpl, null, 2));
const reg = path.resolve("episodes", "registry.ts");
let s = fs.readFileSync(reg, "utf8");
s = s.replace(/(import dday from[^\n]*\n)/, `$1import ${slug.replace(/-/g, "_")} from "../src/generated/${slug}.json";\n`);
s = s.replace(/\n\];\s*$/, `\n  { slug: "${slug}", resolved: ${slug.replace(/-/g, "_")} as unknown as Resolved, thumbnail: { line1: "${title.toUpperCase()}", line2: "", sceneIndex: 0, frame: 120 } },\n];\n`);
fs.writeFileSync(reg, s);
console.log(`Created episodes/${slug}/episode.json — now: research → script → npm run build:episode -- ${slug}`);
