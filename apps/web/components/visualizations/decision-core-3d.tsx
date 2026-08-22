"use client";

import { Float, MeshDistortMaterial, Sparkles } from "@react-three/drei";
import { Canvas, useFrame } from "@react-three/fiber";
import { useRef } from "react";
import type { Group } from "three";

import type { CoreStatus } from "./decision-core-svg";

const HEX: Record<CoreStatus, string> = {
  idle: "#E8C580",
  running: "#70D8C2",
  success: "#E8C580",
  warning: "#E4AA60",
  error: "#E26E6E",
};

interface Ring {
  r: number;
  rot: [number, number, number];
  n: number;
}
const RINGS: Ring[] = [
  { r: 2.0, rot: [0.25, 0, 0.0], n: 3 },
  { r: 1.62, rot: [1.15, 0, 0.5], n: 2 },
  { r: 2.32, rot: [-0.6, 0, -0.35], n: 2 },
];

function Orbits({ color, running }: { color: string; running: boolean }): JSX.Element {
  const group = useRef<Group>(null);
  useFrame((_, dt) => {
    if (group.current) group.current.rotation.y += dt * (running ? 0.55 : 0.2);
  });
  return (
    <group ref={group}>
      {RINGS.map((ring, i) => (
        <group key={i} rotation={ring.rot}>
          <mesh>
            <torusGeometry args={[ring.r, 0.006, 8, 90]} />
            <meshBasicMaterial color={color} transparent opacity={0.22} toneMapped={false} />
          </mesh>
          {Array.from({ length: ring.n }).map((_, n) => {
            const a = (n / ring.n) * Math.PI * 2;
            return (
              <mesh key={n} position={[Math.cos(a) * ring.r, 0, Math.sin(a) * ring.r]}>
                <sphereGeometry args={[0.075, 20, 20]} />
                <meshStandardMaterial
                  color={color}
                  emissive={color}
                  emissiveIntensity={2.4}
                  toneMapped={false}
                />
              </mesh>
            );
          })}
        </group>
      ))}
    </group>
  );
}

function Core({ color, running }: { color: string; running: boolean }): JSX.Element {
  return (
    <Float speed={running ? 2 : 1.1} rotationIntensity={0.5} floatIntensity={running ? 1 : 0.5}>
      <mesh>
        <icosahedronGeometry args={[0.95, 6]} />
        <MeshDistortMaterial
          color={color}
          emissive={color}
          emissiveIntensity={running ? 0.35 : 0.18}
          metalness={0.75}
          roughness={0.22}
          distort={running ? 0.36 : 0.2}
          speed={running ? 2.4 : 1.2}
        />
      </mesh>
      <mesh scale={1.02}>
        <icosahedronGeometry args={[0.95, 1]} />
        <meshBasicMaterial color={color} wireframe transparent opacity={0.14} toneMapped={false} />
      </mesh>
    </Float>
  );
}

export default function DecisionCore3DScene({
  status = "idle",
  size = 260,
}: {
  status?: CoreStatus;
  size?: number;
}): JSX.Element {
  const color = HEX[status];
  const running = status === "running";
  return (
    <Canvas
      dpr={[1, 2]}
      camera={{ position: [0, 0, 4.4], fov: 42 }}
      gl={{ alpha: true, antialias: true }}
      style={{ width: size, height: size }}
    >
      <ambientLight intensity={0.55} />
      <directionalLight position={[3, 4, 5]} intensity={2.4} color={color} />
      <directionalLight position={[-4, -2, -3]} intensity={0.8} color="#ffffff" />
      <Core color={color} running={running} />
      <Orbits color={color} running={running} />
      <Sparkles count={40} scale={6} size={2.2} speed={running ? 0.5 : 0.15} color={color} opacity={0.5} />
    </Canvas>
  );
}
