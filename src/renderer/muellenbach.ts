import * as THREE from 'three';
import { muellenbach as courseMedia } from '../shared/venue-media.json';
import { SeededRng } from '../shared/math';
import type { Track } from '../shared/circuit/track';
import { modules, type Venue } from './venue-kit';
import { RoadLayer } from './haruna-mesh';
import { outskirts } from './hohe-orchard';
import { MeshBatch } from './mesh-batch';
import { verge } from './eifel';
import { boardPositions } from './circuit-boards';
import {
  plantOrchards,
  clearFields,
  historicVerge,
  villageProfile,
  vergeFrom,
  vergeTo,
} from './south-farm';
import { villageParts, hamlet, type Load } from './south-village';
import type { relief } from './circuit-relief';

function gates(track: Track, layer: Load, stands: Parameters<NonNullable<Venue['landscape']>>[2]) {
  const shoots = new SeededRng(3133);
  const rng = new SeededRng(19680421);
  const { brakes } = boardPositions(track);
  const { points } = track;
  for (let i = vergeFrom; i < vergeTo; i++) {
    const p = points[i]!,
      q = points[i + 1]!;
    for (const side of [-1, 1]) {
      const at = verge(p, q, side);
      const protectedTurn =
        side < 0 ? (i >= 1133 && i < 1146) || (i >= 1239 && i < 1252) : i >= 1177 && i < 1185;
      const opening = side < 0 && ((i >= 1200 && i < 1257) || (i >= 1298 && i < 1315));
      const board = brakes.some((b) => b.side === side && b.p.s - p.s >= -3.5 && b.p.s - p.s < 17);
      if (protectedTurn) {
        layer.add('Bales', at, 0xffffff, rng.range(0.78, 1.03));
        if (i % 3 === 0) layer.add('Stake', (x, y, z) => at(x + 0.79, y, z));
        continue;
      }
      layer.add('Stake', at, 0xffffff, rng.range(0.87, 1.02));
      // SU13 looks across wire into the valley. Retain the complete
      // stake and its four strands on the outside of Bocksberg.
      if (side > 0 && i >= 1092 && i < 1132 && !board) continue;
      const f = Math.cos(0.042 * p.s + side * 0.9) + Math.sin(0.013 * p.s);
      if (board || opening || f < -0.7) {
        layer.add('Paling', at, 0xffffff, rng.range(0.71, 1.1));
        continue;
      }
      const h = rng.range(0.61, 0.74) + 0.138 * f;
      for (let j = 0; j < 3; j++) {
        const height = h * shoots.range(1.56, 2.34);
        const center = at(shoots.range(0.59, 1.08), -0.205, j + shoots.range(0.14, 0.93));
        const w = shoots.range(1.06, 1.71);
        stands.hazel.push({
          center,
          size: [w, height, w],
          color: shoots.next() < 0.46 ? 0x97a05c : 0x6b8344,
          yaw: shoots.next() * 6.28,
        });
      }
      layer.add(
        'Brush',
        (x, y, z) => at(x + 0.15, y < 0 ? y : y * h, z),
        i % 5 === 0 ? 0xb9b871 : 0xd3dfad,
        rng.range(0.65, 1.07),
      );
    }
  }
}

export interface Village extends Venue {
  outskirts?(field: Parameters<typeof outskirts>[0], stands: Parameters<typeof outskirts>[1]): void;
}
export async function muellenbach(track: Track): Promise<Village> {
  const file = await modules(courseMedia, villageParts);
  const posts: Load = new RoadLayer();
  const props: Load = new RoadLayer(),
    glass: Load = new RoadLayer();
  let ground: ReturnType<typeof relief>['ground'] | undefined;
  const windows = new THREE.MeshBasicMaterial({ vertexColors: true, side: THREE.DoubleSide });
  const day = new THREE.Color(0x4c7997),
    night = new THREE.Color(0xffeed9);
  windows.color.copy(day);
  return {
    outskirts: (field, stands) => outskirts(field, stands, props, glass),
    rail: historicVerge,
    wire: (i) => !historicVerge(i),
    contour: villageProfile(track),
    light: (t) => {
      windows.color.lerpColors(day, night, t);
    },
    dispose: file.dispose,
    landscape: (_, field, stands) => {
      ground = field.ground;
      clearFields(stands);
      plantOrchards(field, stands);
      gates(track, posts, stands);
    },
    install(course, scene, owned, reflection) {
      if (!ground) throw Error('Missing village relief');
      const yard = new MeshBatch();
      hamlet(course, ground, props, glass, yard, reflection);
      const finish = { side: THREE.DoubleSide, vertexColors: true, roughness: 0.87 };
      for (const [part, geometry, mat] of [
        ['Verge', posts.build(file.pieces), new THREE.MeshStandardMaterial(finish)],
        ['Village', props.build(file.pieces), new THREE.MeshStandardMaterial(finish)],
        ['Glass', glass.build(file.pieces), windows],
        [
          'Lane',
          yard.build(),
          new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide }),
        ],
      ] as const) {
        const mesh = new THREE.Mesh(geometry, mat);
        mesh.name = 'Müllenbach ' + part;
        mesh.castShadow = part === 'Village' || part === 'Verge';
        mesh.receiveShadow = part !== 'Glass';
        scene.add(mesh);
        owned.push(geometry, mat);
      }
    },
  };
}
