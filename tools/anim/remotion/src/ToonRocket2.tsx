import React, {useMemo} from 'react';
import {AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig, Easing, random} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import * as THREE from 'three';

const grad = (() => { const d = new Uint8Array([70, 150, 210, 255]); const t = new THREE.DataTexture(d, 4, 1, THREE.RedFormat); t.minFilter = t.magFilter = THREE.NearestFilter; t.needsUpdate = true; return t; })();
const Toon: React.FC<{c: string; e?: string}> = ({c, e}) => <meshToonMaterial color={c} gradientMap={grad} emissive={e ?? '#000'} />;
// inverted-hull outline: same geometry, slightly bigger, back faces, black
const Out: React.FC<{children: React.ReactNode; s?: number}> = ({children, s = 1.06}) => (
  <group scale={[s, s, s]}>{React.Children.map(children as any, (ch: any) => React.cloneElement(ch, {}, ch.props.children[0], <meshBasicMaterial color="#141018" side={THREE.BackSide} />))}</group>
);
const Part: React.FC<{geo: React.ReactNode; c: string; p?: [number, number, number]; r?: [number, number, number]; s?: number}> = ({geo, c, p = [0, 0, 0], r = [0, 0, 0], s = 1.05}) => (
  <group position={p} rotation={r}>
    <mesh castShadow>{geo}<Toon c={c} /></mesh>
    <mesh scale={[s, s, s]}>{geo}<meshBasicMaterial color="#141018" side={THREE.BackSide} /></mesh>
  </group>
);

const Rocket: React.FC<{f: number}> = ({f}) => {
  const lift = interpolate(f, [45, 170], [0, 9], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.in(Easing.quad)});
  const rumble = f > 15 && f < 60 ? (random(`r${f}`) - 0.5) * 0.08 : 0;
  return (
    <group position={[rumble, -2.2 + lift, 0]} rotation={[0, f * 0.012, rumble * 0.4]}>
      <Part geo={<cylinderGeometry args={[0.55, 0.62, 2.6, 48]} />} c="#f4f1ea" />
      <Part geo={<coneGeometry args={[0.55, 1.1, 48]} />} c="#ff8a1f" p={[0, 1.85, 0]} />
      <Part geo={<cylinderGeometry args={[0.63, 0.63, 0.22, 48]} />} c="#ff8a1f" p={[0, 0.7, 0]} s={1.03} />
      <Part geo={<cylinderGeometry args={[0.63, 0.63, 0.22, 48]} />} c="#1e9e4a" p={[0, -0.9, 0]} s={1.03} />
      <Part geo={<sphereGeometry args={[0.22, 32, 32]} />} c="#58c4ff" p={[0, 0.25, 0.52]} s={1.12} />
      {[0, 1, 2].map((i) => {
        const a = (i * 2 * Math.PI) / 3;
        return <Part key={i} geo={<boxGeometry args={[0.08, 0.9, 0.55]} />} c="#1e9e4a" p={[Math.sin(a) * 0.72, -1.15, Math.cos(a) * 0.72]} r={[0, a, 0]} s={1.08} />;
      })}
      {f > 12 && (
        <group position={[0, -1.75, 0]}>
          <mesh scale={[1, 1.2 + 0.35 * Math.sin(f * 1.9), 1]} position={[0, -0.45, 0]} rotation={[Math.PI, 0, 0]}><coneGeometry args={[0.42, 1.3, 32]} /><meshBasicMaterial color="#ffb02e" /></mesh>
          <mesh scale={[1, 1.1 + 0.3 * Math.sin(f * 2.3), 1]} position={[0, -0.3, 0]} rotation={[Math.PI, 0, 0]}><coneGeometry args={[0.24, 0.9, 32]} /><meshBasicMaterial color="#fff3b0" /></mesh>
          <pointLight color="#ffb347" intensity={6} distance={7} />
        </group>
      )}
    </group>
  );
};

