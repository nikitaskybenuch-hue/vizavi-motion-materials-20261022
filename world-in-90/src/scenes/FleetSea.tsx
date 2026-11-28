import React, { useLayoutEffect, useMemo, useRef } from "react";
import * as THREE from "three";
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { CamRig, Dust } from "../components/three";
import { StatCounter, TitleBlock, MapNote } from "../components/overlays";
import { easeOut, rng } from "../theme";

/** Aerial view of a sea crossing: hundreds of ship silhouettes + aircraft streaming toward a distant coast.
 *  Counts on screen come from props (sourced in episode.json); the 3D fleet is symbolic, not a literal order of battle. */
const SHIPS = 700, PLANES = 260;
const Fleet: React.FC<{ frame: number; p: number }> = ({ frame, p }) => {
  const t = frame / 30;
  const shipRef = useRef<THREE.InstancedMesh>(null), wakeRef = useRef<THREE.InstancedMesh>(null), planeRef = useRef<THREE.InstancedMesh>(null);
  const ships = useMemo(() => { const r = rng(1944); return Array.from({ length: SHIPS }, () => ({ x: (r() - 0.5) * 22, z0: r() * 60, sp: 0.55 + r() * 0.5, len: 0.45 + r() * 0.9, w: 0.12 + r() * 0.1 })); }, []);
  const planes = useMemo(() => { const r = rng(6); return Array.from({ length: PLANES }, () => ({ x: (r() - 0.5) * 26, z0: r() * 80, sp: 2.2 + r() * 1.4, y: 3 + r() * 2.5 })); }, []);
  const dummy = useMemo(() => new THREE.Object3D(), []);
  useLayoutEffect(() => {
    const spread = 2.2 + p * 0; // fleet advances toward -z (the far coast)
    ships.forEach((s, i) => {
      const z = ((s.z0 - t * s.sp * 0.9) % 60 + 60) % 60 - 38;
      dummy.position.set(s.x, 0.04, z); dummy.scale.set(s.w, 0.12, s.len); dummy.rotation.set(0, 0, 0); dummy.updateMatrix();
      shipRef.current?.setMatrixAt(i, dummy.matrix);
      dummy.position.set(s.x, 0.015, z + s.len * 1.5 + 0.8); dummy.scale.set(s.w * 0.5, 0.01, s.len * 2.6 + 1.0); dummy.updateMatrix();
      wakeRef.current?.setMatrixAt(i, dummy.matrix);
    });
    planes.forEach((s, i) => {
      const z = ((s.z0 - t * s.sp) % 80 + 80) % 80 - 45;
      dummy.position.set(s.x, s.y, z); dummy.scale.set(0.2, 0.03, 0.3); dummy.rotation.set(0, 0, 0); dummy.updateMatrix();
      planeRef.current?.setMatrixAt(i, dummy.matrix);
    });
    [shipRef, wakeRef, planeRef].forEach((r) => { if (r.current) r.current.instanceMatrix.needsUpdate = true; });
  }, [frame]);
  return (
    <>
      <instancedMesh ref={wakeRef} args={[undefined as any, undefined as any, SHIPS]} frustumCulled={false}><boxGeometry args={[1, 1, 1]} /><meshBasicMaterial color="#cfe6f7" transparent opacity={0.45} depthWrite={false} /></instancedMesh>
      <instancedMesh ref={shipRef} args={[undefined as any, undefined as any, SHIPS]} frustumCulled={false}><boxGeometry args={[1, 1, 1]} /><meshBasicMaterial color="#05080c" /></instancedMesh>
      <instancedMesh ref={planeRef} args={[undefined as any, undefined as any, PLANES]} frustumCulled={false}><boxGeometry args={[1, 1, 1]} /><meshBasicMaterial color="#cfd8e3" /></instancedMesh>
    </>
  );
};

export const FleetSea: React.FC<{ props: any }> = ({ props }) => {
  const frame = useCurrentFrame();
  const { durationInFrames: dur, width, height } = useVideoConfig();
  const p = frame / dur, t = frame / 30;
  const tex = useMemo(() => {
    const cv = document.createElement("canvas"); cv.width = cv.height = 512; const g = cv.getContext("2d")!; const r = rng(3);
    g.fillStyle = "#16405f"; g.fillRect(0, 0, 512, 512);
    for (let i = 0; i < 900; i++) { g.strokeStyle = `rgba(170,215,245,${0.05 + r() * 0.09})`; g.lineWidth = 1 + r() * 2; const x = r() * 512, y = r() * 512, l = 10 + r() * 40; g.beginPath(); g.moveTo(x, y); g.lineTo(x + l, y + (r() - 0.5) * 6); g.stroke(); }
    const tx = new THREE.CanvasTexture(cv); tx.wrapS = tx.wrapT = THREE.RepeatWrapping; tx.repeat.set(5, 14); tx.colorSpace = THREE.SRGBColorSpace; return tx;
  }, []);
  tex.offset.set(0, -t * 0.03);
  const a = easeOut(p / 0.15);
  return (
    <AbsoluteFill>
      <ThreeCanvas width={width} height={height} camera={{ fov: 46, position: [0, 9, 14], near: 0.1, far: 140 }}>
        <color attach="background" args={["#0a1a2c"]} />
        <fog attach="fog" args={["#16304a", 14, 52]} />
        <ambientLight intensity={1.2} color="#9fb8d8" />
        <directionalLight position={[0, 6, -20]} intensity={1.8} color="#ffc99a" />
        <CamRig pos={[Math.sin(p * 1.5) * 1.3, 9.5 - p * 2.2, 15 - p * 3]} target={[0, 0, -12]} />
        <mesh rotation-x={-Math.PI / 2} position={[0, 0, -10]}><planeGeometry args={[80, 120]} /><meshBasicMaterial map={tex} /></mesh>
        {/* distant coast silhouette + dawn glow on the horizon */}
        <mesh position={[0, 0.4, -48]}><boxGeometry args={[90, 0.9, 1]} /><meshBasicMaterial color="#05090d" /></mesh>
        <mesh position={[0, 3, -52]}><planeGeometry args={[110, 14]} /><meshBasicMaterial color="#e39a63" transparent opacity={0.35} depthWrite={false} blending={THREE.AdditiveBlending} /></mesh>
        <Fleet frame={frame} p={p} />
        <Dust frame={frame} count={160} box={[24, 5, 40]} center={[0, 3, -10]} size={0.05} opacity={0.3} />
      </ThreeCanvas>
      <TitleBlock kicker={props.kicker} title={props.title} subtitle={props.subtitle} titleSize={props.titleSize} />
      {(props.stats ?? []).map((s: any, i: number) => <StatCounter key={i} {...s} staticText size={92} delay={12 + i * 22} top={(props.statTop ?? 470) + i * 235} />)}
      <MapNote text={props.mapNote} />
    </AbsoluteFill>
  );
};
