import { useEffect, useMemo, useRef } from 'react';
import { useFrame, useThree } from '@react-three/fiber';
import * as THREE from 'three';
import { CARD_LAYOUT, CARD_SIZE, clamp01, easeOutCubic, getCardPos } from './boardLayout';

function makeShadowTexture() {
  const canvas = document.createElement('canvas');
  canvas.width = 128;
  canvas.height = 128;
  const ctx = canvas.getContext('2d');
  const grad = ctx.createRadialGradient(64, 64, 12, 64, 64, 62);
  grad.addColorStop(0, 'rgba(11, 27, 51, 0.18)');
  grad.addColorStop(1, 'rgba(11, 27, 51, 0.0)');
  ctx.fillStyle = grad;
  ctx.fillRect(0, 0, 128, 128);
  return new THREE.CanvasTexture(canvas);
}

export default function Card({
  item,
  index,
  texture,
  dampedProgressRef,
  isFocused,
  disableHover,
  onSelect,
  onHoverChange,
  onCardMatrixUpdate,
}) {
  const groupRef = useRef(null);
  const hoveredRef = useRef(false);
  const hoverLiftRef = useRef(0);
  const labelWorldVec = useMemo(() => new THREE.Vector3(), []);

  const { size } = useThree();
  const isPortrait = size.width < size.height;
  const layout = CARD_LAYOUT[item.id];
  const targetPos = getCardPos(item.id, isPortrait);
  const offscreenPos = useMemo(
    () => [layout.pos[0] * 2.8, layout.pos[1] * 2.6 + 1.2, layout.pos[2] - 6.0],
    [layout]
  );

  const shadowTex = useMemo(() => makeShadowTexture(), []);
  const frameGeo = useMemo(
    () => new THREE.BoxGeometry(CARD_SIZE.width, CARD_SIZE.height, CARD_SIZE.depth),
    []
  );
  const photoGeo = useMemo(
    () => new THREE.PlaneGeometry(CARD_SIZE.width - 0.12, CARD_SIZE.height - 0.14),
    []
  );
  const shadowGeo = useMemo(
    () => new THREE.PlaneGeometry(CARD_SIZE.width * 1.22, CARD_SIZE.height * 1.12),
    []
  );

  const frameMat = useMemo(
    () => new THREE.MeshStandardMaterial({ color: '#ffffff', roughness: 0.78, metalness: 0.02 }),
    []
  );
  const photoMat = useMemo(
    () => new THREE.MeshBasicMaterial({ map: texture || null, color: texture ? '#ffffff' : '#dbe4f0' }),
    [texture]
  );
  const shadowMat = useMemo(
    () => new THREE.MeshBasicMaterial({ map: shadowTex, transparent: true, depthWrite: false }),
    [shadowTex]
  );

  useEffect(() => {
    return () => {
      shadowTex.dispose();
      frameGeo.dispose();
      photoGeo.dispose();
      shadowGeo.dispose();
      frameMat.dispose();
      photoMat.dispose();
      shadowMat.dispose();
    };
  }, [shadowTex, frameGeo, photoGeo, shadowGeo, frameMat, photoMat, shadowMat]);

  useFrame((state, dt) => {
    const g = groupRef.current;
    if (!g) return;

    const p = dampedProgressRef.current ?? 0;
    const start = 0.15 + index * 0.022;
    const flyT = easeOutCubic(clamp01((p - start) / 0.12));

    const targetLift = hoveredRef.current || isFocused ? 0.15 : 0;
    hoverLiftRef.current = THREE.MathUtils.damp(hoverLiftRef.current, targetLift, 10, dt);
    if (Math.abs(hoverLiftRef.current - targetLift) > 0.002) {
      state.invalidate();
    }

    const t = state.clock.elapsedTime;
    const swayPosX = Math.sin(t * 0.7 + layout.phase) * 0.025 * flyT;
    const swayPosY = Math.cos(t * 0.55 + layout.phase) * 0.03 * flyT;
    const swayRotZ = Math.sin(t * 0.65 + layout.phase) * 0.026 * flyT;
    const swayRotY = Math.cos(t * 0.5 + layout.phase) * 0.022 * flyT;

    const x = THREE.MathUtils.lerp(offscreenPos[0], targetPos[0], flyT) + swayPosX;
    const y = THREE.MathUtils.lerp(offscreenPos[1], targetPos[1], flyT) + swayPosY;
    const z = THREE.MathUtils.lerp(offscreenPos[2], targetPos[2], flyT) + hoverLiftRef.current;

    // eslint-disable-next-line react-hooks/immutability -- R3F frame loop mutates Three.js Object3D transforms directly
    g.visible = flyT > 0.01;
    // eslint-disable-next-line react-hooks/immutability -- R3F frame loop mutates Three.js Object3D position directly
    g.position.set(x, y, z);
    // eslint-disable-next-line react-hooks/immutability -- R3F frame loop mutates Three.js Object3D rotation directly
    g.rotation.set(layout.rot[0], layout.rot[1] + swayRotY, layout.rot[2] + swayRotZ);

    if (onCardMatrixUpdate && g.visible) {
      labelWorldVec.set(0, -CARD_SIZE.height / 2 - 0.12, CARD_SIZE.depth / 2 + 0.02);
      g.updateMatrixWorld();
      labelWorldVec.applyMatrix4(g.matrixWorld);
      onCardMatrixUpdate(item.id, labelWorldVec);
    }
  });

  return (
    <group
      ref={groupRef}
      position={offscreenPos}
      onClick={(e) => {
        e.stopPropagation();
        onSelect?.(item.id);
      }}
      onPointerOver={(e) => {
        if (disableHover) return;
        e.stopPropagation();
        hoveredRef.current = true;
        document.body.style.cursor = 'pointer';
        onHoverChange?.(item.id, true);
      }}
      onPointerOut={(e) => {
        if (disableHover) return;
        e.stopPropagation();
        hoveredRef.current = false;
        document.body.style.cursor = '';
        onHoverChange?.(item.id, false);
      }}
    >
      <mesh geometry={shadowGeo} material={shadowMat} position={[0, -0.06, -0.04]} />
      <mesh geometry={frameGeo} material={frameMat} />
      <mesh geometry={photoGeo} material={photoMat} position={[0, 0, CARD_SIZE.depth / 2 + 0.002]} />
    </group>
  );
}
