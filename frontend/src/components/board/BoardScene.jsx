import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { Canvas, useThree } from '@react-three/fiber';
import * as THREE from 'three';
import { BOARD_CASES, BOARD_ORIGINAL } from '../../data/boardCases';
import { MOBILE_LAYOUT_MQ } from './boardLayout';
import Card from './Card';
import Original from './Original';
import Rig from './Rig';
import Threads from './Threads';

function isPhoneViewport() {
  if (typeof window === 'undefined') return false;
  return window.matchMedia?.('(pointer: coarse)').matches || window.matchMedia?.(MOBILE_LAYOUT_MQ).matches;
}
function getBgHex() {
  if (typeof document === 'undefined') return '#f5f8fc';
  const val = getComputedStyle(document.documentElement).getPropertyValue('--bg').trim();
  return val || '#f5f8fc';
}

function InvalidateBridge({ invalidateRef }) {
  const { invalidate } = useThree();
  useEffect(() => {
    // eslint-disable-next-line react-hooks/immutability -- exposes R3F invalidate() to parent scroll/focus handlers
    invalidateRef.current = invalidate;
    return () => {
      invalidateRef.current = null;
    };
  }, [invalidate, invalidateRef]);
  return null;
}

export default function BoardScene({
  progressRef,
  focusedId,
  labelRefs,
  onSelectCard,
  onHoverCard,
  onLoadProgress,
  onFirstFrame,
  invalidateRef,
  hudHeightRef,
  sheetHeightRef,
  textRectRef,
  isMobileRef,
}) {
  const bgHex = useMemo(() => getBgHex(), []);
  const phoneMode = useMemo(() => isPhoneViewport(), []);
  const dampedProgressRef = useRef(0);
  const cardWorldRefs = useRef({});
  const [textures, setTextures] = useState({});

  useEffect(() => {
    const entries = [
      ['original', BOARD_ORIGINAL.image],
      ...BOARD_CASES.map((c) => [c.id, c.image]),
    ];
    const loader = new THREE.TextureLoader();
    const loadedMap = {};
    let settled = 0;
    let cancelled = false;

    entries.forEach(([key, url]) => {
      loader.load(
        url,
        (tex) => {
          if (cancelled) {
            tex.dispose();
            return;
          }
          tex.colorSpace = THREE.SRGBColorSpace;
          tex.anisotropy = 4;
          tex.generateMipmaps = true;
          tex.needsUpdate = true;
          loadedMap[key] = tex;
          settled += 1;
          onLoadProgress?.(Math.round((settled / entries.length) * 100));
          if (settled === entries.length) {
            setTextures({ ...loadedMap });
            requestAnimationFrame(() => invalidateRef.current?.());
          }
        },
        undefined,
        () => {
          settled += 1;
          onLoadProgress?.(Math.round((settled / entries.length) * 100));
          if (settled === entries.length && !cancelled) {
            setTextures({ ...loadedMap });
            requestAnimationFrame(() => invalidateRef.current?.());
          }
        }
      );
    });

    return () => {
      cancelled = true;
      Object.values(loadedMap).forEach((t) => t.dispose());
    };
  }, [onLoadProgress, invalidateRef]);

  useEffect(() => {
    invalidateRef.current?.();
  }, [focusedId, invalidateRef]);

  const handleCardMatrixUpdate = useCallback((id, worldVec) => {
    if (!cardWorldRefs.current[id]) {
      cardWorldRefs.current[id] = new THREE.Vector3();
    }
    cardWorldRefs.current[id].copy(worldVec);
  }, []);

  const handleHoverChange = useCallback(
    (id, hovered) => {
      onHoverCard?.(hovered ? id : null);
      invalidateRef.current?.();
    },
    [onHoverCard, invalidateRef]
  );

  return (
    <div
      className="board-canvas-wrap"
      aria-hidden="true"
      onPointerMove={() => {
        if (!document.hidden) invalidateRef.current?.();
      }}
    >
      <Canvas
        frameloop="demand"
        dpr={phoneMode ? [1, 1.25] : [1, 1.5]}
        shadows={false}
        camera={{ fov: 42, near: 0.1, far: 60, position: [0, 0.05, 4.0] }}
        gl={{ antialias: true, powerPreference: 'high-performance' }}
        onPointerMissed={() => {
          if (focusedId) onSelectCard?.(null);
        }}
      >
        <color attach="background" args={[bgHex]} />
        <fog attach="fog" args={[bgHex, 9, 25]} />
        <hemisphereLight args={['#ffffff', '#d8e2f0', 1.15]} />
        <directionalLight position={[-4, 6, 5]} intensity={1.1} color="#fff9f0" />

        <InvalidateBridge invalidateRef={invalidateRef} />
        <Rig
          progressRef={progressRef}
          dampedProgressRef={dampedProgressRef}
          focusedId={focusedId}
          cardWorldRefs={cardWorldRefs}
          labelRefs={labelRefs}
          hudHeightRef={hudHeightRef}
          sheetHeightRef={sheetHeightRef}
          textRectRef={textRectRef}
          isMobileRef={isMobileRef}
          onFirstFrame={onFirstFrame}
        />
        <Original texture={textures.original} />
        {BOARD_CASES.map((item, idx) => (
          <Card
            key={item.id}
            item={item}
            index={idx}
            texture={textures[item.id]}
            dampedProgressRef={dampedProgressRef}
            isFocused={focusedId === item.id}
            disableHover={phoneMode}
            onSelect={onSelectCard}
            onHoverChange={handleHoverChange}
            onCardMatrixUpdate={handleCardMatrixUpdate}
          />
        ))}
        <Threads dampedProgressRef={dampedProgressRef} />
      </Canvas>
    </div>
  );
}
