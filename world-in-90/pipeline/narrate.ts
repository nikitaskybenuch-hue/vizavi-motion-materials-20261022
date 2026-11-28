/**
 * Stage 7: generate narration clips (one per segment) via the ElevenLabs REST API.
 * Needs ELEVENLABS_API_KEY. Writes episodes/<slug>/audio/raw/<id>.mp3 (skips existing -> no repeat spend).
 * (Alternative used for episode 1: clips generated through the ElevenLabs connector and dropped into audio/raw/.)
 * NOTE: this script is untested in the build sandbox (API host not reachable there).
 */
import fs from "node:fs";
import path from "node:path";
const slug = process.argv[2] ?? "d-day";
const dir = path.resolve("episodes", slug);
const ep = JSON.parse(fs.readFileSync(path.join(dir, "episode.json"), "utf8"));
const key = process.env.ELEVENLABS_API_KEY; if (!key) { console.error("Set ELEVENLABS_API_KEY"); process.exit(1); }
const raw = path.join(dir, "audio", "raw"); fs.mkdirSync(raw, { recursive: true });
for (const n of ep.narration) {
  const out = path.join(raw, `${n.id}.mp3`);
  if (fs.existsSync(out)) { console.log("skip", n.id); continue; }
  const res = await fetch(`https://api.elevenlabs.io/v1/text-to-speech/${ep.meta.voice.voiceId}?output_format=mp3_44100_128`, {
    method: "POST", headers: { "xi-api-key": key, "content-type": "application/json" },
    body: JSON.stringify({ text: n.text, model_id: ep.meta.voice.model }),
  });
  if (!res.ok) throw new Error(`${n.id}: ${res.status} ${await res.text()}`);
  fs.writeFileSync(out, Buffer.from(await res.arrayBuffer())); console.log("✓", n.id);
}
