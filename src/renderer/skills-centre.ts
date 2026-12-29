import * as THREE from 'three';
import { skills } from '../shared/venue-media.json';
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
type Part = (typeof names)[number];
type Site = [x: number, z: number, yaw?: number];

// Local x runs along each perimeter fence. The west face runs north.
export function occupied(side: number, x: number, margin = 0) {
  if (side === 0) return Math.abs(x - 76) < 34 + margin || Math.abs(x + 135) < 24 + margin;
  return side === 1 && Math.abs(x - 331) < 34 + margin;
}

function build(
  kit: Record<Part, THREE.BufferGeometry>,
  layout: WorldLayout,
  scene: THREE.Scene,
  owned: Disposable[],
) {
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
  function place(key: Part, mat: THREE.Material, sites: Site[]) {
    if (!sites.length) return;
    const geometry = kit[key].clone();
    const mesh = new THREE.InstancedMesh(geometry, mat, sites.length);
    for (const [i, [x, z, yaw = 0]] of sites.entries())
      mesh.setMatrixAt(i, matrix.makeRotationY(yaw).setPosition(x, 0, z));
    mesh.name = 'Practice ' + key;
    mesh.receiveShadow = mat === frame || mat === metal;
    mesh.castShadow = mat === frame;
    scene.add(mesh);
    owned.push(geometry, mesh);
  }
  const back = -(layout.halfExtentM + 11.5);
  const wings: Site[] = [],
    services: Site[] = [],
    entrances: Site[] = [];
  const west = Math.PI / 2;
  // The longest stair extends 9.25 m. Keep the whole stair and its supports beyond the barrier.
  for (const s of [-1, 1]) {
    wings.push([76 + s * 13, back], [76 + s * 27, back], [back, -331 - s * 13, west]);
    for (const i of [24, 32]) services.push([back, -331 - s * i, west]);
    for (const i of [4, 12, 20]) services.push([-135 + s * i, back]);
  }
  entrances.push([76, back], [back, -331, west]);
  place('Seminar', frame, wings);
  place('Office', glass, wings);
  place('Landing', frame, entrances);
  place('Skylight', glass, entrances);
  place('Bay', frame, services);
  place('Strip', tubes, services);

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
    glass.color.setScalar(0.52 + night * 1.89);
    tubes.color.setScalar(0.73 + night * 3.8);
    lights.color.setScalar(0.58 + night * 2.6);
    frame.emissive.setHex(0x172930).multiplyScalar(night * 0.48);
  };
}

export async function loadSchool() {
  const file = await modules(skills, names);
  return { dispose: file.dispose, install: build.bind(undefined, file.pieces) };
}
