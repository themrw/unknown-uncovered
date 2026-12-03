import React, {useMemo} from 'react';
import {AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig, Easing} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import * as THREE from 'three';

const toonGrad = () => {
  const d = new Uint8Array([60, 140, 255]);
  const t = new THREE.DataTexture(d, 3, 1, THREE.RedFormat); t.minFilter = t.magFilter = THREE.NearestFilter; t.needsUpdate = true; return t;
};

const Rocket: React.FC<{f: number}> = ({f}) => {
  const g = useMemo(toonGrad, []);
  const y = interpolate(f, [20, 140], [-3.2, 3.6], {extrapolateLeft: 'clamp', easing: Easing.in(Easing.cubic)});
  const shake = f > 10 && f < 22 ? Math.sin(f * 3) * 0.04 : 0;
  return (
    <group position={[shake, y, 0]} rotation={[0, f * 0.04, 0]}>
      <mesh><cylinderGeometry args={[0.45, 0.45, 2.2, 32]} /><meshToonMaterial color="#f2f2f2" gradientMap={g} /></mesh>
      <mesh position={[0, 1.45, 0]}><coneGeometry args={[0.45, 0.8, 32]} /><meshToonMaterial color="#ff7a1a" gradientMap={g} /></mesh>
      <mesh position={[0, 0.35, 0.43]}><cylinderGeometry args={[0.18, 0.18, 0.08, 24]} /><meshToonMaterial color="#2aa8ff" gradientMap={g} /></mesh>
      {[0, 1, 2, 3].map((i) => (
        <mesh key={i} position={[Math.cos(i * Math.PI / 2) * 0.55, -0.95, Math.sin(i * Math.PI / 2) * 0.55]} rotation={[0, -i * Math.PI / 2, 0]}>
          <boxGeometry args={[0.35, 0.6, 0.06]} /><meshToonMaterial color="#138808" gradientMap={g} />
        </mesh>
      ))}
      <mesh position={[0, -1.35, 0]} scale={[1, 1 + 0.25 * Math.sin(f * 1.7), 1]}><coneGeometry args={[0.35, 0.9, 24]} /><meshBasicMaterial color="#ffd23f" /></mesh>
    </group>
  );
};

const Puffs: React.FC<{f: number}> = ({f}) => {
  const items = useMemo(() => Array.from({length: 26}, (_, i) => ({x: (Math.random() - 0.5) * 2.2, t0: 10 + i * 4, s: 0.3 + Math.random() * 0.4})), []);
  return <>{items.map((p, i) => {
    const a = f - p.t0; if (a < 0) return null;
    const s = p.s * (1 + a * 0.05); const op = Math.max(0, 1 - a / 70);
    return <mesh key={i} position={[p.x * (1 + a * 0.02), -3.4 + a * 0.004, -0.5]} scale={[s, s, s]}><sphereGeometry args={[1, 16, 16]} /><meshToonMaterial color="#e8e8e8" transparent opacity={op} /></mesh>;
  })}</>;
};

export const ToonRocket: React.FC = () => {
  const f = useCurrentFrame(); const {fps, width, height} = useVideoConfig();
  const pop = spring({frame: f, fps, config: {damping: 9}});
  return (
    <AbsoluteFill style={{background: 'linear-gradient(#0b1d3a, #1d4e89 60%, #f6a04d)'}}>
      <ThreeCanvas width={width} height={height} camera={{fov: 40, position: [0, 0, 11]}}>
        <ambientLight intensity={0.6} /><directionalLight position={[4, 6, 5]} intensity={1.6} />
        <Rocket f={f} /><Puffs f={f} />
        <mesh position={[0, -4.6, 0]}><boxGeometry args={[12, 1.2, 4]} /><meshToonMaterial color="#3a7d44" /></mesh>
      </ThreeCanvas>
      <div style={{position: 'absolute', top: 260, width: '100%', textAlign: 'center', transform: `scale(${pop})`,
        fontFamily: 'sans-serif', fontWeight: 900, fontSize: 96, color: 'white', textShadow: '0 8px 24px #000a'}}>3… 2… 1… LAUNCH!</div>
    </AbsoluteFill>
  );
};
