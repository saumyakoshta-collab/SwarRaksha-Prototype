import { Canvas, useFrame } from '@react-three/fiber'
import { Environment, Float } from '@react-three/drei'
import { useRef } from 'react'

function CoreObject() {
  const meshRef = useRef()

  useFrame((state) => {
    if (!meshRef.current) return

    meshRef.current.rotation.x =
      state.clock.elapsedTime * 0.12

    meshRef.current.rotation.y =
      state.clock.elapsedTime * 0.18
  })

  return (
    <Float
      speed={1}
      rotationIntensity={0.08}
      floatIntensity={0.12}
    >
      <mesh ref={meshRef}>
        <icosahedronGeometry args={[1.25, 4]} />

        <meshPhysicalMaterial
          transmission={1}
          thickness={1}
          roughness={0.12}
          metalness={0.05}
          ior={1.45}
          clearcoat={1}
          clearcoatRoughness={0.08}
          transparent
          opacity={0.82}
        />
      </mesh>
    </Float>
  )
}

export default function VoiceCore() {
  return (
    <div className="voice-core">
      <div className="voice-core-canvas">
        <Canvas
          camera={{
            position: [0, 0, 6],
            fov: 42,
            near: 0.1,
            far: 100,
          }}
          dpr={[1, 2]}
        >
          <ambientLight intensity={1.1} />

          <directionalLight
            position={[3, 4, 5]}
            intensity={1.8}
          />

          <pointLight
            position={[-3, -2, 3]}
            intensity={1.2}
          />

          <CoreObject />

          <Environment preset="studio" />
        </Canvas>
      </div>

      <div className="voice-core-status">
        <div className="status-label">
          <span className="status-dot"></span>
          SYSTEM READY
        </div>

        <div className="status-subtitle">
          No active call analysis
        </div>
      </div>
    </div>
  )
}