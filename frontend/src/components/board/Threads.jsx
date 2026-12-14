import { useEffect, useMemo, useRef } from 'react';
import { useFrame, useThree } from '@react-three/fiber';
import * as THREE from 'three';
import { BOARD_CASES } from '../../data/boardCases';
import { gateMeta } from '../../lib/format';
import { CARD_SIZE, ORIGINAL_SIZE, clamp01, easeOutCubic, getCardPos } from './boardLayout';

const TUBE_RADIUS = 0.014;
const SOLID_TUBULAR_SEGS = 40;
const RADIAL_SEGS = 6;
const DASH_COUNT = 9;

function computeEndpoints(cardPos) {
  const dir = new THREE.Vector3(cardPos[0], cardPos[1], cardPos[2]).normalize();
  const start = new THREE.Vector3(
    dir.x * (ORIGINAL_SIZE.width * 0.48),
    dir.y * (ORIGINAL_SIZE.height * 0.48),
    0.02
  );
  const end = new THREE.Vector3(
    cardPos[0] - dir.x * (CARD_SIZE.width * 0.48),
    cardPos[1] - dir.y * (CARD_SIZE.height * 0.48),
    cardPos[2] + 0.02
  );
  const mid = start.clone().lerp(end, 0.5);
  mid.y -= 0.18;
  mid.z += 0.16;
  return { start, mid, end };
}

function buildThreadData(item, index, isPortrait) {
  const cardPos = getCardPos(item.id, isPortrait);
  const meta = item.classification ? gateMeta(item.classification) : null;
  const grade = meta ? meta.grade : 'none';
  const { start, mid, end } = computeEndpoints(cardPos);
  const curve = new THREE.CatmullRomCurve3([start, mid, end]);

  if (grade === 'evidence') {
    const geo = new THREE.TubeGeometry(curve, SOLID_TUBULAR_SEGS, TUBE_RADIUS, RADIAL_SEGS, false);
    const totalIndices = geo.index ? geo.index.count : geo.attributes.position.count;
    geo.setDrawRange(0, 0);
    return { id: item.id, index, grade, geo, totalIndices, dashes: null, stubGeo: null };
  }

  if (grade === 'lead') {
    const dashes = [];
    for (let d = 0; d < DASH_COUNT; d += 1) {
      const t0 = d / DASH_COUNT;
      const t1 = t0 + (1 / DASH_COUNT) * 0.55;
      const p0 = curve.getPointAt(t0);
      const pm = curve.getPointAt((t0 + t1) / 2);
      const p1 = curve.getPointAt(Math.min(1, t1));
      const segCurve = new THREE.CatmullRomCurve3([p0, pm, p1]);
      const segGeo = new THREE.TubeGeometry(segCurve, 6, TUBE_RADIUS * 1.05, RADIAL_SEGS, false);
      dashes.push(segGeo);
    }
    return { id: item.id, index, grade, geo: null, totalIndices: 0, dashes, stubGeo: null };
  }

  // Nothing found: a short 20% stub from the original's edge that detaches and falls away
  const stubCurve = new THREE.CatmullRomCurve3([
    curve.getPointAt(0),
    curve.getPointAt(0.1),
    curve.getPointAt(0.22),
  ]);
  const stubGeo = new THREE.TubeGeometry(stubCurve, 10, TUBE_RADIUS, RADIAL_SEGS, false);
  const totalIndices = stubGeo.index ? stubGeo.index.count : stubGeo.attributes.position.count;
  stubGeo.setDrawRange(0, 0);
  return { id: item.id, index, grade, geo: null, totalIndices, dashes: null, stubGeo };
}

export default function Threads({ dampedProgressRef }) {
  const { size } = useThree();
  const isPortrait = size.width < size.height;
  const dashGroupRefs = useRef({});
  const stubMeshRef = useRef(null);

  const colors = useMemo(() => {
    if (typeof document === 'undefined') {
      return { ok: '#047857', warn: '#b45309', edge: '#7d8ca6' };
    }
    const cs = getComputedStyle(document.documentElement);
    return {
      ok: cs.getPropertyValue('--ok').trim() || '#047857',
      warn: cs.getPropertyValue('--warn').trim() || '#b45309',
      edge: cs.getPropertyValue('--edge').trim() || '#7d8ca6',
    };
  }, []);

  const threads = useMemo(
    () => BOARD_CASES.map((item, idx) => buildThreadData(item, idx, isPortrait)),
    [isPortrait]
  );

  const materials = useMemo(
    () => ({
      evidence: new THREE.MeshBasicMaterial({ color: colors.ok }),
      lead: new THREE.MeshBasicMaterial({ color: colors.warn }),
      none: new THREE.MeshBasicMaterial({ color: colors.edge, transparent: true, opacity: 1 }),
    }),
    [colors]
  );

  useEffect(() => {
    return () => {
      threads.forEach((t) => {
        t.geo?.dispose();
        t.stubGeo?.dispose();
        t.dashes?.forEach((d) => d.dispose());
      });
      materials.evidence.dispose();
      materials.lead.dispose();
      materials.none.dispose();
    };
  }, [threads, materials]);

  useFrame((state) => {
    const p = dampedProgressRef.current ?? 0;
    const t = state.clock.elapsedTime;

    threads.forEach((th) => {
      const start = 0.40 + th.index * 0.038;
      const drawT = easeOutCubic(clamp01((p - start) / 0.11));

      if (th.grade === 'evidence' && th.geo) {
        const count = Math.floor(th.totalIndices * drawT);
        th.geo.setDrawRange(0, count);
      } else if (th.grade === 'lead' && th.dashes) {
        const grp = dashGroupRefs.current[th.id];
        if (grp) {
          grp.children.forEach((mesh, dIdx) => {
            const threshold = dIdx / DASH_COUNT;
            // eslint-disable-next-line react-hooks/immutability -- R3F frame loop mutates Three.js Object3D visibility directly
            mesh.visible = drawT > threshold + 0.02;
          });
          grp.position.y = Math.sin(t * 1.1) * 0.025 * drawT;
        }
      } else if (th.grade === 'none' && th.stubGeo) {
        const stubDraw = clamp01(drawT * 1.8);
        th.stubGeo.setDrawRange(0, Math.floor(th.totalIndices * stubDraw));
        const fallT = clamp01((drawT - 0.5) * 2.0);
        const mesh = stubMeshRef.current;
        if (mesh) {
          mesh.position.y = -fallT * fallT * 1.1;
          mesh.rotation.z = -fallT * 0.45;
          mesh.visible = drawT > 0.01 && fallT < 0.98;
        }
        // eslint-disable-next-line react-hooks/immutability -- R3F frame loop mutates Three.js Material opacity directly
        materials.none.opacity = 1 - fallT;
      }
    });
  });

  return (
    <group>
      {threads.map((th) => {
        if (th.grade === 'evidence') {
          return <mesh key={th.id} geometry={th.geo} material={materials.evidence} />;
        }
        if (th.grade === 'lead') {
          return (
            <group
              key={th.id}
              ref={(el) => {
                if (el) dashGroupRefs.current[th.id] = el;
              }}
            >
              {th.dashes.map((dGeo, i) => (
                <mesh key={i} geometry={dGeo} material={materials.lead} />
              ))}
            </group>
          );
        }
        return <mesh key={th.id} ref={stubMeshRef} geometry={th.stubGeo} material={materials.none} />;
      })}
    </group>
  );
}
