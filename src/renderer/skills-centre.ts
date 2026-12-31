import * as THREE from 'three';
import { frontage, locate, workshops, type Site } from './campus-site';
import { skills, campus } from '../shared/venue-media.json';
import type { WorldLayout } from '../shared/world-layout';
import { modules } from './venue-kit';
import { MeshBatch, type Disposable } from './mesh-batch';

const names = [
  'Seminar',
  'Office',
  'Landing',
  'Skylight',
  'Bay',
  'Strip',
  'DrainCap',
  'Inlay',
] as const;
const extra = [
  'Screen',
  'Gallery',
  'StormGlass',
  'Downlight',
  'Repair',
  'BenchLight',
  'Reservoir',
] as const;
type Part = (typeof names)[number];
type Detail = (typeof extra)[number];
type Surfaces = Record<Part, THREE.BufferGeometry> & Partial<Record<Detail, THREE.BufferGeometry>>;

// The panes of each seminar wing occupy eight bays on two levels.
// Do not stretch the illumination of the late classroom over the entire block.
export function glassTransmission(x: number, y: number) {
  const bay = Math.floor((x + 7) / 1.75);
  const open = y < 4 ? bay === 4 || bay === 5 : bay === 1 || bay === 2 || bay === 6;
  const transom = y > (y < 4 ? 2.8 : 7.12);
  return open ? (transom ? 0.71 : 1) : transom ? 0.42 : 0.25;
}

// North stair head, in the Landing mesh's coordinates. The existing emblem
// starts at z=3.6. Keep the ribs behind it and the stair open between the piers.
export function entranceCover() {
  const b = new MeshBatch();
  const zinc = 0xbec4bd,
    seam = 0x789098,
    steel = 0x364950;
  // A set-back sheet-metal enclosure and its folded coping.
  b.box(0x4b646d, [9.42, 3.12, 6.9], [0, 10.46, 0.04]);
  for (let i = -10; i <= 10; i++) b.box(seam, [0.068, 2.78, 0.084], [i * 0.45, 10.66, 3.53]);
  b.box(steel, [9.74, 0.21, 7.26], [0, 12.03, 0.04]);
  b.box(zinc, [9.86, 0.13, 7.38], [0, 12.19, 0.04]);
  for (const side of [-1, 1]) {
    const x = side * 5.36;
    // Step the returns down to the classroom roof. Support the deep eave
    // outside the handrails on the existing 1.24 m stair piers.
    b.box(zinc, [1.22, 2.15, 8.48], [x, 10.125, 0.86]);
    b.box(steel, [1.24, 0.14, 8.62], [x, 11.24, 0.86]);
    b.box(steel, [0.38, 8.52, 0.4], [x, 4.26, 8.81]);
    b.box(zinc, [0.55, 1.02, 0.58], [x, 0.51, 8.81]);
    b.box(steel, [0.55, 0.44, 3.42], [x, 8.26, 7.56]);
    b.add(
      new THREE.BoxGeometry(0.19, 2.34, 0.2).rotateX(-Math.PI / 4).translate(x, 7.31, 7.99),
      seam,
    );
  }
  b.box(steel, [11.92, 0.19, 2.04], [0, 8.46, 8.25]);
  b.box(zinc, [11.98, 0.32, 2.05], [0, 8.7, 8.26]);
  b.box(0x93513b, [11.96, 0.11, 0.08], [0, 8.64, 9.29]);
  return b.build();
}