const Smoke: React.FC<{f: number}> = ({f}) => {
  const ps = useMemo(() => Array.from({length: 70}, (_, i) => ({t0: 14 + i * 1.6, dir: random(`d${i}`) * Math.PI * 2, sp: 0.03 + random(`s${i}`) * 0.05, sz: 0.35 + random(`z${i}`) * 0.5})), []);
  return <>{ps.map((p, i) => {
    const a = f - p.t0; if (a < 0) return null;
    const x = Math.cos(p.dir) * a * p.sp * 2.2; const z = Math.sin(p.dir) * a * p.sp - 0.5;
    const y = -4.1 + Math.min(a * 0.015, 0.8); const s = p.sz * (0.6 + a * 0.035); const op = Math.max(0, 1 - a / 95);
    return <mesh key={i} position={[x, y, z]} scale={[s, s * 0.8, s]}><icosahedronGeometry args={[1, 1]} /><meshToonMaterial color="#f2efe9" gradientMap={grad} transparent opacity={op} /></mesh>;
  })}</>;
};

const Clouds: React.FC<{f: number}> = ({f}) => (
  <>{[[-4, 5, -6], [3.5, 8, -7], [-2.5, 11, -6], [4, 14, -8]].map(([x, y, z], i) => (
    <group key={i} position={[x + Math.sin(f * 0.01 + i) * 0.3, y, z]}>
      {[[0, 0, 1.1], [0.9, -0.2, 0.8], [-0.9, -0.25, 0.75], [0.3, 0.4, 0.7]].map(([cx, cy, r], j) => (
        <mesh key={j} position={[cx, cy, 0]}><sphereGeometry args={[r, 24, 24]} /><meshToonMaterial color="#ffffff" gradientMap={grad} /></mesh>))}
    </group>))}</>
);

const Pad: React.FC = () => (
  <group position={[0, -4.25, 0]}>
    <mesh receiveShadow rotation={[-Math.PI / 2, 0, 0]} position={[0, -0.05, 0]}><circleGeometry args={[30, 64]} /><meshToonMaterial color="#4f9a55" gradientMap={grad} /></mesh>
    <Part geo={<cylinderGeometry args={[1.6, 1.8, 0.35, 48]} />} c="#8a8f98" p={[0, 0.12, 0]} s={1.02} />
    <Part geo={<boxGeometry args={[0.22, 3.4, 0.22]} />} c="#d9483b" p={[1.5, 1.8, -0.3]} />
    <Part geo={<boxGeometry args={[0.8, 0.12, 0.12]} />} c="#d9483b" p={[1.1, 2.4, -0.3]} />
  </group>
);

export const ToonRocket2: React.FC = () => {
  const f = useCurrentFrame(); const {fps, width, height} = useVideoConfig();
  const camY = interpolate(f, [0, 60, 180], [-1.0, -0.6, 6.5], {extrapolateRight: 'clamp', easing: Easing.inOut(Easing.cubic)});
  const camZ = interpolate(f, [0, 180], [12, 14.5]);
  const count = f < 15 ? '3' : f < 30 ? '2' : f < 45 ? '1' : 'LIFT OFF!';
  const pop = spring({frame: f % 15, fps, config: {damping: 8, stiffness: 160}});
  const sky = interpolate(f, [0, 180], [0, 1]);
  return (
    <AbsoluteFill style={{background: `linear-gradient(hsl(212,70%,${16 + sky * 10}%), hsl(205,75%,52%) 55%, hsl(30,90%,70%))`}}>
      <ThreeCanvas width={width} height={height} shadows camera={{fov: 38, position: [0, camY, camZ]}} onCreated={({camera}) => camera.lookAt(0, camY + 1.2, 0)}>
        <CamLook y={camY + 1.2} />
        <hemisphereLight args={['#bfe3ff', '#3c6b3f', 0.9]} />
        <directionalLight castShadow position={[5, 9, 6]} intensity={2.2} shadow-mapSize={[1024, 1024]} />
        <Clouds f={f} /><Pad /><Rocket f={f} /><Smoke f={f} />
      </ThreeCanvas>
      <div style={{position: 'absolute', top: 230, width: '100%', textAlign: 'center', transform: `scale(${f < 45 ? pop : spring({frame: f - 45, fps, config: {damping: 9}})})`,
        fontFamily: 'DejaVu Sans, sans-serif', fontWeight: 900, fontSize: f < 45 ? 220 : 120, color: '#fff', WebkitTextStroke: '6px #141018', textShadow: '0 10px 0 #141018'}}>{count}</div>
    </AbsoluteFill>
  );
};
import {useThree} from '@react-three/fiber';
const CamLook: React.FC<{y: number}> = ({y}) => { const {camera} = useThree(); camera.lookAt(0, y, 0); return null; };
