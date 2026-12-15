import { useMemo, useRef } from 'react';
import { useFrame, useThree } from '@react-three/fiber';
import * as THREE from 'three';
import { CAMERA_KEYFRAMES, CARD_LAYOUT, clamp01, getCardPos } from './boardLayout';

export default function Rig({
  progressRef,
  dampedProgressRef,
  focusedId,
  cardWorldRefs,
  labelRefs,
  hudHeightRef,
  sheetHeightRef,
  textRectRef,
  isMobileRef,
  onFirstFrame,
}) {
  const { camera, scene, size } = useThree();
  const firstFrameFired = useRef(false);
  const focusBlendRef = useRef(0);

  const scratchRef = useRef(null);

  const { posCurve, lookCurve } = useMemo(() => {
    const posPoints = CAMERA_KEYFRAMES.map((k) => new THREE.Vector3(...k.pos));
    const lookPoints = CAMERA_KEYFRAMES.map((k) => new THREE.Vector3(...k.look));
    return {
      posCurve: new THREE.CatmullRomCurve3(posPoints, false, 'catmullrom', 0.5),
      lookCurve: new THREE.CatmullRomCurve3(lookPoints, false, 'catmullrom', 0.5),
    };
  }, []);

  useFrame((state, dt) => {
    if (!scratchRef.current) {
      scratchRef.current = {
        posVec: new THREE.Vector3(),
        lookVec: new THREE.Vector3(),
        focusPosVec: new THREE.Vector3(),
        focusLookVec: new THREE.Vector3(),
        finalLookVec: new THREE.Vector3(),
        projVec: new THREE.Vector3(),
        euler: new THREE.Euler(),
        normalVec: new THREE.Vector3(),
      };
    }
    const {
      posVec,
      lookVec,
      focusPosVec,
      focusLookVec,
      finalLookVec,
      projVec,
      euler,
      normalVec,
    } = scratchRef.current;
    if (!firstFrameFired.current) {
      firstFrameFired.current = true;
      onFirstFrame?.();
    }

    const target = clamp01(progressRef.current ?? 0);
    const prevP = dampedProgressRef.current ?? 0;
    const nextP = THREE.MathUtils.damp(prevP, target, 4, dt);
    // eslint-disable-next-line react-hooks/immutability -- shared mutable progress ref for 3D children
    dampedProgressRef.current = nextP;

    const focusTarget = focusedId ? 1 : 0;
    const prevF = focusBlendRef.current;
    const nextF = THREE.MathUtils.damp(prevF, focusTarget, 5.5, dt);
    focusBlendRef.current = nextF;

    const aspect = size.height > 0 ? size.width / size.height : 1.5;
    const isPortrait = aspect < 1;
    const targetFov = isPortrait ? 52 : 42;
    if (Math.abs(camera.fov - targetFov) > 0.1) {
      // eslint-disable-next-line react-hooks/immutability -- R3F camera FOV adapts to portrait vs landscape
      camera.fov = targetFov;
      camera.updateProjectionMatrix();
    }

    if (scene.fog) {
      // Disable fog washout on portrait phones while keeping desktop fog (9..25) unchanged
      // eslint-disable-next-line react-hooks/immutability -- R3F scene fog adapts to portrait distance
      scene.fog.near = isPortrait ? 999 : 9;
      // eslint-disable-next-line react-hooks/immutability -- R3F scene fog adapts to portrait distance
      scene.fog.far = isPortrait ? 1000 : 25;
    }

    posCurve.getPointAt(clamp01(nextP), posVec);
    lookCurve.getPointAt(clamp01(nextP), lookVec);

    const isPhoneLayout = Boolean(isMobileRef?.current);
    const rect = textRectRef?.current;
    const textCenterY = rect ? (rect.top + rect.bottom) * 0.5 : 0;
    const textAtTop = Boolean(rect && rect.bottom > 0 && textCenterY < size.height * 0.5);

    if (isPortrait) {
      const vTan = Math.tan((targetFov * Math.PI) / 360);
      const hTan = vTan * Math.max(0.35, aspect);
      const freeTop = textAtTop
        ? rect.bottom + 10
        : (hudHeightRef?.current || 72) + 24;
      const freeBottom = textAtTop
        ? size.height - 20
        : (rect?.top > 200 ? rect.top : size.height - 220) - 44;
      const freeH = Math.max(200, freeBottom - freeTop);
      const freeCenterPx = (freeTop + freeBottom) * 0.5;
      const targetNdcY = 1 - (2 * freeCenterPx) / Math.max(1, size.height);

      const minD_h = 2.85 / (hTan * 0.93);
      // Include z-offset for foreground card c5 (z = +0.75 vs look.z = -0.3) and frame/tilt margin
      const zOffset = aspect >= 0.6 ? 0.85 : 1.05;
      const minD_v = ((8.45 * 0.5 * size.height) / freeH) / vTan + zOffset;
      const fitD = Math.max(minD_h, minD_v);
      const fitLookX = 0.15;
      const fitLookY = 0.18 - targetNdcY * (fitD * vTan);

      const spreadBlend = clamp01((nextP - 0.12) / 0.08) * (1 - clamp01((nextP - 0.68) / 0.06))
        + clamp01((nextP - 0.84) / 0.06);
      const scene4Blend = clamp01((nextP - 0.66) / 0.06) * (1 - clamp01((nextP - 0.86) / 0.06));
      const boardBlend = clamp01(spreadBlend + scene4Blend);

      if (boardBlend < 0.999) {
        posVec.sub(lookVec).multiplyScalar(1.18).add(lookVec);
      }
      if (boardBlend > 0.001) {
        const targetPosX = fitLookX;
        const targetPosY = fitLookY + 0.15;
        const targetPosZ = -0.3 + fitD;
        lookVec.x = THREE.MathUtils.lerp(lookVec.x, fitLookX, boardBlend);
        lookVec.y = THREE.MathUtils.lerp(lookVec.y, fitLookY, boardBlend);
        lookVec.z = THREE.MathUtils.lerp(lookVec.z, -0.3, boardBlend);
        posVec.x = THREE.MathUtils.lerp(posVec.x, targetPosX, boardBlend);
        posVec.y = THREE.MathUtils.lerp(posVec.y, targetPosY, boardBlend);
        posVec.z = THREE.MathUtils.lerp(posVec.z, targetPosZ, boardBlend);
      }
    }

    const t = state.clock.elapsedTime;
    const driftScale = 1 - nextF * 0.7;
    posVec.x += Math.sin(t * 0.45) * 0.03 * driftScale;
    posVec.y += Math.cos(t * 0.35) * 0.02 * driftScale;

    if (focusedId && CARD_LAYOUT[focusedId]) {
      const layout = CARD_LAYOUT[focusedId];
      const cardPos = getCardPos(focusedId, isPortrait);
      euler.set(layout.rot[0], layout.rot[1], layout.rot[2]);
      normalVec.set(0, 0, 1).applyEuler(euler);
      focusLookVec.set(cardPos[0], cardPos[1], cardPos[2]);
      if (isPhoneLayout) {
        const focusDist = 4.8;
        const freeTop = (hudHeightRef?.current || 113) + 12;
        const sheetH = sheetHeightRef?.current || Math.round(size.height * 0.36);
        const freeBottom = size.height - sheetH - 22;
        const freeCenterPx = (freeTop + freeBottom) * 0.5;
        const targetNdcY = 1 - (2 * freeCenterPx) / Math.max(1, size.height);
        const halfH = focusDist * Math.tan((targetFov * Math.PI) / 360);
        focusLookVec.y = cardPos[1] - (targetNdcY + 0.08) * halfH;
        focusPosVec.copy(focusLookVec).addScaledVector(normalVec, focusDist);
      } else {
        focusLookVec.x += 0.55;
        focusPosVec.copy(focusLookVec).addScaledVector(normalVec, isPortrait ? 3.8 : 2.85);
      }
    }

    if (nextF > 0.001) {
      posVec.lerp(focusPosVec, nextF);
      finalLookVec.copy(lookVec).lerp(focusLookVec, nextF);
    } else {
      finalLookVec.copy(lookVec);
    }

    camera.position.copy(posVec);
    camera.lookAt(finalLookVec);
    camera.updateMatrixWorld();

    // Project 3D card label anchors into HTML CSS transforms (no React state per frame)
    const labelAlpha = clamp01((nextP - 0.42) / 0.10);
    const w = size.width;
    const h = size.height;
    const hideOthersOnPhone = (isPortrait || isPhoneLayout) && Boolean(focusedId);
    const projectedLabels = [];
    Object.entries(labelRefs.current || {}).forEach(([id, el]) => {
      if (!el) return;
      if (hideOthersOnPhone && id !== focusedId) {
        el.style.opacity = '0';
        return;
      }
      const worldPt = cardWorldRefs.current?.[id];
      const effectiveAlpha = hideOthersOnPhone && id === focusedId ? 1 : labelAlpha;
      if (!worldPt || effectiveAlpha <= 0.01) {
        el.style.opacity = '0';
        return;
      }
      projVec.copy(worldPt).project(camera);
      if (projVec.z > 1) {
        el.style.opacity = '0';
        return;
      }
      const x = (projVec.x * 0.5 + 0.5) * w;
      const y = (-projVec.y * 0.5 + 0.5) * h;
      if (isPortrait) {
        const lw = el.offsetWidth || 96;
        const lh = el.offsetHeight || 24;
        const minY = focusedId
          ? (hudHeightRef?.current || 113) + 8
          : textAtTop
            ? Math.max(8, rect.bottom + 6)
            : (hudHeightRef?.current || 72) + 12;
        const maxY = focusedId && isPhoneLayout
          ? h - (sheetHeightRef?.current || 300) - lh - 14
          : !textAtTop && rect?.top > 200
            ? Math.min(h - lh - 12, rect.top - lh - 10)
            : h - lh - 12;
        const clampedX = Math.max(8 + lw * 0.5, Math.min(w - 8 - lw * 0.5, x));
        const clampedY = Math.max(minY, Math.min(maxY, y));
        projectedLabels.push({ el, x: clampedX, y: clampedY, lw, lh, minY, maxY, alpha: effectiveAlpha });
      } else {
        el.style.transform = `translate3d(${x.toFixed(1)}px, ${y.toFixed(1)}px, 0) translate(-50%, 0)`;
        el.style.opacity = effectiveAlpha.toFixed(2);
      }
    });

    if (isPortrait && projectedLabels.length > 0) {
      projectedLabels.sort((a, b) => a.y - b.y);
      for (let pass = 0; pass < 2; pass += 1) {
        for (let i = 0; i < projectedLabels.length; i += 1) {
          const cur = projectedLabels[i];
          for (let j = 0; j < i; j += 1) {
            const prev = projectedLabels[j];
            const overlapX = Math.abs(cur.x - prev.x) < (cur.lw + prev.lw) * 0.5 + 4;
            const overlapY = cur.y < prev.y + prev.lh + 4 && cur.y + cur.lh + 4 > prev.y;
            if (overlapX && overlapY) {
              const downY = prev.y + prev.lh + 4;
              if (downY <= cur.maxY) {
                cur.y = downY;
              } else {
                const shiftDir = cur.x >= prev.x ? 1 : -1;
                const sideX = prev.x + shiftDir * ((cur.lw + prev.lw) * 0.5 + 6);
                if (sideX >= 8 + cur.lw * 0.5 && sideX <= w - 8 - cur.lw * 0.5) {
                  cur.x = sideX;
                } else {
                  const altSideX = prev.x - shiftDir * ((cur.lw + prev.lw) * 0.5 + 6);
                  if (altSideX >= 8 + cur.lw * 0.5 && altSideX <= w - 8 - cur.lw * 0.5) {
                    cur.x = altSideX;
                  } else {
                    cur.y = Math.max(cur.minY, prev.y - cur.lh - 4);
                  }
                }
              }
            }
          }
        }
      }
      projectedLabels.forEach((cur) => {
        cur.el.style.transform = `translate3d(${cur.x.toFixed(1)}px, ${cur.y.toFixed(1)}px, 0) translate(-50%, 0)`;
        cur.el.style.opacity = cur.alpha.toFixed(2);
      });
    }

    const isMoving =
      Math.abs(nextP - target) > 0.0005 || Math.abs(nextF - focusTarget) > 0.001;
    if (isMoving && !document.hidden) {
      state.invalidate();
    }
  });

  return null;
}
