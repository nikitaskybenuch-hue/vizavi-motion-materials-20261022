import * as THREE from "three";
import { feature } from "topojson-client";
import { geoMercator, geoEquirectangular, geoPath, geoContains } from "d3-geo";
// Natural Earth land (public domain) — coastlines only; modern political borders are deliberately NOT drawn
import land50 from "world-atlas/land-50m.json";
import land10 from "world-atlas/land-10m.json";
import countries50 from "world-atlas/countries-50m.json";

const l50: any = feature(land50 as any, (land50 as any).objects.land);
const l10: any = feature(land10 as any, (land10 as any).objects.land);
const ctry: any = feature(countries50 as any, (countries50 as any).objects.countries);
const cache = new Map<string, any>();
const memo = <T,>(k: string, f: () => T): T => { if (!cache.has(k)) cache.set(k, f()); return cache.get(k); };

export const PLANE = 16;
export const TEX = 3072;
const K = PLANE / 10; // halfWidthDeg is specified for a 10-unit plane; the plane is larger so edges stay out of frame

export function makeRegion(center: { lat: number; lon: number }, halfWidthDeg: number) {
  const scale = (TEX / 2) / ((halfWidthDeg * K * Math.PI) / 180);
  const proj = geoMercator().center([center.lon, center.lat]).scale(scale).translate([TEX / 2, TEX / 2]);
  /** lon/lat -> world position on the map plane (XZ, y up) */
  const toWorld = (lat: number, lon: number, y = 0): [number, number, number] => {
    const p = proj([lon, lat])!;
    return [(p[0] / TEX - 0.5) * PLANE, y, (p[1] / TEX - 0.5) * PLANE];
  };
  return { proj, toWorld };
}

export type MapStyle = { night?: boolean; dim?: number; highlight?: string[] };
export function regionTexture(center: { lat: number; lon: number }, halfWidthDeg: number, style: MapStyle = {}) {
  return memo(`region:${center.lat},${center.lon},${halfWidthDeg},${style.night},${style.dim},${(style.highlight ?? []).join("|")}`, () => {
    const { proj } = makeRegion(center, halfWidthDeg);
    const cv = document.createElement("canvas");
    cv.width = cv.height = TEX;
    const g = cv.getContext("2d")!;
    const dim = style.dim ?? 1;
    // sea
    const sea = g.createRadialGradient(TEX / 2, TEX / 2, 100, TEX / 2, TEX / 2, TEX * 0.75);
    sea.addColorStop(0, style.night ? "#12263d" : "#10243b"); sea.addColorStop(1, "#050a12");
    g.fillStyle = sea; g.fillRect(0, 0, TEX, TEX);
    // graticule
    g.strokeStyle = "rgba(120,170,220,0.10)"; g.lineWidth = 2;
    const step = halfWidthDeg > 3 ? 1 : halfWidthDeg > 1.2 ? 0.5 : 0.25;
    for (let lon = Math.floor(center.lon - halfWidthDeg * 3); lon < center.lon + halfWidthDeg * 3; lon += step) {
      g.beginPath(); const a = proj([lon, center.lat - 20])!, b = proj([lon, center.lat + 20])!; g.moveTo(a[0], a[1]); g.lineTo(b[0], b[1]); g.stroke();
    }
    for (let lat = Math.floor(center.lat - halfWidthDeg * 3); lat < center.lat + halfWidthDeg * 3; lat += step) {
      g.beginPath(); const a = proj([center.lon - 30, lat])!, b = proj([center.lon + 30, lat])!; g.moveTo(a[0], a[1]); g.lineTo(b[0], b[1]); g.stroke();
    }
    const path = geoPath(proj as any, g as any);
    const data = halfWidthDeg < 8 ? l10 : l50;
    // coast glow
    g.save(); g.shadowColor = "rgba(150,200,255,0.55)"; g.shadowBlur = 38; g.fillStyle = "#222c22"; g.beginPath(); path(data); g.fill(); g.restore();
    const land = g.createLinearGradient(0, 0, TEX, TEX);
    land.addColorStop(0, style.night ? "#2a3828" : "#2c3629"); land.addColorStop(1, style.night ? "#202c20" : "#222b21");
    g.fillStyle = land; g.beginPath(); path(data); g.fill();
    g.lineWidth = 5; g.strokeStyle = "rgba(190,220,165,0.9)"; g.beginPath(); path(data); g.stroke();
    if (style.highlight?.length) {
      // tint selected countries (clipped to the detailed coastline so edges stay crisp)
      const sel = ctry.features.filter((f: any) => style.highlight!.includes(f.properties.name));
      g.save(); g.beginPath(); path(data); g.clip();
      g.fillStyle = "rgba(242,177,90,0.30)"; g.beginPath(); sel.forEach((f: any) => path(f)); g.fill();
      g.strokeStyle = "rgba(255,214,150,0.95)"; g.lineWidth = 7; g.beginPath(); sel.forEach((f: any) => path(f)); g.stroke();
      g.restore();
    }
    if (dim !== 1) { g.fillStyle = `rgba(0,0,0,${1 - dim})`; g.fillRect(0, 0, TEX, TEX); }
    const tex = new THREE.CanvasTexture(cv);
    tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8;
    return tex;
  });
}

