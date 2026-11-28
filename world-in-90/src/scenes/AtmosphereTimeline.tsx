import React, { useMemo } from "react";
import * as THREE from "three";
import { Line } from "@react-three/drei";
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { PLANE, landPoints, makeRegion, regionTexture } from "../engine/geo";
import { CamRig, Dust, dotTex, Label, Rain, Shaft } from "../components/three";
import { StatCounter, TimelineRail, TitleBlock } from "../components/overlays";
import { C, FONT_SANS, FONT_SERIF, SAFE, ease, easeOut, rng } from "../theme";

const lerp = (a: number, b: number, t: number) => a + (b - a) * t;

/* ---------- STORM: pressure chart (isobars) + rain + cloud layers + lightning ---------- */
const cloudTex = (() => {
  let t: THREE.CanvasTexture | null = null;
  return () => {
    if (t) return t;
    const cv = document.createElement("canvas"); cv.width = cv.height = 512; const g = cv.getContext("2d")!; const r = rng(9);
    for (let i = 0; i < 70; i++) { const x = r() * 512, y = r() * 512, rad = 40 + r() * 90; const gr = g.createRadialGradient(x, y, 0, x, y, rad); gr.addColorStop(0, "rgba(190,205,225,.22)"); gr.addColorStop(1, "rgba(190,205,225,0)"); g.fillStyle = gr; g.fillRect(0, 0, 512, 512); }
    t = new THREE.CanvasTexture(cv); t.wrapS = t.wrapT = THREE.RepeatWrapping; return t;
  };
})();
const Isobars: React.FC<{ frame: number }> = ({ frame }) => {
  const t = frame / 30;
  const rings = useMemo(() => Array.from({ length: 8 }, (_, k) => k), []);
  return (
    <group rotation-y={t * 0.18}>
      {rings.map((k) => {
        const R = 0.7 + k * 0.62;
        const pts = Array.from({ length: 121 }, (_, i) => { const a = (i / 120) * Math.PI * 2; const rr = R * (1 + 0.07 * Math.sin(3 * a + k * 0.7 + t * 0.4) + 0.04 * Math.sin(5 * a - k)); return new THREE.Vector3(Math.cos(a) * rr * 1.15, 0.02, Math.sin(a) * rr * 0.9); });
        return <Line key={k} points={pts} color={k < 2 ? "#ff9d7a" : "#7fb4e8"} lineWidth={k < 2 ? 3.5 : 2} transparent opacity={0.8 - k * 0.07} />;
      })}
    </group>
  );
};
const Storm: React.FC<{ frame: number; p: number }> = ({ frame, p }) => {
  const ct = useMemo(() => cloudTex(), []);
  ct.offset.set(frame * 0.0009, frame * 0.0004); ct.repeat.set(2.2, 2.2);
  const flash = [0.3, 0.31, 0.62, 0.635].some((q) => Math.abs(p - q) < 0.006) ? 1 : 0;
  const bg = flash ? "#46557a" : "#070c14";
  const intensity = 0.7 + (flash ? 2.2 : 0);
  return (
    <>
      <color attach="background" args={[bg]} />
      <fog attach="fog" args={[bg, 7, 22]} />
      <ambientLight intensity={intensity} color="#9db4d8" />
      <CamRig pos={[Math.sin(frame / 60) * 0.25, 7.5 - p * 1.2, 7.5]} target={[0, 0, 0]} />
      <mesh rotation-x={-Math.PI / 2} position={[0, -0.02, 0]}><circleGeometry args={[7, 64]} /><meshBasicMaterial color="#0b1a2c" transparent opacity={0.9} /></mesh>
      <Isobars frame={frame} />
      <Label text="LOW" position={[0, 0.2, 0]} height={0.55} color="#ffb199" />
      {[1.5, 2.6].map((y, i) => (
        <mesh key={i} position={[0, y, 0]} rotation-x={-Math.PI / 2}><planeGeometry args={[40, 40]} /><meshBasicMaterial map={ct} transparent opacity={0.9 - i * 0.3} depthWrite={false} /></mesh>
      ))}
      <Rain frame={frame} count={1100} box={[16, 10, 14]} opacity={0.65} />
    </>
  );
};

