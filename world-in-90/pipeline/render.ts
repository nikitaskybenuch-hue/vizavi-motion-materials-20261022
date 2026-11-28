/** Stage 10: render silent video with Remotion (WebGL via ANGLE/SwiftShader), then mux the mix. tsx pipeline/render.ts d-day [--concurrency=4] */
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";
import { chromeOptions, findChrome, makeBundle, renderMedia, selectComposition } from "./lib";

const slug = process.argv[2] ?? "d-day";
const noCaptions = process.argv.includes("--no-captions");
const inputProps = noCaptions ? { captions: false } : {};
const conc = Number((process.argv.find((a) => a.startsWith("--concurrency=")) ?? "--concurrency=4").split("=")[1]);
const dir = path.resolve("episodes", slug);
const out = path.join(dir, "deliverables"); fs.mkdirSync(out, { recursive: true });
fs.mkdirSync("public-root", { recursive: true });
const serveUrl = await makeBundle(slug);
const browserExecutable = findChrome();
const composition = await selectComposition({ serveUrl, id: slug, inputProps, browserExecutable, chromiumOptions: chromeOptions } as any);
if (composition.durationInFrames !== 2700 || composition.width !== 1080 || composition.height !== 1920 || composition.fps !== 30) throw new Error("Composition spec mismatch (need 2700f @30fps, 1080x1920)");
const silent = path.join(dir, "build", noCaptions ? "silent-nocap.mp4" : "silent.mp4");
let last = -1;
await renderMedia({
  composition, serveUrl, inputProps, codec: "h264", outputLocation: silent, browserExecutable, chromiumOptions: chromeOptions,
  concurrency: conc, timeoutInMilliseconds: 240000, muted: true, crf: 18, pixelFormat: "yuv420p",
  onProgress: ({ progress }: { progress: number }) => { const p = Math.floor(progress * 100); if (p % 5 === 0 && p !== last) { last = p; console.log(`render ${p}%`); } },
} as any);
const mix = path.join(dir, "audio", "mix.wav");
const hasNarr = fs.existsSync(path.join(dir, "audio", "timings.json"));
const final = path.join(out, (hasNarr ? "final" : "preview-no-narration") + (noCaptions ? "-no-subtitles" : "") + ".mp4");
execFileSync("ffmpeg", ["-y", "-i", silent, "-i", mix, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", final], { stdio: "ignore" });
console.log("✓", final);