/** random points that fall on land (for abstract "light" fields) */
export function landPoints(center: { lat: number; lon: number }, halfWidthDeg: number, n: number, seed: number) {
  return memo(`lp:${center.lat},${center.lon},${halfWidthDeg},${n},${seed}`, () => {
    let s = seed >>> 0; const r = () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296);
    const out: [number, number][] = [];
    let guard = 0;
    while (out.length < n && guard++ < n * 80) {
      const lon = center.lon + (r() * 2 - 1) * halfWidthDeg * K;
      const lat = center.lat + (r() * 2 - 1) * halfWidthDeg * K * 0.75;
      if (geoContains(l10, [lon, lat])) out.push([lat, lon]);
    }
    return out;
  });
}

export function globeTexture() {
  return memo("globe", () => {
    const W = 2048, H = 1024;
    const cv = document.createElement("canvas"); cv.width = W; cv.height = H;
    const g = cv.getContext("2d")!;
    const proj = geoEquirectangular().scale(W / (2 * Math.PI)).translate([W / 2, H / 2]);
    const sea = g.createLinearGradient(0, 0, 0, H); sea.addColorStop(0, "#0d2036"); sea.addColorStop(0.5, "#10304d"); sea.addColorStop(1, "#0d2036");
    g.fillStyle = sea; g.fillRect(0, 0, W, H);
    g.strokeStyle = "rgba(130,180,230,0.16)"; g.lineWidth = 1.5;
    for (let lon = -180; lon <= 180; lon += 15) { const a = proj([lon, 90])!, b = proj([lon, -90])!; g.beginPath(); g.moveTo(a[0], a[1]); g.lineTo(b[0], b[1]); g.stroke(); }
    for (let lat = -75; lat <= 75; lat += 15) { const a = proj([-180, lat])!, b = proj([180, lat])!; g.beginPath(); g.moveTo(a[0], a[1]); g.lineTo(b[0], b[1]); g.stroke(); }
    const path = geoPath(proj as any, g as any);
    g.fillStyle = "#26301f"; g.beginPath(); path(l50); g.fill();
    g.strokeStyle = "rgba(190,220,170,0.75)"; g.lineWidth = 1.2; g.beginPath(); path(l50); g.stroke();
    const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8;
    return tex;
  });
}

/** lat/lon -> point on a unit sphere that matches three's SphereGeometry UVs */
export function spherePos(lat: number, lon: number, r = 1): [number, number, number] {
  const phi = ((lon + 180) * Math.PI) / 180, la = (lat * Math.PI) / 180;
  return [-r * Math.cos(phi) * Math.cos(la), r * Math.sin(la), r * Math.sin(phi) * Math.cos(la)];
}

export function labelTexture(text: string, opts: { color?: string; sub?: string; size?: number; weight?: number; bg?: boolean } = {}) {
  return memo(`label:${text}|${opts.sub}|${opts.color}|${opts.size}|${opts.bg}`, () => {
    const size = opts.size ?? 64;
    const cv = document.createElement("canvas");
    const g0 = cv.getContext("2d")!;
    g0.font = `${opts.weight ?? 700} ${size}px Inter, "DejaVu Sans", sans-serif`;
    const tw = Math.ceil(g0.measureText(text.split("").join(" ")).width);
    const subW = opts.sub ? Math.ceil(g0.measureText(opts.sub).width * 0.6) : 0;
    cv.width = Math.max(tw, subW) + 60; cv.height = size * (opts.sub ? 2.1 : 1.4);
    const g = cv.getContext("2d")!;
    if (opts.bg) { g.fillStyle = "rgba(5,10,18,0.72)"; g.fillRect(0, 0, cv.width, cv.height); }
    g.font = `${opts.weight ?? 700} ${size}px Inter, "DejaVu Sans", sans-serif`;
    g.textAlign = "center"; g.textBaseline = "middle";
    g.shadowColor = "rgba(0,0,0,0.9)"; g.shadowBlur = 14;
    g.fillStyle = opts.color ?? "#f2efe6";
    g.fillText(text.split("").join(" "), cv.width / 2, size * 0.72);
    if (opts.sub) { g.font = `600 ${size * 0.5}px Inter, sans-serif`; g.fillStyle = "rgba(230,230,230,0.8)"; g.fillText(opts.sub, cv.width / 2, size * 1.52); }
    const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace;
    return { tex, aspect: cv.width / cv.height };
  });
}
