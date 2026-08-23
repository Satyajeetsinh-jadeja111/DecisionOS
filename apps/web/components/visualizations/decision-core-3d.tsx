"use client";

import { Float, Sparkles } from "@react-three/drei";
import { Canvas, useFrame } from "@react-three/fiber";
import { useRef } from "react";
import type { Group, Mesh } from "three";
import { MathUtils } from "three";

import type { CoreStatus } from "./decision-core-svg";

// Champagne primary, jade accent — status recolors and re-paces, never garish.
const HEX: Record<CoreStatus, { core: string; node: string; dim: number; speed: number }> = {
  idle: { core: "#E8C580", node: "#55C5B2", dim: 1, speed: 1 },
  running: { core: "#F4DCA8", node: "#7ADAC7", dim: 1, speed: 1.9 },
  success: { core: "#E8C580", node: "#7ADAC7", dim: 1, speed: 0.7 },
  warning: { core: "#E4AD62", node: "#E4AD62", dim: 0.85, speed: 0.8 },
  error: { core: "#D96B6B", node: "#D96B6B", dim: 0.55, speed: 0.4 },
};

interface Ring {
  r: number;
  rot: [number, number, number];
  n: number;
  arc: number;
}
const RINGS: Ring[] = [
  { r: 1.95, rot: [0.32, 0, 0.0], n: 3, arc: 0.006 },
  { r: 1.58, rot: [1.2, 0, 0.5], n: 2, arc: 0.005 },
  { r: 2.3, rot: [-0.55, 0, -0.4], n: 2, arc: 0.004 },
];

function Orbits({ node, speed, detail }: { node: string; speed: number; detail: number }): JSX.Element {
  const group = useRef<Group>(null);
  useFrame((_, dt) => {
    if (group.current) group.current.rotation.y += dt * 0.22 * speed;
  });
  return (
    <group ref={group}>
      {RINGS.map((ring, i) => (
        <group key={i} rotation={ring.rot}>
          {/* thin orbital arc */}
          <mesh>
            <torusGeometry args={[ring.r, ring.arc, 6, detail > 1 ? 96 : 48]} />
            <meshBasicMaterial color={node} transparent opacity={0.2} toneMapped={false} />
          </mesh>
          {/* evidence nodes with a soft halo */}
          {Array.from({ length: ring.n }).map((_, k) => {
            const a = (k / ring.n) * Math.PI * 2;
            const pos: [number, number, number] = [Math.cos(a) * ring.r, 0, Math.sin(a) * ring.r];
            return (
              <group key={k} position={pos}>
                <mesh>
                  <sphereGeometry args={[0.07, 18, 18]} />
                  <meshStandardMaterial color={node} emissive={node} emissiveIntensity={2.6} toneMapped={false} />
                </mesh>
                <mesh>
                  <sphereGeometry args={[0.16, 16, 16]} />
                  <meshBasicMaterial color={node} transparent opacity={0.08} toneMapped={false} />
                </mesh>
              </group>
            );
          })}
        </group>
      ))}
    </group>
  );
}

function Crystal({ core, running, detail }: { core: string; running: boolean; detail: number }): JSX.Element {
  const inner = useRef<Mesh>(null);
  useFrame((_, dt) => {
    if (inner.current) {
      inner.current.rotation.y += dt * (running ? 0.5 : 0.16);
      inner.current.rotation.x += dt * 0.05;
    }
  });
  return (
    <Float speed={running ? 1.8 : 1} rotationIntensity={0.35} floatIntensity={running ? 0.9 : 0.5}>
      {/* faceted inner crystal (champagne, luminous) */}
      <mesh ref={inner}>
        <icosahedronGeometry args={[0.82, detail]} />
        <meshStandardMaterial
          color={core}
          emissive={core}
          emissiveIntensity={running ? 0.34 : 0.2}
          metalness={0.7}
          roughness={0.22}
          flatShading
        />
      </mesh>
      {/* translucent obsidian glass shell */}
      <mesh scale={1.28}>
        <icosahedronGeometry args={[0.82, 1]} />
        <meshStandardMaterial
          color="#14120E"
          metalness={0.4}
          roughness={0.1}
          transparent
          opacity={0.34}
        />
      </mesh>
      {/* champagne wire lattice */}
      <mesh scale={1.42}>
        <icosahedronGeometry args={[0.82, 1]} />
        <meshBasicMaterial color={core} wireframe transparent opacity={0.12} toneMapped={false} />
      </mesh>
    </Float>
  );
}

function Scene({ status, detail }: { status: CoreStatus; detail: number }): JSX.Element {
  const { core, node, dim, speed } = HEX[status];
  const running = status === "running";
  const root = useRef<Group>(null);
  // Subtle pointer parallax (magnetic response), lerped so it never snaps.
  useFrame((state) => {
    if (!root.current) return;
    root.current.rotation.y = MathUtils.lerp(root.current.rotation.y, state.pointer.x * 0.28, 0.05);
    root.current.rotation.x = MathUtils.lerp(root.current.rotation.x, -state.pointer.y * 0.2, 0.05);
  });
  return (
    <group ref={root}>
      <ambientLight intensity={0.45 * dim} />
      {/* internal light source */}
      <pointLight position={[0, 0, 0]} intensity={6 * dim} color={node} distance={4} />
      <directionalLight position={[3, 4, 5]} intensity={2.2 * dim} color={core} />
      <directionalLight position={[-4, -2, -3]} intensity={0.7} color="#ffffff" />
      <Crystal core={core} running={running} detail={detail} />
      <Orbits node={node} speed={speed} detail={detail} />
      <Sparkles count={detail > 1 ? 46 : 22} scale={6.5} size={2} speed={running ? 0.4 : 0.12} color={core} opacity={0.45 * dim} />
    </group>
  );
}

export default function DecisionCore3DScene({
  status = "idle",
  size = 260,
}: {
  status?: CoreStatus;
  size?: number;
}): JSX.Element {
  const detail = size >= 260 ? 3 : size >= 180 ? 2 : 1; // lower geometry on small/mobile
  return (
    <Canvas
      dpr={[1, 2]}
      camera={{ position: [0, 0, 4.6], fov: 42 }}
      gl={{ alpha: true, antialias: true }}
      style={{ width: size, height: size }}
    >
      <Scene status={status} detail={detail} />
    </Canvas>
  );
}
