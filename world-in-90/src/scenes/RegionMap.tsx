import React, { useMemo } from "react";
import * as THREE from "three";
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { Line } from "@react-three/drei";
import { PLANE, makeRegion, regionTexture } from "../engine/geo";
import { Arrow3D, CamRig, Dust, dotTex, Label, Pulse, Shaft } from "../components/three";
import { MapNote, StatCounter, TimelineRail, TitleBlock } from "../components/overlays";
import { C, ease, easeOut, rng } from "../theme";

const TONES: Record<string, string> = { us: C.us, uk: C.uk, ca: C.ca, primary: "#7fe3ff", deception: "#ffb04a" };
const lerp = (a: number, b: number, t: number) => a + (b - a) * t;

const Paradrop: React.FC<{ frame: number; p: number; region: ReturnType<typeof makeRegion>; cfg: any }> = ({ frame, p, region, cfg }) => {
  const N = cfg.count ?? 140;
  const base = useMemo(() => {
    const r = rng(5);
    return Array.from({ length: N }, () => ({ lat: cfg.center.lat + (r() - 0.5) * cfg.spread, lon: cfg.center.lon + (r() - 0.5) * cfg.spread * 1.7, t0: 0.18 + r() * 0.5, ph: r() * 6.28 }));
  }, [N]);
  const geo = useMemo(() => { const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.BufferAttribute(new Float32Array(N * 3), 3)); return g; }, [N]);
  const pos = geo.getAttribute("position") as THREE.BufferAttribute;
  const landed = geo.clone(); // placeholder to keep hooks stable
  base.forEach((b, i) => {
    const [x, , z] = region.toWorld(b.lat, b.lon);
    const k = Math.min(1, Math.max(0, (p - b.t0) / 0.22));
    const y = k <= 0 ? -10 : Math.max(0.03, 5 * (1 - easeOut(k)));
    pos.setXYZ(i, x + Math.sin(frame / 14 + b.ph) * 0.12 * (1 - k), y, z);
  });
  pos.needsUpdate = true;
  // aircraft crossing from the sea (north-west) over the drop zone
  const planes = [0, 1, 2, 3, 4].map((i) => {
    const q = (p * 1.6 - i * 0.07);
    const [x0, , z0] = region.toWorld(cfg.center.lat + 0.55 + i * 0.03, cfg.center.lon - 1.4);
    const [x1, , z1] = region.toWorld(cfg.center.lat - 0.35 + i * 0.03, cfg.center.lon + 1.6);
    return { x: lerp(x0, x1, q), z: lerp(z0, z1, q), y: 4.6 + i * 0.1, vis: q > 0 && q < 1, dx: x1 - x0, dz: z1 - z0, i };
  });
  return (
    <>
      <points geometry={geo} frustumCulled={false}><pointsMaterial map={dotTex()} alphaTest={0.02} color="#fff1c9" size={0.2} sizeAttenuation transparent opacity={0.95} depthWrite={false} blending={THREE.AdditiveBlending} /></points>
      {planes.filter((q) => q.vis).map((q) => (
        <mesh key={q.i} position={[q.x, q.y, q.z]} rotation={[-Math.PI / 2, 0, -Math.atan2(q.dz, q.dx)]}>
          <coneGeometry args={[0.09, 0.3, 3]} /><meshBasicMaterial color="#e8eef7" />
        </mesh>
      ))}
    </>
  );
};

