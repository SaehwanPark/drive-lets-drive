import * as THREE from 'three';
import { frontage, locate, workshops, type Site } from './campus-site';
import { skills, campus } from '../shared/venue-media.json';
import type { WorldLayout } from '../shared/world-layout';
import { modules } from './venue-kit';
import type { Disposable } from './mesh-batch';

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
