import React from "react";
import * as THREE from "three";
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { globeTexture, spherePos } from "../engine/geo";
import { Label, Pulse, Stars, dotTex } from "../components/three";
import { TitleBlock, TimelineRail } from "../components/overlays";
import { ease, easeOut } from "../theme";

const D2R = Math.PI / 180;
const lerp = (a: number, b: number, t: number) => a + (b - a) * t;

const AtmosphereShell: React.FC = () => (
  <mesh scale={1.14}>
    <sphereGeometry args={[1, 64, 64]} />
    <shaderMaterial transparent side={THREE.BackSide} depthWrite={false} blending={THREE.AdditiveBlending}
      vertexShader={`varying vec3 vN; void main(){ vN = normalize(normalMatrix * normal); gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }`}
      fragmentShader={`varying vec3 vN; void main(){ float i = pow(0.72 - dot(vN, vec3(0.,0.,1.)), 3.0); gl_FragColor = vec4(0.35,0.62,1.0,1.0) * i * 1.3; }`} />
  </mesh>
);

export const GlobeCore: React.FC<{ frame: number; lat: number; lon: number; dist: number; markers?: { lat: number; lon: number; label: string; dx?: number; dy?: number }[]; y?: number; markerFade?: number; glow?: { lat: number; lon: number; amount: number } }> = ({ frame, lat, lon, dist, markers = [], y = 0, markerFade = 1, glow }) => {
  const tex = React.useMemo(() => globeTexture(), []);
  return (
    <>
      <color attach="background" args={["#03060b"]} />
      <ambientLight intensity={1.15} />
      <directionalLight position={[-3, 2.5, 4]} intensity={2.2} color="#ffe6c4" />
      <directionalLight position={[4, -1, -2]} intensity={0.8} color="#4c7bd6" />
      <Stars count={900} radius={30} />
      <group position={[0, y, 0]}>
        <group rotation-x={lat * D2R * 0.95}>
          <group rotation-y={(-90 - lon) * D2R}>
            <mesh>
              <sphereGeometry args={[1, 96, 96]} />
              <meshStandardMaterial map={tex} emissiveMap={tex} emissive="#ffffff" emissiveIntensity={0.28} roughness={0.95} metalness={0} />
            </mesh>
            {glow && glow.amount > 0 && (() => { const gp = spherePos(glow.lat, glow.lon, 1.02); return (
              <sprite position={gp} scale={[0.95, 0.95, 1]}><spriteMaterial map={dotTex()} color="#ffbf66" transparent opacity={glow.amount * (0.55 + 0.12 * Math.sin(frame / 14))} depthTest={false} blending={THREE.AdditiveBlending} /></sprite>); })()}
            {markers.map((m, i) => {
              const p = spherePos(m.lat, m.lon, 1.004);
              const lp = spherePos(m.lat, m.lon, 1.0 + 0.06 * dist / 2);
              const s = (0.012 * dist);
              return (
                <group key={i}>
                  <Pulse position={p} frame={frame + i * 9} size={s} normal={p} appear={markerFade} />
                  <Label text={m.label} position={[lp[0] + (m.dx ?? 0) * 0.012 * dist, lp[1] + 0.006 * dist + (m.dy ?? 0) * 0.012 * dist, lp[2]]} height={0.017 * dist} color="#ffe2a8" opacity={markerFade} />
                </group>
              );
            })}
          </group>
        </group>
        <AtmosphereShell />
      </group>
    </>
  );
};

export const GlobeFocus: React.FC<{ props: any }> = ({ props }) => {
  const frame = useCurrentFrame();
  const { durationInFrames: dur, width, height } = useVideoConfig();
  const p = frame / dur;
  const startLon: number = props.startLon ?? props.focus.lon - 40;
  const lon = lerp(startLon, props.focus.lon, easeOut(Math.min(1, p * 1.25)));
  const lat = props.focus.lat * ease(Math.min(1, p * 3));
  const dist = lerp(props.startDist ?? 5.2, props.zoomTo ?? 2.2, easeOut(Math.min(1, p * 1.1)));
  const hasTL = !!props.timeline;
  return (
    <AbsoluteFill>
      <ThreeCanvas width={width} height={height} camera={{ fov: 40, position: [0, 0, dist], near: 0.05, far: 100 }}>
        <GlobeCore frame={frame} lat={lat} lon={lon} dist={dist} markers={props.markers} y={hasTL ? 0.0 : -0.1 * (dist - 1)} markerFade={ease((p - 0.15) / 0.2)} glow={props.glow ? { ...props.glow, amount: ease((p - 0.1) / 0.4) } : undefined} />
      </ThreeCanvas>
      <TitleBlock kicker={props.kicker} title={props.title} subtitle={props.subtitle} big={props.big} titleSize={props.titleSize} />
      {hasTL && <TimelineRail events={props.timeline} top={930} />}
    </AbsoluteFill>
  );
};
