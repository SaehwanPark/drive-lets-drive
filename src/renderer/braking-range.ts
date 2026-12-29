import * as THREE from 'three';
import { yard } from '../shared/venue-media.json';
import type { WorldLayout, LaneMarkerDef } from '../shared/world-layout';
import { loadSchool } from './skills-centre';
import { modules } from './venue-kit';
import type { Disposable } from './mesh-batch';

const names = [
  'Flume',
  'Reader',
  'CatsEye',
  'Classroom',
  'Clerestory',
  'Lookout',
  'Cabin',
  'Flood',
  'Emitter',
] as const;
type Piece = (typeof names)[number];

export function brakeBox(layout: WorldLayout) {
  // The terminal bay is shorter and rotated into the cross-course road.
  return layout.laneMarkers.find((p) => p.trainingMark === 'stop' && p.yawRad === 0);
}

export function yardMarkers(layout: WorldLayout) {
  const stops = layout.laneMarkers.filter((m) => m.trainingMark === 'stop');
  const stop = brakeBox(layout);
  return layout.laneMarkers.filter((p) => {
    if (p.trainingMark === 'edge' || p === stop) return false;
    if (p.trainingMark !== 'guide') return true;
    return stops.every((box) => {
      const dx = p.x - box.x,
        dz = p.z - box.z,
        c = Math.cos(box.yawRad),
        s = Math.sin(box.yawRad);
      return (
        Math.abs(dx * c - dz * s) > box.halfWidthX + p.halfWidthX ||
        Math.abs(dx * s + dz * c) > box.halfLengthZ + p.halfLengthZ
      );
    });
  });
}

function place(
  kit: Record<Piece, THREE.BufferGeometry>,
  stop: LaneMarkerDef,
  edge: number,
  scene: THREE.Scene,
  owned: Disposable[],
) {
  const panels = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.717 });
  const metal = new THREE.MeshStandardMaterial({
    vertexColors: true,
    roughness: 0.492,
    metalness: 0.34,
  });
  const windows = new THREE.MeshBasicMaterial({ vertexColors: true });
  const lamps = windows.clone(),
    reflectors = windows.clone();
  reflectors.side = THREE.DoubleSide;
  owned.push(panels, metal, windows, lamps, reflectors);
  const pose = new THREE.Matrix4();

  function fit(
    keys: readonly Piece[],
    material: THREE.Material,
    points: [number, number][],
    ground = false,
  ) {
    for (const key of keys) {
      const geometry = kit[key].clone();
      const mesh = new THREE.InstancedMesh(geometry, material, points.length);
      mesh.name = 'Practice ' + key;
      for (const [j, [x, z]] of points.entries())
        mesh.setMatrixAt(j, pose.makeTranslation(stop.x + x, 0, z));
      mesh.receiveShadow = !ground;
      mesh.castShadow = !ground && material === panels;
      scene.add(mesh);
      owned.push(geometry, mesh);
    }
  }

  // Keep every upright on the far side of the existing perimeter wall.
  const school: [number, number][] = [],
    towers: [number, number][] = [];
  const trough: [number, number][] = [],
    cells: [number, number][] = [];
  for (const side of [-1, 1]) {
    towers.push([side * 46, -edge - 4.6]);
    for (const bay of [14, 24, 34]) school.push([bay * side, -edge - 12]);
    for (let row = 0; row < 8; row++) {
      for (let j = 0; j < 4; j++) trough.push([side * 9.51, stop.z + 10 * row + j * 1.2 - 1.8]);
    }
    for (const d of [-stop.halfLengthZ, 0, stop.halfLengthZ, 20, 40, 60])
      cells.push([side * 4.96, stop.z + d]);
  }
  fit(['Classroom'], panels, school);
  fit(['Clerestory'], windows, school);
  fit(['Lookout'], panels, [[0, -edge - 9]]);
  fit(['Cabin'], windows, [[0, -edge - 9]]);
  fit(['Flood'], panels, towers);
  fit(['Emitter'], lamps, towers);
  fit(['Flume'], metal, trough, true);
  fit(['Reader'], metal, cells, true);
  fit(['CatsEye'], reflectors, cells, true);
  return (night: number) => {
    windows.color.setScalar(0.44 + night * 2.31);
    lamps.color.setScalar(0.59 + night * 7);
    reflectors.color.setScalar(0.76 + night * 2.38);
  };
}

export async function loadRange() {
  const [file, school] = await Promise.all([
    modules(yard, names).catch(() => undefined),
    loadSchool().catch(() => undefined),
  ]);
  return {
    school,
    lookout: !!file,
    dispose() {
      file?.dispose();
      school?.dispose();
    },
    install: (layout: WorldLayout, scene: THREE.Scene, owned: Disposable[]) => {
      const stop = brakeBox(layout);
      const yardLight = stop && file && place(file.pieces, stop, layout.halfExtentM, scene, owned);
      const building = school?.install(layout, scene, owned);
      if (!yardLight && !building) return;
      return (night: number) => {
        yardLight?.(night);
        building?.(night);
      };
    },
  };
}
