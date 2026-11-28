import React from "react";
import * as THREE from "three";
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { CamRig, Dust, Label } from "../components/three";
import { TitleBlock } from "../components/overlays";
import { C, FONT_SANS, SAFE, ease, easeOut } from "../theme";

const H = 5.2;
export const StatBars: React.FC<{ props: any }> = ({ props }) => {
  const frame = useCurrentFrame();
  const { durationInFrames: dur, width, height } = useVideoConfig();
  const p = frame / dur;
  const bars: any[] = props.bars;
  const xs = bars.length === 1 ? [0] : bars.map((_, i) => (i - (bars.length - 1) / 2) * 3.0);
  return (
    <AbsoluteFill>
      <ThreeCanvas width={width} height={height} camera={{ fov: 38, position: [0, 4, 27], near: 0.1, far: 120 }}>
        <color attach="background" args={["#04070c"]} />
        <fog attach="fog" args={["#04070c", 30, 60]} />
        <ambientLight intensity={0.8} />
        <directionalLight position={[3, 8, 6]} intensity={2.2} />
        <CamRig pos={[Math.sin(p * 1.6) * 1.4, 6.2 + p * 0.6, 27 - p * 1.5]} target={[0, 2.4, 0]} />
        <gridHelper args={[40, 40, "#2a4262", "#16253a"]} position={[0, 0, 0]} />
        <mesh rotation-x={-Math.PI / 2} position={[0, -0.01, 0]}><planeGeometry args={[40, 40]} /><meshBasicMaterial color="#060b13" /></mesh>
        {bars.map((b, i) => {
          const g = easeOut((p - 0.12 - i * 0.14) / 0.35);
          const hv = (b.value / props.max) * H * g;
          const isRange = b.rangeMin != null;
          const col = isRange ? C.amber : C.cyan;
          return (
            <group key={i} position={[xs[i], 0, 0]}>
              {isRange ? (
                <>
                  <mesh position={[0, ((b.rangeMin / props.max) * H * g) / 2, 0]}><boxGeometry args={[1.7, (b.rangeMin / props.max) * H * g + 0.001, 2]} /><meshStandardMaterial color={col} emissive={col} emissiveIntensity={0.25} /></mesh>
                  <mesh position={[0, ((b.rangeMax / props.max) * H * g) / 2, 0]}><boxGeometry args={[1.74, (b.rangeMax / props.max) * H * g + 0.001, 2.04]} /><meshStandardMaterial color={col} transparent opacity={0.22} depthWrite={false} /></mesh>
                  <lineSegments position={[0, ((b.rangeMax / props.max) * H * g) / 2, 0]}><edgesGeometry args={[new THREE.BoxGeometry(1.74, (b.rangeMax / props.max) * H * g + 0.001, 1.74)]} /><lineBasicMaterial color="#ffe0a8" transparent opacity={0.8} /></lineSegments>
                </>
              ) : (
                <mesh position={[0, hv / 2, 0]}><boxGeometry args={[1.7, hv + 0.001, 1.7]} /><meshStandardMaterial color={col} emissive={col} emissiveIntensity={0.3} roughness={0.5} /></mesh>
              )}
              <Label text={b.label} position={[0, -0.7, 1.9]} height={0.42} color="#e9eef5" />
              <Label text={b.display} position={[0, (isRange ? (b.rangeMax / props.max) : (b.value / props.max)) * H * g + 0.9, 0]} height={0.85} color={col} opacity={g > 0.6 ? 1 : 0} bg />
            </group>
          );
        })}
        <Dust frame={frame} count={160} box={[16, 7, 10]} center={[0, 3, 0]} size={0.04} opacity={0.35} />
      </ThreeCanvas>
      <TitleBlock kicker={props.kicker} title={props.title} subtitle={props.subtitle} />
      <div style={{ position: "absolute", left: SAFE.left, right: SAFE.right, top: 1250, fontFamily: FONT_SANS }}>
        {bars.map((b, i) => { const a = easeOut((p - 0.45 - i * 0.12) / 0.1); const col = b.rangeMin != null ? C.amber : C.cyan; return (
          <div key={i} style={{ opacity: a, marginBottom: 16, display: "flex", gap: 16, alignItems: "baseline" }}>
            <span style={{ fontSize: 24, fontWeight: 800, letterSpacing: 3, padding: "4px 14px", borderRadius: 30, border: `2px solid ${col}`, color: col, background: "rgba(0,0,0,.4)" }}>{String(b.tag).toUpperCase()}</span>
            <span style={{ fontSize: 28, color: C.dim }}>{b.note}</span>
          </div>); })}
        {props.footnote && <div style={{ fontSize: 24, color: "rgba(255,255,255,.5)", letterSpacing: 2, marginTop: 6, opacity: easeOut((p - 0.7) / 0.1) }}>{props.footnote}</div>}
      </div>
    </AbsoluteFill>
  );
};
