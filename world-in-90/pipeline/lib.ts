import fs from "node:fs";
import path from "node:path";
import { bundle } from "@remotion/bundler";
import { selectComposition, renderStill, renderMedia } from "@remotion/renderer";

export function findChrome(): string | undefined {
  if (process.env.BROWSER_EXECUTABLE) return process.env.BROWSER_EXECUTABLE;
  const base = "/opt/pw-browsers";
  if (fs.existsSync(base)) {
    for (const d of fs.readdirSync(base).filter((x) => x.startsWith("chromium_headless_shell"))) {
      const p = path.join(base, d, "chrome-headless-shell-linux64", "chrome-headless-shell");
      if (fs.existsSync(p)) return p;
    }
  }
  return undefined; // let Remotion download its own
}
export const chromeOptions = { gl: "angle" as const, enableMultiProcessOnLinux: true };

export async function makeBundle(slug: string) {
  // public dir = episodes/<slug>/public-bundle (holds mix.wav so staticFile works)
  const publicDir = path.resolve("episodes", slug, "public");
  fs.mkdirSync(publicDir, { recursive: true });
  return bundle({ entryPoint: path.resolve("src/index.ts"), publicDir: path.resolve("public-root") });
}
export { selectComposition, renderStill, renderMedia };
