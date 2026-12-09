import React, {useMemo} from 'react';
import {AbsoluteFill, interpolate, useCurrentFrame, useVideoConfig, Easing, random} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import {useThree} from '@react-three/fiber';
import * as THREE from 'three';

const grad = (() => { const d = new Uint8Array([80, 160, 220, 255]); const t = new THREE.DataTexture(d, 4, 1, THREE.RedFormat); t.minFilter = t.magFilter = THREE.NearestFilter; t.needsUpdate = true; return t; })();
const Toon: React.FC<{c: string; e?: string}> = ({c, e}) => <meshToonMaterial color={c} gradientMap={grad} emissive={e ?? '#000'} />;
const Part: React.FC<{geo: React.ReactNode; c: string; p?: [number, number, number]; r?: [number, number, number]; s?: number}> = ({geo, c, p = [0, 0, 0], r = [0, 0, 0], s = 1.04}) => (
  <group position={p} rotation={r}>
    <mesh castShadow>{geo}<Toon c={c} /></mesh>
    <mesh scale={[s, s, s]}>{geo}<meshBasicMaterial color="#141018" side={THREE.BackSide} /></mesh>
  </group>
);
const CamLook: React.FC<{x: number; y: number; z: number}> = ({x, y, z}) => { const {camera} = useThree(); camera.lookAt(x, y, z); return null; };

const hullShape = (() => {
  const s = new THREE.Shape();
  s.moveTo(-3.2, 0.0); s.lineTo(2.6, 0.0); s.quadraticCurveTo(3.9, 0.15, 4.3, 1.1); s.lineTo(-3.5, 1.1); s.lineTo(-3.2, 0.0);
  return s;
})();

const Flag: React.FC<{f: number}> = ({f}) => {
  const w = 0.9, h = 0.6, segs = 12;
  return <group position={[-2.9, 3.55, 0]}>
    {[0, 1, 2].map((band) => (
      <mesh key={band} position={[w / 2, h / 2 - band * h / 3 - h / 6 + 0.0, 0]} rotation={[0, Math.sin(f * 0.25 + band) * 0.15, 0]}>
        <planeGeometry args={[w, h / 3, segs, 1]} />
        <meshBasicMaterial color={['#ff9933', '#ffffff', '#138808'][band]} side={THREE.DoubleSide} />
      </mesh>))}
    <mesh position={[w / 2, 0, 0.01]}><ringGeometry args={[0.05, 0.075, 24]} /><meshBasicMaterial color="#000080" side={THREE.DoubleSide} /></mesh>
  </group>;
};

const Ship: React.FC<{f: number}> = ({f}) => {
  const bob = Math.sin(f * 0.09) * 0.12, roll = Math.sin(f * 0.07) * 0.035, pitch = Math.sin(f * 0.11) * 0.02;
  return (
    <group position={[0, -0.55 + bob, 0]} rotation={[roll, 0, pitch]}>
      <group position={[0, 0, -0.9]}>
        <mesh castShadow><extrudeGeometry args={[hullShape, {depth: 1.8, bevelEnabled: true, bevelSize: 0.08, bevelThickness: 0.08, bevelSegments: 2}]} /><Toon c="#3b4a5c" /></mesh>
      </group>
      <Part geo={<boxGeometry args={[7.4, 0.12, 1.9]} />} c="#b8433a" p={[0.4, 0.06, 0]} s={1.01} />
      <Part geo={<boxGeometry args={[7.6, 0.1, 2.0]} />} c="#d9d3c5" p={[0.35, 1.15, 0]} s={1.01} />
      <Part geo={<boxGeometry args={[2.6, 0.75, 1.4]} />} c="#efe9dc" p={[-0.4, 1.6, 0]} />
      <Part geo={<boxGeometry args={[1.5, 0.6, 1.1]} />} c="#efe9dc" p={[-0.6, 2.25, 0]} />
      {[-1.4, -0.9, -0.4, 0.1, 0.6].map((x, i) => <mesh key={i} position={[x, 1.62, 0.71]}><circleGeometry args={[0.1, 16]} /><meshBasicMaterial color="#2a3442" /></mesh>)}
      <Part geo={<cylinderGeometry args={[0.32, 0.38, 1.1, 32]} />} c="#e0a23a" p={[0.6, 2.4, 0]} />
      <Part geo={<cylinderGeometry args={[0.34, 0.34, 0.18, 32]} />} c="#1c1c22" p={[0.6, 2.98, 0]} s={1.02} />
      <Part geo={<cylinderGeometry args={[0.05, 0.05, 3.2, 12]} />} c="#8b6a45" p={[-2.9, 2.6, 0]} />
      <Part geo={<cylinderGeometry args={[0.05, 0.05, 2.4, 12]} />} c="#8b6a45" p={[2.6, 2.3, 0]} />
      <Flag f={f} />
    </group>
  );
};

