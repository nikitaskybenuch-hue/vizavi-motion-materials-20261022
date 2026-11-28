/** Thumbnail: a still from the thumb-mode composition. tsx pipeline/thumbnail.ts d-day */
import fs from "node:fs";
import path from "node:path";
import { chromeOptions, findChrome, makeBundle, renderStill, selectComposition } from "./lib";
const slug = process.argv[2] ?? "d-day";
const dir = path.resolve("episodes", slug, "deliverables"); fs.mkdirSync(dir, { recursive: true });
fs.mkdirSync("public-root", { recursive: true });
const { EPISODES } = await import("../episodes/registry");
const ep = EPISODES.find((e) => e.slug === slug)!;
const serveUrl = await makeBundle(slug);
const browserExecutable = findChrome();
const composition = await selectComposition({ serveUrl, id: `${slug}-thumb`, browserExecutable, chromiumOptions: chromeOptions } as any);
const sc = ep.resolved.scenes[ep.thumbnail.sceneIndex];
const frame = sc.fromFrame + ep.thumbnail.frame;
await renderStill({ composition, serveUrl, frame, output: path.join(dir, "thumbnail.jpg"), imageFormat: "jpeg", jpegQuality: 92, scale: 1, browserExecutable, chromiumOptions: chromeOptions } as any);
console.log("✓ thumbnail.jpg (frame", frame, ")");
