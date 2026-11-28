import React, { useMemo } from "react";
import * as THREE from "three";
import { Line } from "@react-three/drei";
import { useThree } from "@react-three/fiber";
import { labelTexture } from "../engine/geo";
import { rng } from "../theme";

/** Always-camera-facing text label (canvas texture sprite — deterministic, no network fonts) */
export const Label: React.FC<{ text: string; sub?: string; position: [number, number, number]; height?: number; color?: string; opacity?: number; bg?: boolean }> = ({ text, sub, position, height = 0.5, color, opacity = 1, bg }) => {
  const { tex, aspect } = useMemo(() => labelTexture(text, { color, sub, bg }), [text, sub, color, bg]);
  return (
    <sprite position={position} scale={[height * aspect, height, 1]} renderOrder={10}>
      <spriteMaterial map={tex} transparent opacity={opacity} depthTest={false} />
    </sprite>
  );
};

export const dotTex = (() => { let t: THREE.CanvasTexture | null = null; return () => { if (t) return t; const cv = document.createElement("canvas"); cv.width = cv.height = 64; const g = cv.getContext("2d")!; const gr = g.createRadialGradient(32, 32, 0, 32, 32, 32); gr.addColorStop(0, "rgba(255,255,255,1)"); gr.addColorStop(0.45, "rgba(255,255,255,0.9)"); gr.addColorStop(1, "rgba(255,255,255,0)"); g.fillStyle = gr; g.fillRect(0, 0, 64, 64); t = new THREE.CanvasTexture(cv); return t; }; })();

/** Static star field */
export const Stars: React.FC<{ count?: number; radius?: number; seed?: number; size?: number; opacity?: number }> = ({ count = 700, radius = 40, seed = 3, size = 0.09, opacity = 0.8 }) => {
  const geo = useMemo(() => {
    const r = rng(seed); const p = new Float32Array(count * 3);
    for (let i = 0; i < count; i++) {
      const u = r() * 2 - 1, t = r() * Math.PI * 2, s = Math.sqrt(1 - u * u), rr = radius * (0.7 + r() * 0.3);
      p[i * 3] = s * Math.cos(t) * rr; p[i * 3 + 1] = u * rr; p[i * 3 + 2] = s * Math.sin(t) * rr;
    }
    const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.BufferAttribute(p, 3)); return g;
  }, [count, radius, seed]);
  return <points geometry={geo}><pointsMaterial map={dotTex()} alphaTest={0.02} color="#cfe0ff" size={size} sizeAttenuation transparent opacity={opacity} depthWrite={false} /></points>;
};

/** Slow drifting dust / mist motes, deterministic per frame */
export const Dust: React.FC<{ frame: number; count?: number; box?: [number, number, number]; color?: string; size?: number; speed?: number; seed?: number; opacity?: number; center?: [number, number, number] }> = ({ frame, count = 260, box = [10, 5, 10], color = "#d8e4f5", size = 0.05, speed = 0.12, seed = 11, opacity = 0.55, center = [0, 1.5, 0] }) => {
  const base = useMemo(() => { const r = rng(seed); return Array.from({ length: count }, () => [r(), r(), r(), r() * 6.28, 0.4 + r()] as number[]); }, [count, seed]);
  const geo = useMemo(() => { const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.BufferAttribute(new Float32Array(count * 3), 3)); return g; }, [count]);
  const pos = geo.getAttribute("position") as THREE.BufferAttribute;
  const t = frame / 30;
  for (let i = 0; i < count; i++) {
    const b = base[i];
    pos.setXYZ(i,
      center[0] + (b[0] - 0.5) * box[0] + Math.sin(t * speed * b[4] + b[3]) * 0.6,
      center[1] + ((b[1] + t * speed * 0.15 * b[4]) % 1 - 0.5) * box[1],
      center[2] + (b[2] - 0.5) * box[2] + Math.cos(t * speed * b[4] + b[3]) * 0.6);
  }
  pos.needsUpdate = true;
  return <points geometry={geo} frustumCulled={false}><pointsMaterial map={dotTex()} alphaTest={0.02} color={color} size={size} sizeAttenuation transparent opacity={opacity} depthWrite={false} blending={THREE.AdditiveBlending} /></points>;
};

