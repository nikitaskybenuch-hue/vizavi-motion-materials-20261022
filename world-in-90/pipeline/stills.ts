/** Dev helper: render stills at given frames. tsx pipeline/stills.ts d-day outDir 90 424 660 */
import path from "node:path";
import fs from "node:fs";
import { chromeOptions, findChrome, makeBundle, renderStill, selectComposition } from "./lib";
const [slug, outDir, ...frames] = process.argv.slice(2);
fs.mkdirSync(outDir, { recursive: true });
fs.mkdirSync("public-root", { recursive: true });
const serveUrl = await makeBundle(slug);
const browserExecutable = findChrome();
const composition = await selectComposition({ serveUrl, id: slug, browserExecutable, chromeMode: "headless-shell", chromiumOptions: chromeOptions } as any);
for (const f of frames) {
  await renderStill({ composition, serveUrl, frame: Number(f), output: path.join(outDir, `f${String(f).padStart(4, "0")}.png`), browserExecutable, chromiumOptions: chromeOptions, imageFormat: "png" } as any);
  console.log("still", f);
}
