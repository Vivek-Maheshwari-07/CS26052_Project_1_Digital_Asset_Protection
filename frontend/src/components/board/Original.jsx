import { useEffect, useMemo, useRef } from 'react';
import { useFrame } from '@react-three/fiber';
import * as THREE from 'three';
import { BOARD_ORIGINAL } from '../../data/boardCases';
import { ORIGINAL_POS, ORIGINAL_SIZE } from './boardLayout';

function makeSealTexture(brandColor) {
  const canvas = document.createElement('canvas');
  canvas.width = 128;
  canvas.height = 128;
  const ctx = canvas.getContext('2d');
  ctx.clearRect(0, 0, 128, 128);

  ctx.beginPath();
  ctx.arc(64, 64, 56, 0, Math.PI * 2);
  ctx.fillStyle = brandColor;
  ctx.fill();

  ctx.lineWidth = 5;
  ctx.strokeStyle = '#ffffff';
  ctx.stroke();

  ctx.beginPath();
  ctx.moveTo(40, 66);
  ctx.lineTo(56, 82);
  ctx.lineTo(88, 48);
  ctx.lineWidth = 10;
  ctx.lineCap = 'round';
  ctx.lineJoin = 'round';
  ctx.strokeStyle = '#ffffff';
  ctx.stroke();

  const tex = new THREE.CanvasTexture(canvas);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

function makeTagTexture(text, inkColor, surfaceColor) {
  const canvas = document.createElement('canvas');
  canvas.width = 512;
  canvas.height = 64;
  const ctx = canvas.getContext('2d');
  ctx.fillStyle = surfaceColor;
  ctx.fillRect(0, 0, 512, 64);

  ctx.fillStyle = inkColor;
  ctx.font = '600 22px "IBM Plex Mono", ui-monospace, monospace';
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.fillText(text, 256, 33);

  const tex = new THREE.CanvasTexture(canvas);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

function makeShadowTexture() {
  const canvas = document.createElement('canvas');
  canvas.width = 128;
  canvas.height = 128;
  const ctx = canvas.getContext('2d');
  const grad = ctx.createRadialGradient(64, 64, 12, 64, 64, 62);
  grad.addColorStop(0, 'rgba(11, 27, 51, 0.20)');
  grad.addColorStop(1, 'rgba(11, 27, 51, 0.0)');
  ctx.fillStyle = grad;
  ctx.fillRect(0, 0, 128, 128);
  return new THREE.CanvasTexture(canvas);
}

export default function Original({ texture }) {
  const groupRef = useRef(null);

  const { brandHex, inkHex, surfaceHex } = useMemo(() => {
    if (typeof document === 'undefined') {
      return { brandHex: '#1d4ed8', inkHex: '#0b1b33', surfaceHex: '#eaf1fe' };
    }
    const cs = getComputedStyle(document.documentElement);
    return {
      brandHex: cs.getPropertyValue('--brand').trim() || '#1d4ed8',
      inkHex: cs.getPropertyValue('--ink').trim() || '#0b1b33',
      surfaceHex: cs.getPropertyValue('--brand-soft').trim() || '#eaf1fe',
    };
  }, []);

  const sealTex = useMemo(() => makeSealTexture(brandHex), [brandHex]);
  const tagTex = useMemo(
    () => makeTagTexture(`${BOARD_ORIGINAL.registeredLabel} · SHA-256 ${BOARD_ORIGINAL.shaShort}`, inkHex, surfaceHex),
    [inkHex, surfaceHex]
  );
  const shadowTex = useMemo(() => makeShadowTexture(), []);

  const frameGeo = useMemo(
    () => new THREE.BoxGeometry(ORIGINAL_SIZE.width, ORIGINAL_SIZE.height, ORIGINAL_SIZE.depth),
    []
  );
  const photoGeo = useMemo(
    () => new THREE.PlaneGeometry(ORIGINAL_SIZE.width - 0.14, ORIGINAL_SIZE.height - 0.28),
    []
  );
  const sealGeo = useMemo(() => new THREE.CircleGeometry(0.15, 32), []);
  const tagGeo = useMemo(() => new THREE.PlaneGeometry(ORIGINAL_SIZE.width - 0.14, 0.16), []);
  const shadowGeo = useMemo(
    () => new THREE.PlaneGeometry(ORIGINAL_SIZE.width * 1.25, ORIGINAL_SIZE.height * 1.15),
    []
  );

  const frameMat = useMemo(
    () => new THREE.MeshStandardMaterial({ color: '#ffffff', roughness: 0.75, metalness: 0.02 }),
    []
  );
  const photoMat = useMemo(
    () => new THREE.MeshBasicMaterial({ map: texture || null, color: texture ? '#ffffff' : '#dbe4f0' }),
    [texture]
  );
  const sealMat = useMemo(
    () => new THREE.MeshBasicMaterial({ map: sealTex, transparent: true }),
    [sealTex]
  );
  const tagMat = useMemo(() => new THREE.MeshBasicMaterial({ map: tagTex }), [tagTex]);
  const shadowMat = useMemo(
    () => new THREE.MeshBasicMaterial({ map: shadowTex, transparent: true, depthWrite: false }),
    [shadowTex]
  );

  useEffect(() => {
    return () => {
      sealTex.dispose();
      tagTex.dispose();
      shadowTex.dispose();
      frameGeo.dispose();
      photoGeo.dispose();
      sealGeo.dispose();
      tagGeo.dispose();
      shadowGeo.dispose();
      frameMat.dispose();
      photoMat.dispose();
      sealMat.dispose();
      tagMat.dispose();
      shadowMat.dispose();
    };
  }, [
    sealTex,
    tagTex,
    shadowTex,
    frameGeo,
    photoGeo,
    sealGeo,
    tagGeo,
    shadowGeo,
    frameMat,
    photoMat,
    sealMat,
    tagMat,
    shadowMat,
  ]);

  useFrame((state) => {
    const g = groupRef.current;
    if (!g) return;
    const t = state.clock.elapsedTime;
    // eslint-disable-next-line react-hooks/immutability -- R3F frame loop mutates Three.js Object3D transforms directly
    g.position.y = ORIGINAL_POS[1] + Math.sin(t * 0.6) * 0.015;
    // eslint-disable-next-line react-hooks/immutability -- R3F frame loop mutates Three.js Object3D rotation directly
    g.rotation.y = Math.sin(t * 0.45) * 0.018;
  });

  return (
    <group ref={groupRef} position={ORIGINAL_POS}>
      <mesh geometry={shadowGeo} material={shadowMat} position={[0, -0.08, -0.05]} />
      <mesh geometry={frameGeo} material={frameMat} />
      <mesh geometry={photoGeo} material={photoMat} position={[0, 0.07, ORIGINAL_SIZE.depth / 2 + 0.002]} />
      <mesh
        geometry={tagGeo}
        material={tagMat}
        position={[0, -ORIGINAL_SIZE.height / 2 + 0.14, ORIGINAL_SIZE.depth / 2 + 0.002]}
      />
      <mesh
        geometry={sealGeo}
        material={sealMat}
        position={[ORIGINAL_SIZE.width / 2 - 0.14, ORIGINAL_SIZE.height / 2 - 0.14, ORIGINAL_SIZE.depth / 2 + 0.008]}
      />
    </group>
  );
}
