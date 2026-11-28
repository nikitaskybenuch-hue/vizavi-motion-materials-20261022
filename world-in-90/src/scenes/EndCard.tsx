import React from "react";
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { GlobeCore } from "./GlobeFocus";
import { C, FONT_SANS, FONT_SERIF, SAFE, easeOut } from "../theme";

export const EndCard: React.FC<{ title: string; tagline: string; footer: string }> = ({ title, tagline, footer }) => {
  const frame = useCurrentFrame(); const { width, height, durationInFrames: dur } = useVideoConfig();
  const a = easeOut(frame / 20), b = easeOut((frame - 14) / 20), c = easeOut((frame - 30) / 20);
  return (
    <AbsoluteFill>
      <ThreeCanvas width={width} height={height} camera={{ fov: 40, position: [0, 0, 4.6], near: 0.05, far: 100 }}>
        <GlobeCore frame={frame} lat={18} lon={-30 + (frame / dur) * 70} dist={4.6} y={0.35} />
      </ThreeCanvas>
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(3,6,11,.75), rgba(3,6,11,.1) 40%, rgba(3,6,11,.85))" }} />
      <div style={{ position: "absolute", left: SAFE.left, right: SAFE.right, top: 1180, textAlign: "center", fontFamily: FONT_SERIF }}>
        <div style={{ fontSize: 96, whiteSpace: "nowrap", fontWeight: 700, letterSpacing: 10, color: C.ink, opacity: a, transform: `scale(${0.94 + 0.06 * a})`, textShadow: "0 8px 50px #000" }}>WORLD IN <span style={{ color: C.amber }}>90</span></div>
        <div style={{ fontFamily: FONT_SANS, fontSize: 38, letterSpacing: 6, color: C.dim, marginTop: 18, opacity: b }}>{tagline.toUpperCase()}</div>
        <div style={{ fontFamily: FONT_SANS, fontSize: 28, color: "rgba(255,255,255,.55)", marginTop: 48, opacity: c, letterSpacing: 2 }}>{footer}</div>
      </div>
    </AbsoluteFill>
  );
};
