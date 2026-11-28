import React from "react";
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { GlobeCore } from "./GlobeFocus";
import { C, FONT_SANS, FONT_SERIF, SAFE, easeOut } from "../theme";

export const EndCard: React.FC<{ title: string; tagline: string; footer: string; globe?: boolean }> = ({ title, tagline, footer, globe = true }) => {
  const frame = useCurrentFrame(); const { width, height, durationInFrames: dur } = useVideoConfig();
  const a = easeOut(frame / 20), b = easeOut((frame - 14) / 20), c = easeOut((frame - 30) / 20);
  return (
    <AbsoluteFill>
      {globe && <ThreeCanvas width={width} height={height} camera={{ fov: 40, position: [0, 0, 4.6], near: 0.05, far: 100 }}>
        <GlobeCore frame={frame} lat={18} lon={-30 + (frame / dur) * 70} dist={4.6} y={0.35} />
      </ThreeCanvas>}
      {!globe && <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 55%, #0d1624 0%, #03060b 70%)" }} />}
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(3,6,11,.75), rgba(3,6,11,.1) 40%, rgba(3,6,11,.85))" }} />
      <div style={{ position: "absolute", left: SAFE.left, right: SAFE.right, top: globe ? 1180 : 760, textAlign: "center", fontFamily: FONT_SERIF }}>
        <div style={{ fontSize: 96, whiteSpace: "nowrap", fontWeight: 700, letterSpacing: 10, color: C.ink, opacity: a, transform: `scale(${0.94 + 0.06 * a})`, textShadow: "0 8px 50px #000" }}>WORLD IN <span style={{ color: C.amber }}>90</span></div>
        <div style={{ fontFamily: FONT_SANS, fontSize: 34, letterSpacing: 5, color: C.dim, marginTop: 22, opacity: b }}>{tagline.toUpperCase()}</div>
        <div style={{ fontFamily: FONT_SANS, fontSize: 38, fontWeight: 800, color: C.amber, marginTop: 64, opacity: c, letterSpacing: 6 }}>{footer}</div>
      </div>
    </AbsoluteFill>
  );
};
