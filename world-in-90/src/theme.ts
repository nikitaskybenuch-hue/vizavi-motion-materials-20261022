export const C = {
  bg: "#05080d", navy: "#0a1424", sea: "#0b1a2e", land: "#2a3326", landEdge: "#8fa57a",
  ink: "#f2efe6", dim: "#a9b0b8", amber: "#f2b15a", cyan: "#6cc7ff", red: "#ff6b5e", us: "#6cc7ff", uk: "#f2b15a", ca: "#ff7a6b",
};
export const FONT_SANS = `"Inter", "DejaVu Sans", sans-serif`;
export const FONT_SERIF = `"Bitstream Charter", "DejaVu Serif", Georgia, serif`;
// Safe zones for TikTok / Reels / Shorts UI (px, 1080x1920)
export const SAFE = { top: 150, bottom: 400, left: 64, right: 140 };
export const ease = (t: number) => (t < 0 ? 0 : t > 1 ? 1 : t * t * (3 - 2 * t));
export const easeOut = (t: number) => 1 - Math.pow(1 - Math.min(1, Math.max(0, t)), 3);
export const clamp01 = (t: number) => Math.min(1, Math.max(0, t));
export function rng(seed: number) { let s = seed >>> 0; return () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296); }