/* ---------- DAWN: low-poly coast cross-section, sun rising, craft approaching ---------- */
const NX = 70, NZ = 60;
const terrainH = (x: number, z: number, t: number) => {
  // z>2: sea (toward camera), z in [-1,2]: beach, z<-1: bluffs & plateau
  if (z > 1.6) return Math.sin(x * 1.3 + t * 1.1 + z) * 0.04 + Math.sin(z * 1.7 - t * 1.4) * 0.03 - 0.05;
  const beach = Math.max(0, (1.6 - z)) * 0.07;
  const gully = Math.sin(x * 1.1) * Math.sin(x * 0.37 + 1.3);
  const bluff = z < -0.6 ? Math.min(1, (-0.6 - z) / 1.3) * (1.7 + gully * 0.45 + Math.sin(x * 3.1) * 0.08) : 0;
  return beach + bluff + (z < -2.5 ? Math.sin(x * 0.7 + z) * 0.06 : 0);
};
const Dawn: React.FC<{ frame: number; p: number }> = ({ frame, p }) => {
  const t = frame / 30;
  const geo = useMemo(() => new THREE.PlaneGeometry(14, 14, NX, NZ), []);
  const colors = useMemo(() => { const c = new Float32Array((NX + 1) * (NZ + 1) * 3); geo.setAttribute("color", new THREE.BufferAttribute(c, 3)); return c; }, [geo]);
  const pos = geo.getAttribute("position") as THREE.BufferAttribute;
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i), zz = -pos.getY(i) * 1.0 + 0; // plane y -> world z
    const z = zz * 0.9 - 1.0; // shift so beach sits mid-frame
    const h = terrainH(x, z, t);
    pos.setXYZ(i, x, h, z);
    const sea = z > 1.6, bluff = z < -0.6;
    const c = sea ? [0.05, 0.16 + h * 0.5, 0.26] : bluff ? [0.17 + h * 0.03, 0.2 + h * 0.04, 0.12] : [0.62, 0.5, 0.34];
    colors[i * 3] = c[0]; colors[i * 3 + 1] = c[1]; colors[i * 3 + 2] = c[2];
  }
  pos.needsUpdate = true; (geo.getAttribute("color") as THREE.BufferAttribute).needsUpdate = true; geo.computeVertexNormals();
  const sunY = lerp(0.4, 2.8, ease(p));
  const craft = useMemo(() => { const r = rng(21); return Array.from({ length: 14 }, (_, i) => ({ x: (i % 7 - 3) * 1.5 + (r() - 0.5) * 0.6, z0: 2.8 + Math.floor(i / 7) * 1.0 + r() * 0.6, sp: 0.55 + r() * 0.25 })); }, []);
  return (
    <>
      <color attach="background" args={["#d2895a"]} />
      <fog attach="fog" args={["#c98b62", 8, 26]} />
      <ambientLight intensity={0.75} color="#ffd9b0" />
      <directionalLight position={[2, 4, -8]} intensity={2.4} color="#ffb784" />
      <CamRig pos={[Math.sin(p * 2) * 0.6, 2.3, 9.2 - p * 1.6]} target={[0, 0.7, -2.5]} />
      <mesh position={[3.2, sunY, -14]}><circleGeometry args={[1.0, 48]} /><meshBasicMaterial color="#fff0cf" fog={false} /></mesh>
      <mesh position={[3.2, sunY, -14.1]}><circleGeometry args={[2.6, 48]} /><meshBasicMaterial color="#ffb47a" transparent opacity={0.22} fog={false} depthWrite={false} /></mesh>
      <mesh geometry={geo} rotation-x={0}><meshLambertMaterial vertexColors flatShading /></mesh>
      {craft.map((c, i) => {
        const z = Math.max(2.3, c.z0 - t * c.sp * 0.5 - p * 1.2);
        return <mesh key={i} position={[c.x, 0.05 + Math.sin(t * 1.5 + i) * 0.02, z]}><boxGeometry args={[0.16, 0.05, 0.07]} /><meshLambertMaterial color="#26343f" /></mesh>;
      })}
      <Dust frame={frame} count={260} box={[16, 2.2, 14]} center={[0, 0.9, 1]} color="#ffd9b8" size={0.06} opacity={0.4} speed={0.2} />
    </>
  );
};

