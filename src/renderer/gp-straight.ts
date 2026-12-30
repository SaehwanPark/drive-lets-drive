import * as THREE from 'three';
import { SeededRng } from '../shared/math';
import { edge } from '../shared/circuit/ribbon';
import type { Track, Station } from '../shared/circuit/track';
import { access, arcCount, arenaAxis } from '../shared/circuit/gp-arena';
import { clearSeats, installPits, pitModules } from './gp-pitlane';
import { gpCourse } from './gp-course';
import { gpBays } from '../shared/circuit/gp-terrace';
import { gp } from '../shared/venue-media.json';
import { modules, type Venue } from './venue-kit';
import { RoadLayer } from './haruna-mesh';
import { offset } from './circuit-location';
import type { Disposable } from './mesh-batch';

const parts = ['Fence', 'Fan0', 'Fan1', 'Fan2', 'Coat0', 'Coat1', 'Coat2'] as const;
type Module = (typeof parts)[number];
type Kit = Record<Module, THREE.BufferGeometry>;
const fabric = [
  0x427388, 0x983120, 0xa9b5bc, 0xd8bb88, 0xe7582a, 0x1f3846, 0x233d79, 0x478071, 0xefaa21,
  0x21252b, 0xf6ede6, 0xc62c22,
];

function sections(track: Track, kit: Kit) {
  const rng = new SeededRng(4984);
  const groups = Array.from(
    { length: 3 },
    () => [] as { matrix: THREE.Matrix4; color: THREE.Color }[],
  );
  const roof = new RoadLayer<Module>();
  const { points } = track;
  for (let j = -20; j < 47; j++) {
    const p = points[(points.length + 2 * j) % points.length]!;
    for (const sign of [-1, 1]) {
      const wall = edge(p, sign * 4);
      if (j === 0) continue;
      roof.add('Fence', (x, h, z) => offset(p, wall + sign * x, h, z));
    }
    if (j % 6 !== 0) seats(p, j, rng, groups);
  }
  for (let j = 0; j < arcCount; j++) {
    if (access(j)) continue;
    for (let col = 0; col < 9; col++) {
      const p = arenaAxis(track, j + (col - 4) / 9),
        turn = Math.atan2(-p.rz, p.rx);
      for (const [r, h] of [
        [46, 2.7],
        [52, 10.52],
      ] as const)
        for (let row = 0; row < 12; row++) {
          if (rng.next() > 0.43 + 0.2 * Math.cos(j * 0.47 + row * 0.19)) continue;
          person(offset(p, r + 0.43 + 0.8 * row, h + 0.422 * row), turn, rng, groups);
        }
    }
  }
  for (const bay of gpBays(track)) {
    const cols = Math.max(8, Math.floor(bay.width / 0.634));
    for (let row = 0; row < 14; row++) {
      if (bay.box && row >= 8) continue;
      const density = 0.442 + 0.19 * Math.cos(0.09 * bay.index + 0.23 * row);
      for (let c = 0; c < cols; c++) {
        const z = ((c + 0.5) / cols - 0.5) * 6.4;
        if ((bay.aisle && Math.abs(z) < 1.08) || rng.next() > density) continue;
        person(bay.at(2.03 + row * 0.82, 2.125 + row * 0.415, z), bay.turn, rng, groups);
      }
    }
  }
  return { roof: roof.build(kit), groups };
}

function seats(
  p: Station,
  j: number,
  rng: SeededRng,
  groups: { matrix: THREE.Matrix4; color: THREE.Color }[][],
) {
  const turn = Math.atan2(-p.rz, p.rx);
  for (let row = 0; row < 12; row++) {
    let seated = false;
    for (let col = 0; col < 10; col++) {
      const density =
        0.53 + 0.26 * Math.sin(0.61 * j - 0.13 * row) + 0.125 * Math.cos(col * 1.8 - j);
      if (!seated || rng.next() > 0.58) seated = rng.next() < density;
      if (!seated) continue;
      person(offset(p, 21.98 + row, 3.402 + 0.59 * row, col * 0.64 - 2.88), turn, rng, groups);
    }
  }
}

function person(
  center: ReturnType<typeof offset>,
  turn: number,
  rng: SeededRng,
  groups: Parameters<typeof seats>[3],
) {
  const scale = rng.range(0.87, 1.07);
  const hue = fabric[Math.floor(rng.next() * fabric.length)]!;
  const matrix = new THREE.Matrix4()
    .makeRotationY(turn + rng.range(-0.23, 0.34))
    .scale(new THREE.Vector3(scale, scale, scale))
    .setPosition(...center);
  const action = rng.next();
  groups[action < 0.51 ? 0 : action < 0.79 ? 1 : 2]!.push({
    matrix,
    color: new THREE.Color(hue).multiplyScalar(rng.range(0.74, 1.18)),
  });
}

function precinct(track: Track, kit: Kit, scene: THREE.Scene, owned: Disposable[]) {
  const { roof, groups } = sections(track, kit);
  const surface = { vertexColors: true, side: THREE.DoubleSide };
  const fabric = new THREE.MeshLambertMaterial(surface);
  const fascia = new THREE.MeshStandardMaterial({ ...surface, roughness: 0.46, metalness: 0.17 });
  const main = new THREE.Mesh(roof, fascia);
  main.name = 'GP gallery';
  main.castShadow = main.receiveShadow = true;
  scene.add(main);
  owned.push(roof, fascia, fabric);
  for (const [j, group] of groups.entries()) {
    for (const part of ['Fan', 'Coat']) {
      const geo = kit[(part + j) as Module].clone();
      const fans = new THREE.InstancedMesh(geo, fabric, group.length);
      fans.castShadow = fans.receiveShadow = true;
      fans.name = 'GP ' + part + j;
      for (const [i, { matrix, color }] of group.entries()) {
        fans.setMatrixAt(i, matrix);
        if (part === 'Coat') fans.setColorAt(i, color);
      }
      scene.add(fans);
      owned.push(fans, geo);
    }
  }
}

export async function grandPrix(): Promise<Venue> {
  const file = await modules(gp, parts);
  let pit: Awaited<ReturnType<typeof pitModules>> | undefined;
  try {
    const addition = (pit = await pitModules());
    const course = await gpCourse();
    return {
      dispose: () => {
        course.dispose();
        addition.dispose();
        file.dispose();
      },
      ...(course.contour && { contour: course.contour }),
      ...(course.forest && { forest: course.forest }),
      light: (night) => course.light?.(night),
      landscape: (...args) => {
        clearSeats(args[0], args[2]);
        course.landscape?.(...args);
      },
      install: (track, scene, resources, skyline) => {
        precinct(track, file.pieces, scene, resources);
        installPits(track, addition.pieces, scene, resources, skyline);
        course.install(track, scene, resources, skyline);
      },
    };
  } catch (error) {
    pit?.dispose();
    file.dispose();
    throw error;
  }
}
