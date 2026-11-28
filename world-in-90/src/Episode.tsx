import React from "react";
import { AbsoluteFill, Audio, Sequence, interpolate, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import type { Resolved } from "./engine/types";
import { SCENES } from "./scenes";
import { EndCard } from "./scenes/EndCard";
import { Captions, Hud, Post } from "./components/overlays";

const XF = 9; // cross-fade frames between scenes

const FadeWrap: React.FC<{ children: React.ReactNode; dur: number; first?: boolean; last?: boolean }> = ({ children, dur, first, last }) => {
  const f = useCurrentFrame();
  const inA = first ? 1 : interpolate(f, [0, XF], [0, 1], { extrapolateRight: "clamp" });
  const outA = last ? 1 : interpolate(f, [dur - XF, dur], [1, 0], { extrapolateLeft: "clamp" });
  const scale = 1 + 0.02 * (f / dur);
  return <AbsoluteFill style={{ opacity: Math.min(inA, outA), transform: `scale(${scale})` }}>{children}</AbsoluteFill>;
};

export const Episode: React.FC<{ resolved: Resolved; audioFile?: string; thumb?: { line1: string; line2: string }; captions?: boolean }> = ({ resolved: r, audioFile, thumb, captions = true }) => {
  const { fps } = useVideoConfig();
  return (
    <AbsoluteFill style={{ background: "#03060b" }}>
      {r.scenes.map((s, i) => {
        const Comp = SCENES[s.component];
        if (!Comp) throw new Error(`Unknown scene component ${s.component}`);
        const from = Math.max(0, s.fromFrame - (i === 0 ? 0 : XF));
        const dur = s.durationFrames + (i === 0 ? 0 : XF) + XF;
        return (
          <Sequence key={i} from={from} durationInFrames={Math.min(dur, r.totalFrames - from)} name={`${i + 1}. ${s.component} · ${s.segment}`}>
            <FadeWrap dur={dur} first={i === 0}><Comp props={s.props} /></FadeWrap>
          </Sequence>
        );
      })}
      <Sequence from={r.endCard.fromFrame - XF} durationInFrames={r.endCard.durationFrames + XF} name="End card">
        <FadeWrap dur={r.endCard.durationFrames + XF} last><EndCard title={r.endCard.title} tagline={r.endCard.tagline} footer={r.endCard.footer} globe={(r.endCard as any).globe} /></FadeWrap>
      </Sequence>
      <Post />
      {!thumb && <Hud r={r} />}
      {!thumb && captions && <Captions r={r} />}
      {thumb && (
        <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(0,0,0,.2), rgba(0,0,0,0) 35%, rgba(0,0,0,.75) 100%)" }}>
          <div style={{ position: "absolute", left: 70, right: 140, bottom: 330, fontFamily: '"Bitstream Charter","DejaVu Serif",serif', color: "#f2efe6", textShadow: "0 8px 60px #000" }}>
            <div style={{ fontFamily: "Inter, sans-serif", fontSize: 34, letterSpacing: 10, fontWeight: 800, color: "#f2b15a" }}>WORLD IN 90</div>
            <div style={{ fontSize: 230, fontWeight: 700, letterSpacing: 6, lineHeight: 1 }}>{thumb.line1}</div>
            <div style={{ fontFamily: "Inter, sans-serif", fontSize: 62, letterSpacing: 10, fontWeight: 600 }}>{thumb.line2}</div>
          </div>
        </AbsoluteFill>
      )}
      {audioFile && <Audio src={staticFile(audioFile)} />}
    </AbsoluteFill>
  );
};
