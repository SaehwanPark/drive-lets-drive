import * as THREE from 'three';
import { foxhole as courseMedia } from '../shared/venue-media.json';
import { SeededRng } from '../shared/math';
import { edge } from '../shared/circuit/ribbon';
import type { Track } from '../shared/circuit/track';
import { modules, type Venue } from './venue-kit';
import { RoadLayer } from './haruna-mesh';
import { verge } from './eifel';
import { offset } from './circuit-location';
import { foxProfile, rolled, wire } from './fox-profile';
import { wood, woodlot, masts } from './fox-trees';

const parts = ['Fold', 'Bracket', 'Marker', 'Mast', 'Eye', ...wood] as const;
type Piece = (typeof parts)[number];

export async function foxhole(track: Track): Promise<Venue> {
  const file = await modules(courseMedia, parts);
  const site = foxProfile(track);
  const crowns = { birch: [], spruce: [], hazel: [] };
  return {
    rail: rolled,
    wire,
    contour: site.contour,
    crowns,
    dispose: file.dispose,
    landscape: woodlot(file.pieces, site, crowns),
    install: ({ points }, scene, owned) => {
      const sheet = new RoadLayer<Piece>(),
        markers = new RoadLayer<Piece>();
      const rng = new SeededRng(2492);
      for (let i = 1198; i < 1540; i++) {
        const a = points[i]!,
          b = points[i + 1]!;
        for (const sign of [-1, 1]) {
          const along = verge(a, b, sign);
          sheet.add('Fold', along, i % 27 < 9 ? 0xe0e5e9 : 0xffffff, rng.range(0.76, 1.054));
          if (!wire(i, sign) && i % 4 === 0) {
            sheet.add('Bracket', along);
            markers.add('Marker', along, sign > 0 ? 0xfffbf6 : 0xff9e3c);
          }
        }
      }
      for (const [j, side] of masts) {
        const p = points[j]!;
        const x0 = edge(p, side * 4) + 2.21 * side;
        const fit = (x: number, h: number, z: number) =>
          offset(p, x0 + side * x, h - p.bank * side * x - p.grade * z, z);
        sheet.add('Mast', fit);
        markers.add('Eye', fit, 0x9fabb2);
      }
      const surface = { side: THREE.DoubleSide, vertexColors: true };
      for (const [name, layer, material] of [
        [
          'rail',
          sheet,
          new THREE.MeshStandardMaterial({ ...surface, roughness: 0.56, metalness: 0.28 }),
        ],
        ['reflectors', markers, new THREE.MeshBasicMaterial(surface)],
      ] as const) {
        const geo = layer.build(file.pieces);
        const mesh = new THREE.Mesh(geo, material);
        mesh.name = 'Foxhole ' + name;
        mesh.castShadow = mesh.receiveShadow = layer === sheet;
        scene.add(mesh);
        owned.push(geo, material);
      }
    },
  };
}