/** Rain streaks */
export const Rain: React.FC<{ frame: number; count?: number; box?: [number, number, number]; opacity?: number; wind?: number }> = ({ frame, count = 700, box = [14, 9, 12], opacity = 0.35, wind = 0.6 }) => {
  const base = useMemo(() => { const r = rng(77); return Array.from({ length: count }, () => [r(), r(), r(), 0.8 + r() * 0.6]); }, [count]);
  const geo = useMemo(() => { const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.BufferAttribute(new Float32Array(count * 6), 3)); return g; }, [count]);
  const pos = geo.getAttribute("position") as THREE.BufferAttribute;
  const t = frame / 30;
  for (let i = 0; i < count; i++) {
    const b = base[i];
    const y = (((b[1] - t * 1.6 * b[3]) % 1) + 1) % 1;
    const x = (b[0] - 0.5) * box[0] + (1 - y) * wind * 2, z = (b[2] - 0.5) * box[2] - 2;
    pos.setXYZ(i * 2, x, y * box[1] - 1, z);
    pos.setXYZ(i * 2 + 1, x - wind * 0.18, y * box[1] - 1 - 0.55 * b[3], z);
  }
  pos.needsUpdate = true;
  return <lineSegments geometry={geo} frustumCulled={false}><lineBasicMaterial color="#a9c4e6" transparent opacity={opacity} depthWrite={false} /></lineSegments>;
};

/** Animated pulsing ring marker lying on a surface */
export const Pulse: React.FC<{ position: [number, number, number]; frame: number; color?: string; size?: number; normal?: [number, number, number]; appear?: number }> = ({ position, frame, color = "#ffd27a", size = 0.2, normal, appear = 1 }) => {
  const t = (frame / 30) % 1.6 / 1.6;
  const q = useMemo(() => { const qq = new THREE.Quaternion(); qq.setFromUnitVectors(new THREE.Vector3(0, 0, 1), new THREE.Vector3(...(normal ?? [0, 1, 0])).normalize()); return qq; }, [normal]);
  if (appear <= 0) return null;
  return (
    <group position={position} quaternion={q} scale={appear}>
      <mesh><circleGeometry args={[size * 0.28, 24]} /><meshBasicMaterial color={color} transparent opacity={0.95} depthTest={false} /></mesh>
      <mesh scale={0.5 + t * 1.6}><ringGeometry args={[size * 0.9, size, 40]} /><meshBasicMaterial color={color} transparent opacity={(1 - t) * 0.8} depthTest={false} /></mesh>
    </group>
  );
};

export const Arrow3D: React.FC<{ from: [number, number, number]; to: [number, number, number]; progress: number; color: string; dashed?: boolean; lift?: number; width?: number }> = ({ from, to, progress, color, dashed, lift = 0.8, width = 5 }) => {
  const pts = useMemo(() => {
    const a = new THREE.Vector3(...from), b = new THREE.Vector3(...to);
    const m = a.clone().lerp(b, 0.5); m.y += lift;
    return new THREE.QuadraticBezierCurve3(a, m, b).getPoints(60);
  }, [from.join(), to.join(), lift]);
  const n = Math.max(2, Math.floor(pts.length * Math.min(1, progress)));
  const head = pts[n - 1], prev = pts[Math.max(0, n - 4)];
  const dir = head.clone().sub(prev).normalize();
  const q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), dir);
  if (progress <= 0.01) return null;
  return (
    <group>
      <Line points={pts.slice(0, n)} color={color} lineWidth={width} dashed={dashed} dashSize={0.18} gapSize={0.14} transparent opacity={0.95} />
      <mesh position={head} quaternion={q}><coneGeometry args={[0.13, 0.34, 14]} /><meshBasicMaterial color={color} /></mesh>
    </group>
  );
};

/** soft vertical glow cylinder – volumetric light shaft impression */
export const Shaft: React.FC<{ position: [number, number, number]; color?: string; opacity?: number; h?: number; r?: number }> = ({ position, color = "#ffd9a0", opacity = 0.08, h = 8, r = 0.6 }) => (
  <mesh position={position}><cylinderGeometry args={[r * 0.3, r, h, 24, 1, true]} /><meshBasicMaterial color={color} transparent opacity={opacity} side={THREE.DoubleSide} depthWrite={false} blending={THREE.AdditiveBlending} /></mesh>
);

/** Drives the camera each frame (Remotion renders frames independently, so no useFrame) */
export const CamRig: React.FC<{ pos: [number, number, number]; target: [number, number, number]; fov?: number }> = ({ pos, target, fov }) => {
  const { camera } = useThree();
  camera.position.set(...pos);
  camera.lookAt(...target);
  if (fov && (camera as THREE.PerspectiveCamera).fov !== fov) { (camera as THREE.PerspectiveCamera).fov = fov; camera.updateProjectionMatrix(); }
  return null;
};