const Smoke: React.FC<{f: number}> = ({f}) => {
  const ps = useMemo(() => Array.from({length: 40}, (_, i) => ({t0: i * 4, sz: 0.12 + random(`z${i}`) * 0.12})), []);
  return <>{ps.map((p, i) => {
    const a = ((f - p.t0) % 160 + 160) % 160; const s = p.sz * (0.6 + a * 0.012); const op = Math.max(0, 0.8 - a / 140);
    return <mesh key={i} position={[0.6 - a * 0.035, 3.1 + a * 0.012, Math.sin(i) * 0.2]} scale={[s, s, s]}><icosahedronGeometry args={[1, 1]} /><meshToonMaterial color="#cfcac2" gradientMap={grad} transparent opacity={op} /></mesh>;
  })}</>;
};

const Sea: React.FC<{f: number}> = ({f}) => {
  const waves = useMemo(() => Array.from({length: 90}, (_, i) => ({x: (random(`x${i}`) - 0.5) * 60, z: -random(`zz${i}`) * 40 + 6, s: 0.4 + random(`s${i}`) * 0.7})), []);
  return <group>
    <mesh receiveShadow rotation={[-Math.PI / 2, 0, 0]} position={[0, -0.5, 0]}><planeGeometry args={[200, 200]} /><meshToonMaterial color="#1f6fa8" gradientMap={grad} /></mesh>
    {waves.map((w, i) => { const x = ((w.x + f * 0.09 + 30) % 60) - 30; return (
      <mesh key={i} position={[x, -0.45, w.z]} rotation={[-Math.PI / 2, 0, 0]} scale={[w.s * 1.8, w.s * 0.35, 1]}><circleGeometry args={[0.5, 16]} /><meshBasicMaterial color="#8fd3ff" transparent opacity={0.55 + 0.3 * Math.sin(f * 0.1 + i)} /></mesh>);})}
    {Array.from({length: 26}, (_, i) => { const a = ((f * 0.8 + i * 6) % 156); return (
      <mesh key={'w' + i} position={[-3.6 - a * 0.09, -0.42, (random(`w${i}`) - 0.5) * (0.6 + a * 0.03)]} rotation={[-Math.PI / 2, 0, 0]} scale={[0.5 + a * 0.01, 0.3, 1]}><circleGeometry args={[0.5, 12]} /><meshBasicMaterial color="#ffffff" transparent opacity={Math.max(0, 0.85 - a / 156)} /></mesh>);})}
  </group>;
};

const Gulls: React.FC<{f: number}> = ({f}) => <>{[0, 1, 2].map((i) => {
  const x = -6 + ((f * 0.03 + i * 3) % 14), y = 5.5 + i * 0.6 + Math.sin(f * 0.1 + i) * 0.2, flap = Math.sin(f * 0.4 + i) * 0.5;
  return <group key={i} position={[x, y, -4 - i]}>
    <mesh rotation={[0, 0, 0.4 + flap]} position={[-0.25, 0, 0]}><boxGeometry args={[0.5, 0.05, 0.05]} /><meshBasicMaterial color="#222" /></mesh>
    <mesh rotation={[0, 0, -0.4 - flap]} position={[0.25, 0, 0]}><boxGeometry args={[0.5, 0.05, 0.05]} /><meshBasicMaterial color="#222" /></mesh>
  </group>;})}</>;

export const ToonShip: React.FC = () => {
  const f = useCurrentFrame(); const {width, height, durationInFrames} = useVideoConfig();
  const t = f / durationInFrames;
  const cx = interpolate(t, [0, 1], [12, -7], {easing: Easing.inOut(Easing.sin)});
  const cy = interpolate(t, [0, 1], [4.2, 3.0]);
  const cz = interpolate(t, [0, 1], [25, 22]);
  return (
    <AbsoluteFill style={{background: 'linear-gradient(#2b1d4a, #c8577a 45%, #f6b36b 62%, #ffd9a0)'}}>
      <div style={{position: 'absolute', left: 620, top: 820, width: 260, height: 260, borderRadius: 130, background: 'radial-gradient(#fff3c4, #ffc36b 60%, rgba(255,180,90,0))'}} />
      <ThreeCanvas width={width} height={height} shadows camera={{fov: 40, position: [cx, cy, cz]}}>
        <CamLook x={0} y={1.3} z={0} />
        <hemisphereLight args={['#ffd7b0', '#1b3c5c', 1.0]} />
        <directionalLight castShadow position={[6, 8, 5]} intensity={2.0} color="#ffe2c0" />
        <Sea f={f} /><Ship f={f} /><Smoke f={f} /><Gulls f={f} />
      </ThreeCanvas>
    </AbsoluteFill>
  );
};
