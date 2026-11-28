import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame, useVideoConfig, spring } from "remotion";
import { C, FONT_SANS, FONT_SERIF, SAFE, easeOut, clamp01 } from "../theme";
import type { Resolved } from "../engine/types";

/** Kicker + big title block (top of frame, inside safe zone) */
export const TitleBlock: React.FC<{ kicker?: string; title?: string; subtitle?: string; delay?: number; big?: boolean; align?: "left" | "center"; titleSize?: number }> = ({ kicker, title, subtitle, delay = 6, big, align = "left", titleSize }) => {
  const f = useCurrentFrame();
  const a = easeOut((f - delay) / 16), b = easeOut((f - delay - 6) / 18), c = easeOut((f - delay - 14) / 18);
  return (
    <div style={{ position: "absolute", top: SAFE.top + 70, left: SAFE.left, right: SAFE.right, textAlign: align, fontFamily: FONT_SANS }}>
      {kicker && <div style={{ fontSize: 30, letterSpacing: 9, fontWeight: 700, color: "#ffd08a", opacity: a, textShadow: "0 2px 16px #000, 0 0 3px #000", transform: `translateY(${(1 - a) * 14}px)` }}>{kicker}</div>}
      {title && <div style={{ fontFamily: FONT_SERIF, fontWeight: 700, fontSize: titleSize ?? (big ? 190 : 92), lineHeight: 1.05, marginTop: 14, color: C.ink, opacity: b, letterSpacing: big ? 10 : 2, transform: `translateY(${(1 - b) * 22}px)`, textShadow: "0 6px 40px rgba(0,0,0,.7)" }}>{title}</div>}
      {subtitle && <div style={{ fontSize: big ? 46 : 34, marginTop: 14, color: C.dim, opacity: c, fontWeight: 500, letterSpacing: big ? 8 : 1 }}>{subtitle}</div>}
    </div>
  );
};

/** Vertical timeline rail with nodes revealed at fractions of scene duration */
export const TimelineRail: React.FC<{ events: { date: string; label: string; at: number }[]; top?: number }> = ({ events, top = 700 }) => {
  const f = useCurrentFrame(); const { durationInFrames } = useVideoConfig();
  const p = f / durationInFrames;
  const last = events.reduce((m, e) => (p >= e.at ? e.at : m), 0);
  const prog = clamp01((p - events[0].at) / Math.max(0.01, events[events.length - 1].at - events[0].at + 0.08));
  return (
    <div style={{ position: "absolute", left: SAFE.left + 10, right: SAFE.right, top, fontFamily: FONT_SANS }}>
      <div style={{ position: "absolute", left: 14, top: 20, width: 4, height: (events.length - 1) * 150 + 20, background: "rgba(255,255,255,.15)" }} />
      <div style={{ position: "absolute", left: 14, top: 20, width: 4, height: ((events.length - 1) * 150 + 20) * prog, background: C.amber, boxShadow: `0 0 18px ${C.amber}` }} />
      {events.map((e, i) => {
        const a = easeOut((p - e.at) / 0.06);
        return (
          <div key={i} style={{ position: "absolute", top: i * 150, left: 0, opacity: a, transform: `translateX(${(1 - a) * -24}px)`, display: "flex", alignItems: "flex-start", gap: 34 }}>
            <div style={{ width: 32, height: 32, borderRadius: 16, marginTop: 6, background: e.at === last ? C.amber : "#e9d9b8", boxShadow: `0 0 ${e.at === last ? 26 : 8}px ${C.amber}` }} />
            <div>
              <div style={{ fontSize: 42, fontWeight: 800, color: C.amber, letterSpacing: 4 }}>{e.date}</div>
              <div style={{ fontSize: 38, fontWeight: 500, color: C.ink, marginTop: 4, textShadow: "0 3px 18px #000" }}>{e.label}</div>
            </div>
          </div>
        );
      })}
    </div>
  );
};

export const StatCounter: React.FC<{ value: number; prefix?: string; label: string; tag?: string; delay?: number; top?: number; staticText?: boolean; size?: number }> = ({ value, prefix = "", label, tag, delay = 10, top = 520, staticText, size = 124 }) => {
  const f = useCurrentFrame();
  const a = easeOut((f - delay) / 18);
  const n = Math.round(value * easeOut((f - delay) / 70));
  const txt = staticText ? prefix : `${prefix}${n.toLocaleString("en-US")}`;
  return (
    <div style={{ position: "absolute", top, left: SAFE.left, right: SAFE.right, fontFamily: FONT_SANS, opacity: a, transform: `translateY(${(1 - a) * 18}px)` }}>
      <div style={{ fontFamily: FONT_SERIF, fontSize: size, fontWeight: 700, color: C.ink, textShadow: "0 6px 40px rgba(0,0,0,.8)", letterSpacing: 1 }}>{txt}</div>
      <div style={{ fontSize: 32, fontWeight: 700, letterSpacing: 6, color: C.amber, marginTop: 4 }}>{label}</div>
      {tag && <div style={{ display: "inline-block", marginTop: 14, fontSize: 24, padding: "6px 16px", border: "2px solid rgba(255,255,255,.35)", borderRadius: 40, color: C.dim, letterSpacing: 2, background: "rgba(0,0,0,.35)" }}>{tag}</div>}
    </div>
  );
};