/* ---------- WARM: abstract lights of homes across Normandy, slow drift ---------- */
const Warm: React.FC<{ frame: number; p: number }> = ({ frame, p }) => {
  const center = { lat: 49.1, lon: -0.2 }, half = 1.9;
  const tex = useMemo(() => regionTexture(center, half, { night: true, dim: 0.85 }), []);
  const region = useMemo(() => makeRegion(center, half), []);
  const pts = useMemo(() => landPoints(center, half, 130, 4), []);
  const geo = useMemo(() => {
    const g = new THREE.BufferGeometry(); const a = new Float32Array(pts.length * 3);
    pts.forEach(([la, lo], i) => { const [x, , z] = region.toWorld(la, lo, 0.05); a[i * 3] = x; a[i * 3 + 1] = 0.05; a[i * 3 + 2] = z; });
    g.setAttribute("position", new THREE.BufferAttribute(a, 3)); return g;
  }, [pts, region]);
  const pulse = 0.75 + 0.25 * Math.sin(frame / 18);
  return (
    <>
      <color attach="background" args={["#0a0807"]} />
      <fog attach="fog" args={["#0a0807", 10, 26]} />
      <ambientLight intensity={0.9} color="#ffd9b0" />
      <CamRig pos={[lerp(-0.8, 0.8, p), 11 - p * 2, 6.5]} target={[0, 0, 0]} />
      <mesh rotation-x={-Math.PI / 2}><planeGeometry args={[PLANE * 1.6, PLANE * 1.6]} /><meshBasicMaterial map={tex} color="#e0c0a0" /></mesh>
      <points geometry={geo}><pointsMaterial map={dotTex()} alphaTest={0.02} color="#ffc46b" size={0.17 * pulse} sizeAttenuation transparent opacity={0.95} depthWrite={false} blending={THREE.AdditiveBlending} /></points>
      <points geometry={geo}><pointsMaterial map={dotTex()} color="#ff9a3c" size={0.5 * pulse} sizeAttenuation transparent opacity={0.16} depthWrite={false} blending={THREE.AdditiveBlending} /></points>
      <Dust frame={frame} count={200} box={[14, 5, 12]} center={[0, 2, 0]} color="#ffd9a8" size={0.06} opacity={0.5} />
      <Shaft position={[-2, 4, -1]} color="#ffcf8f" opacity={0.05} h={10} r={1.4} />
    </>
  );
};

export const AtmosphereTimeline: React.FC<{ props: any }> = ({ props }) => {
  const frame = useCurrentFrame();
  const { durationInFrames: dur, width, height } = useVideoConfig();
  const p = frame / dur;
  const mood: string = props.mood;
  return (
    <AbsoluteFill>
      <ThreeCanvas width={width} height={height} camera={{ fov: 42, position: [0, 6, 8], near: 0.1, far: 120 }}>
        {mood === "storm" && <Storm frame={frame} p={p} />}
        {mood === "dawn" && <Dawn frame={frame} p={p} />}
        {mood === "warm" && <Warm frame={frame} p={p} />}
      </ThreeCanvas>
      <TitleBlock kicker={props.kicker} title={props.title} subtitle={props.subtitle} titleSize={props.titleSize} />
      {props.stat && <StatCounter {...props.stat} staticText={props.stat.static} top={props.stat.top ?? 520} />}
      {props.events && <TimelineRail events={props.events} top={mood === "dawn" ? 820 : 760} />}
      {props.lines && (
        <div style={{ position: "absolute", left: SAFE.left, right: SAFE.right, top: 780, fontFamily: FONT_SERIF, color: C.ink }}>
          {props.lines.map((l: any, i: number) => { const a = easeOut((p - l.at) / 0.1); return (
            <div key={i} style={{ fontSize: 66, lineHeight: 1.15, fontWeight: 700, marginBottom: 40, opacity: a, transform: `translateY(${(1 - a) * 24}px)`, textShadow: "0 4px 30px #000", borderLeft: `6px solid ${C.amber}`, paddingLeft: 28 }}>{l.text}</div>
          ); })}
        </div>
      )}
    </AbsoluteFill>
  );
};