function build(kit: Surfaces, layout: WorldLayout, scene: THREE.Scene, owned: Disposable[]) {
  const frame = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.69 });
  const metal = new THREE.MeshStandardMaterial({
    vertexColors: true,
    roughness: 0.59,
    metalness: 0.39,
  });
  const glass = new THREE.MeshBasicMaterial({ vertexColors: true });
  const tubes = glass.clone(),
    lights = glass.clone();
  owned.push(frame, metal, glass, tubes, lights);
  const matrix = new THREE.Matrix4();
  function place(key: Part | Detail, mat: THREE.Material, sites: Site[]) {
    const src = kit[key];
    if (!sites.length || !src) return;
    const geometry = src.clone();
    if (key === 'Office') {
      const color = geometry.getAttribute('color'),
        v = geometry.getAttribute('position');
      for (let i = 0; i < v.count; i++) {
        const a = glassTransmission(v.getX(i), v.getY(i));
        color.setXYZ(i, color.getX(i) * a, color.getY(i) * a, color.getZ(i) * a);
      }
    }

    const mesh = new THREE.InstancedMesh(geometry, mat, sites.length);
    for (const [i, [x, z, yaw = 0]] of sites.entries())
      mesh.setMatrixAt(i, matrix.makeRotationY(yaw).setPosition(x, 0, z));
    mesh.name = 'Practice ' + key;
    mesh.receiveShadow = mat === frame || mat === metal;
    mesh.castShadow = mat === frame;
    scene.add(mesh);
    owned.push(geometry, mesh);
    return mesh;
  }
  const { Seminar: wings, Landing: entrances, Bay: services } = frontage(layout.halfExtentM);
  place('Seminar', frame, wings);
  const rooms = place('Office', glass, wings)!;
  place('Landing', frame, entrances);
  place('Skylight', glass, entrances);
  const [x, z] = entrances.find(([, , yaw]) => yaw === 0)!;
  const cover = new THREE.Mesh(entranceCover(), frame);
  cover.position.set(x, 0, z);
  cover.name = 'Practice North entrance';
  cover.castShadow = cover.receiveShadow = true;
  scene.add(cover);
  owned.push(cover.geometry);
  place('Bay', frame, services);
  const stalls = place('Strip', tubes, services)!;
  place('Screen', frame, wings);
  place('Gallery', metal, entrances);
  place('StormGlass', glass, entrances);
  place('Downlight', tubes, entrances);
  const shops: Site[] = [],
    tanks: Site[] = [];
  for (const lot of workshops()) {
    const at = locate(lot.side, lot.x, layout.halfExtentM, lot.depth);
    if (lot.name === 'Repair') shops.push(at);
    if (lot.name === 'Reservoir') tanks.push(at);
  }
  place('Repair', frame, shops);
  place('BenchLight', tubes, shops);
  place('Reservoir', frame, tanks);
  const colour = new THREE.Color();
  const dim = (mesh: THREE.InstancedMesh, night: number, open: number) => {
    for (let i = 0; i < mesh.count; i++) {
      const value = (open & (1 << i)) === 0 ? 1 - night * 0.91 : 1;
      mesh.setColorAt(i, colour.setScalar(value));
    }
    mesh.instanceColor!.needsUpdate = true;
  };
  dim(rooms, 0, 0);
  dim(stalls, 0, 0);

  const drains: Site[] = [],
    guides: Site[] = [];
  for (const mark of layout.laneMarkers) {
    if (mark.trainingMark !== 'gate' && mark.trainingMark !== 'stop') continue;
    if (mark.yawRad === 0 && mark.trainingMark === 'stop') continue;
    const along = Math.sin(mark.yawRad),
      across = Math.cos(mark.yawRad);
    for (const side of [-1, 1]) {
      function offset(d: number, f: number): Site {
        return [
          mark.x + across * d * side + along * f,
          mark.z - along * d * side + across * f,
          mark.yawRad,
        ];
      }
      if (mark.x >= 50 || mark.trainingMark === 'stop') drains.push(offset(10.2, -1.4));
      for (const shift of mark.trainingMark === 'stop' ? [-4.5, 0, 4.5, 12, 19, 28] : [-1.4, 1.4])
        guides.push(offset(mark.trainingMark === 'stop' ? 4.3 : 5.63, shift));
    }
  }
  place('DrainCap', metal, drains);
  place('Inlay', lights, guides);
  return (night: number) => {
    dim(rooms, night, 0b010101);
    dim(stalls, night, 0b0010100110);
    glass.color.setScalar(0.63 + night * 1.18);
    tubes.color.setScalar(0.66 + night * 3.09);
    lights.color.setScalar(0.58 + night * 2.6);
    frame.emissive.setHex(0x172930).multiplyScalar(night * 0.48);
  };
}

export async function loadSchool() {
  const [school, additions] = await Promise.all([
    modules(skills, names).catch(() => undefined),
    modules(campus, extra).catch(() => undefined),
  ]);
  if (!school) {
    additions?.dispose();
    throw Error('School frontage unavailable');
  }
  const parts = { ...school.pieces, ...additions?.pieces };
  return {
    dispose() {
      school.dispose();
      additions?.dispose();
    },
    install: build.bind(undefined, parts),
  };
}