export const MapNote: React.FC<{ text?: string }> = ({ text }) => text ? (
  <div style={{ position: "absolute", left: SAFE.left, bottom: SAFE.bottom - 70, fontFamily: FONT_SANS, fontSize: 22, color: "rgba(255,255,255,.55)", letterSpacing: 2 }}>{text}</div>
) : null;

/** Karaoke-style captions synced to narration timing */
export const Captions: React.FC<{ r: Resolved }> = ({ r }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const t = f / fps;
  const cur = r.captions.find((c) => t >= c.start - 0.02 && t < c.end);
  if (!cur) return null;
  const k = easeOut((t - cur.start) / 0.12);
  return (
    <div style={{ position: "absolute", left: SAFE.left, right: SAFE.right, bottom: SAFE.bottom + 20, textAlign: "center", fontFamily: FONT_SANS }}>
      <div style={{ display: "inline-block", padding: "14px 30px", borderRadius: 22, background: "rgba(4,8,14,.62)", backdropFilter: "blur(4px)", transform: `scale(${0.96 + 0.04 * k})`, opacity: k }}>
        {cur.words.map((w, i) => {
          const on = t >= w.start - 0.02;
          return <span key={i} style={{ fontSize: 66, fontWeight: 800, letterSpacing: 0.5, marginRight: 16, color: on ? "#fff" : "rgba(255,255,255,.55)", textShadow: on ? "0 0 22px rgba(242,177,90,.55), 0 4px 14px #000" : "0 4px 14px #000" }}>{w.w}</span>;
        })}
      </div>
    </div>
  );
};

/** Persistent channel chrome */
export const Hud: React.FC<{ r: Resolved }> = ({ r }) => {
  const f = useCurrentFrame();
  const p = f / r.totalFrames;
  const hide = f > r.endCard.fromFrame;
  return (
    <AbsoluteFill style={{ fontFamily: FONT_SANS, opacity: hide ? 0 : 1 }}>
      <div style={{ position: "absolute", top: SAFE.top - 20, left: SAFE.left, fontSize: 26, fontWeight: 800, letterSpacing: 8, color: "rgba(255,255,255,.85)" }}>
        WORLD IN <span style={{ color: C.amber }}>90</span>
      </div>
      <div style={{ position: "absolute", top: SAFE.top - 16, right: SAFE.right, fontSize: 20, letterSpacing: 3, color: "rgba(255,255,255,.5)" }}>FACTS VERIFIED {r.meta.verifiedThrough}</div>
      <div style={{ position: "absolute", left: SAFE.left, right: SAFE.right, bottom: SAFE.bottom - 150, height: 4, background: "rgba(255,255,255,.14)", borderRadius: 2 }}>
        <div style={{ width: `${p * 100}%`, height: "100%", background: C.amber, borderRadius: 2, boxShadow: `0 0 12px ${C.amber}` }} />
      </div>
    </AbsoluteFill>
  );
};

/** Vignette + animated film grain + soft top/bottom shading */
export const Post: React.FC = () => {
  const f = useCurrentFrame();
  const ox = (f * 37) % 200, oy = (f * 61) % 200;
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 45%, rgba(0,0,0,0) 45%, rgba(0,0,0,.62) 100%)" }} />
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(0,0,0,.45) 0%, rgba(0,0,0,0) 22%, rgba(0,0,0,0) 62%, rgba(0,0,0,.6) 100%)" }} />
      <AbsoluteFill style={{ opacity: 0.09, mixBlendMode: "overlay", backgroundImage: GRAIN, backgroundPosition: `${ox}px ${oy}px`, backgroundSize: "200px 200px" }} />
    </AbsoluteFill>
  );
};
// tiny inline noise tile (no external assets)
const GRAIN = `url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='200' height='200'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='0.9' numOctaves='2' stitchTiles='stitch'/><feColorMatrix values='0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 1.2 -0.1'/></filter><rect width='200' height='200' filter='url(%23n)'/></svg>")`;