export const RegionMap: React.FC<{ props: any }> = ({ props }) => {
  const frame = useCurrentFrame();
  const { durationInFrames: dur, width, height } = useVideoConfig();
  const p = frame / dur;
  const region = useMemo(() => makeRegion(props.center, props.halfWidthDeg), [props.center.lat, props.center.lon, props.halfWidthDeg]);
  const tex = useMemo(() => regionTexture(props.center, props.halfWidthDeg, { night: props.night, dim: 1, highlight: props.highlight }), [props]);
  const el = lerp(90, 36, props.tilt ?? 0.7) * Math.PI / 180;
  const D = lerp(props.distFrom ?? props.dist ?? 15.5, props.distTo ?? (props.dist ?? 15.5) * 0.86, ease(p));
  const camX = Math.sin(p * 1.4) * 0.25;
  const cam: [number, number, number] = [camX, D * Math.sin(el), D * Math.cos(el) + 0.001];
  const markerAppear = (d: number) => easeOut((p - d) / 0.08);

  return (
    <AbsoluteFill>
      <ThreeCanvas width={width} height={height} camera={{ fov: 40, position: cam, near: 0.1, far: 120 }}>
        <CamRig pos={cam} target={[0, 0, 0]} />
        <color attach="background" args={[props.night ? "#03060c" : "#050a12"]} />
        <fog attach="fog" args={[props.night ? "#03060c" : "#050a12", D * 1.0, D * 2.6]} />
        <ambientLight intensity={1} />
        <mesh rotation-x={-Math.PI / 2}><planeGeometry args={[PLANE, PLANE]} /><meshBasicMaterial map={tex} /></mesh>
        <Dust frame={frame} count={220} box={[11, 4, 11]} center={[0, 1.8, 0]} size={0.045} opacity={props.night ? 0.35 : 0.3} />
        {(props.markers ?? []).map((m: any, i: number) => {
          const pos = region.toWorld(m.lat, m.lon, 0.02); const a = markerAppear(0.05 + i * 0.07);
          return <group key={i}><Pulse position={pos} frame={frame + i * 11} size={0.32} appear={a} /><Label text={m.label} position={[pos[0] + (m.dx ?? 0), 0.35, pos[2] - 0.55 + (m.dz ?? 0)]} height={m.size ?? 0.42} opacity={a} /></group>;
        })}
        {(props.arrows ?? []).map((a: any, i: number) => {
          const from = region.toWorld(a.from.lat, a.from.lon, 0.05), to = region.toWorld(a.to.lat, a.to.lon, 0.05);
          const pr = ease((p - a.delay) / 0.3);
          const mid: [number, number, number] = [(from[0] + to[0]) / 2 + 0.3, 1.1, (from[2] + to[2]) / 2 - 0.4];
          return <group key={i}><Arrow3D from={from} to={to} progress={pr} color={TONES[a.tone]} dashed={a.style === "dashed"} />{a.label && <Label text={a.label} position={mid} height={0.4} color={TONES[a.tone]} opacity={pr > 0.5 ? 1 : 0} bg />}</group>;
        })}
        {(props.zones ?? []).map((z: any, i: number) => {
          const pos = region.toWorld(z.lat, z.lon, 0.03); const a = markerAppear(z.delay * 0.7);
          const col = TONES[z.tone]; const levels = [0.9, 1.7, 2.5]; const up = levels[(z.level ?? i) % 3];
          const from: [number, number, number] = [pos[0], 0.05, pos[2] - 3.0];
          const lab: [number, number, number] = [pos[0], 0.15, pos[2] + up];
          return (
            <group key={i}>
              <Arrow3D from={from} to={[pos[0], 0.05, pos[2] - 0.12]} progress={ease((p - z.delay * 0.7) / 0.22)} color={col} lift={0.35} width={3.5} />
              <Line points={[pos, [pos[0], 0.1, pos[2] + up - 0.35]]} color={col} lineWidth={1.5} transparent opacity={a * 0.8} />
              <Pulse position={pos} frame={frame + i * 7} size={0.3} color={col} appear={a} />
              <Label text={z.label} sub={z.sub} position={lab} height={0.6} color={col} opacity={a} />
            </group>
          );
        })}
        {props.paradrop && <Paradrop frame={frame} p={p} region={region} cfg={props.paradrop} />}
        {props.night && <Shaft position={[0, 3, 0]} color="#8fb4ff" opacity={0.035} h={9} r={3} />}
      </ThreeCanvas>
      <TitleBlock kicker={props.kicker} title={props.title} subtitle={props.subtitle} titleSize={props.titleSize} />
      {props.timeline && <TimelineRail events={props.timeline} top={props.timelineTop ?? 1000} />}
      {props.stat && <StatCounter {...props.stat} staticText={props.stat.static} top={560} />}
      <MapNote text={props.mapNote} />
    </AbsoluteFill>
  );
};
