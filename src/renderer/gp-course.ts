import * as THREE from 'three';
import { gpBays, wallFoot } from '../shared/circuit/gp-terrace';
import type { Track } from '../shared/circuit/track';
import { grandprix } from '../shared/venue-media.json';
import { modules, type Venue } from './venue-kit';
import { aprons, clearWalks, postRise, posts } from './gp-grounds';
import { RoadLayer } from './haruna-mesh';
import { raked } from './gp-shoulder';
import { gpFields } from './gp-service';
import type { Point } from './mesh-batch';

const parts = [
  'Tier',
  'Gable',
  'Aisle',
  'Lookout',
  'BayGlass',
  'Louvre',
  'Post',
  'Screen',
  'TaskLight',
  'Mast',
  'Reflectors',
] as const;
type Piece = (typeof parts)[number];
type Layer = RoadLayer<Piece>;

function foundation(base: Point, rx: number, rz: number) {
  return (x: number, h: number, z: number): Point => [
    base[0] + rx * x + rz * z,
    base[1] + h,
    base[2] + rz * x - rx * z,
  ];
}

function terraces(track: Track, structure: Layer, glass: Layer, lit: Layer) {
  for (const bay of gpBays(track)) {
    const { at, turn, side } = bay;
    structure.add('Tier', at, 0xffffff, 0.89 + 0.09 * Math.sin(bay.index * 0.136));
    if (bay.aisle) structure.add('Aisle', at);
    if (bay.first || bay.last) {
      const z = (bay.first ? -3.2 : 3.2) * side;
      structure.add('Gable', (x, y) => at(x, y, z));
      const mast = foundation(at(-1.24, 0.41, z), Math.cos(turn), -Math.sin(turn));
      structure.add('Mast', mast);
      lit.add('Reflectors', mast);
    }
    if (bay.box) {
      const cabin = foundation(at(11.61, 8.62, 0), Math.cos(turn), -Math.sin(turn));
      structure.add('Lookout', cabin);
      glass.add('BayGlass', cabin);
      lit.add('Louvre', cabin);
    }
  }

  for (const [i, sign, d] of posts) {
    const p = wallFoot(track.points[i]!, sign, d);
    const post = foundation([p.x, p.y + 0.39 + postRise(i, sign, d), p.z], p.rx, p.rz);
    structure.add('Post', post);
    glass.add('Screen', post);
    lit.add('TaskLight', post);
  }
}

export async function gpCourse(): Promise<Venue> {
  const file = await modules(grandprix, parts);
  // The existing stadium and track still work without a local survey.
  const fields = await gpFields().catch(() => undefined);
  let lighting: Venue['light'];
  return {
    ...(fields && { forest: fields.forest, contour: fields.contour }),
    dispose: () => {
      fields?.dispose();
      file.dispose();
    },
    landscape: (...args) => {
      clearWalks(args[0], args[2]);
      fields?.landscape(...args);
    },
    light: (night) => {
      lighting?.(night);
      fields?.light(night);
    },
    install(track, scene, resources) {
      const frame = new RoadLayer<Piece>(),
        windows = new RoadLayer<Piece>(),
        lights = new RoadLayer<Piece>();
      terraces(track, frame, windows, lights);
      const props = { side: THREE.DoubleSide, vertexColors: true } as const;
      const cast = new THREE.MeshStandardMaterial({ ...props, roughness: 0.85, metalness: 0.08 });
      const glass = new THREE.MeshStandardMaterial({ ...props, roughness: 0.185, metalness: 0.43 });
      const lit = new THREE.MeshBasicMaterial(props);
      const sand = raked();
      const apron = new THREE.MeshLambertMaterial({ ...props, map: sand });
      resources.push(sand);
      lighting = (night) => {
        lit.color.setScalar(0.48 + night * 1.77);
        glass.emissive.setRGB(0.052 * night, 0.037 * night, 0.023 * night);
      };
      lighting(0);
      for (const [name, buffer, material] of [
        ['concrete terraces', frame.build(file.pieces), cast],
        ['corner glass', windows.build(file.pieces), glass],
        ['task lights', lights.build(file.pieces), lit],
        ['service lanes', aprons(track), apron],
      ] as const) {
        const model = new THREE.Mesh(buffer, material);
        model.name = 'GP ' + name;
        model.receiveShadow = material !== lit;
        model.castShadow = material === cast || material === glass;
        scene.add(model);
        resources.push(buffer, material);
      }
    },
  };
}
