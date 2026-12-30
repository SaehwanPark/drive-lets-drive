import * as THREE from 'three';
import { apronLift, gpBays, wallFoot } from '../shared/circuit/gp-terrace';
import type { Track } from '../shared/circuit/track';
import { eifel, eifelGround, eifelSurface } from '../shared/venue-media.json';
import { loadSurvey } from './eifel-grid';
import { eifelForest } from './eifel-forest';
import { gpBanks, type Local } from './gp-bank';
import { canopyFrame } from './gp-pitlane';
import { visit } from './gp-grounds';
import { raked } from './gp-shoulder';
import { RoadLayer } from './haruna-mesh';
import { modules, type Venue } from './venue-kit';

const names = [
  'Landing',
  'AisleLight',
  'Concourse',
  'Clerestory',
  'Downpipe',
  'WalkLight',
  'ServiceGate',
  'Catchpit',
  'CrewVan',
  'VanGlass',
  'Rush',
  'Hay',
] as const;
type Piece = (typeof names)[number];
type Art = (name: Piece, place: Local, level?: number) => void;

// Centre of the 3.51 m maintenance pavement, as in the existing GP apron.
// The chassis is rigid. Resolve its tangent, crossfall and grade at the axle
// midpoint instead of extruding it along a curved road spline.
export function pavement(track: Track, i: number, s: number, d: number, e: number): Local {
  const center = (j: number, r: number) => {
    const foot = wallFoot(track.points[j]!, s, r - 1.755);
    return { ...foot, y: foot.y + apronLift(r) + 0.465 };
  };
  const a = center(i, d),
    b = center(i + 1, e);
  const length = Math.hypot(b.x - a.x, b.z - a.z);
  const dx = (b.x - a.x) / length,
    dz = (b.z - a.z) / length;
  return (x, h, z) => [
    a.x + s * (dx * z - dz * x),
    a.y + h + ((b.y - a.y) * s * z) / length - (0.03 * x) / 3.51,
    a.z + s * (dz * z + dx * x),
  ];
}

export function access(track: Track, art: Art) {
  // The infield no longer hides the back of the pit straight. Carry
  // the concourse on the same graded steel bays as the canopy.
  const { points } = track;
  for (let j = -17; j <= 43; j++) {
    const seat = canopyFrame(points[(points.length + 2 * j) % points.length]!, j);
    if (!seat) continue;
    const wrap: Local = (x, y, z) => seat(11.965 + x, y, z);
    const pitch = (j + 16) % 6;
    art('Concourse', wrap);
    art('Clerestory', wrap, pitch < 2 ? 0.77 : 1);
    if (!pitch) art('Downpipe', wrap);
    if (pitch === 1 || pitch === 4) art('WalkLight', wrap, pitch === 1 ? 0.48 : 0.26);
  }
  for (const bay of gpBays(track)) {
    if (!bay.aisle || bay.box) continue;
    const next = bay.index < 768 || bay.index > 1420;
    const at: Local = (x, y, z) => bay.at(13.78 + x, 7.52 + y, next ? z : -z);
    art('Landing', at);
    art('AisleLight', at, bay.index % 3 ? 0.83 : 1);
  }
  visit(track, (i, s, d, e, _c, stand) => {
    if (stand) return;
    if ([641, 744, 1234].includes(i)) {
      const at = pavement(track, i, s, d, e);
      art('CrewVan', at, i === 744 ? 1 : 0.91);
      art('VanGlass', at);
    }
    if ([278, 419, 511, 598, 673, 725, 800, 888, 967, 1084, 1182, 1343, 1445].includes(i)) {
      const at = pavement(track, i, s, d, e);
      art('ServiceGate', (x, y, z) => at(0.744 * z, y, -x));
    }
  });
}

// Do not turn paddock roofs, the large exhibition hall, the timed straight
// or the estimated training grounds into tree canopies.
export function gpSite(track: Track, x: number, z: number) {
  const p = track.points[0]!;
  const u = (x - p.x) * p.rz - (z - p.z) * p.rx,
    v = (x - p.x) * p.rx + (z - p.z) * p.rz;
  if (u > -235 && u < 528 && v > -238 && v < 156) return false;
  return !(x > -500 && x < -290 && z > 657 && z < 969);
}

export async function gpFields() {
  const survey = await loadSurvey(eifelGround, eifelSurface);
  const kit = await modules(eifel, names);
  let day: Venue['light'];
  const install: NonNullable<Venue['landscape']> = (track, field, _, scene, resources) => {
    const stone = new RoadLayer<Piece>(),
      glass = new RoadLayer<Piece>(),
      lamp = new RoadLayer<Piece>(),
      plants = new RoadLayer<Piece>();
    const add: Art = (key, at, shade = 1) => {
      const layer =
        key === 'VanGlass' || key === 'Clerestory'
          ? glass
          : key === 'AisleLight' || key === 'WalkLight'
            ? lamp
            : key === 'Rush' || key === 'Hay'
              ? plants
              : stone;
      layer.add(key, at, 0xffffff, shade);
    };
    access(track, add);
    const slope = gpBanks(track, field, survey, add);
    const props = { vertexColors: true, side: THREE.DoubleSide } as const;
    const shell = new THREE.MeshStandardMaterial({ ...props, roughness: 0.74, metalness: 0.14 });
    const panes = new THREE.MeshStandardMaterial({ ...props, roughness: 0.23, metalness: 0.46 });
    const light = new THREE.MeshBasicMaterial(props);
    const sand = raked();
    const ground = new THREE.MeshLambertMaterial({ ...props, map: sand });
    const stalks = new THREE.MeshLambertMaterial(props);
    resources.push(sand);
    for (const [key, buffer, material] of [
      ['maintenance', stone.build(kit.pieces), shell],
      ['van glass', glass.build(kit.pieces), panes],
      ['landings', lamp.build(kit.pieces), light],
      ['meadow', plants.build(kit.pieces), stalks],
      ['swales', slope, ground],
    ] as const) {
      const mesh = new THREE.Mesh(buffer, material);
      mesh.name = 'GP Eifel ' + key;
      mesh.receiveShadow = material !== light;
      mesh.castShadow = material === shell || material === panes;
      scene.add(mesh);
      resources.push(buffer, material);
    }
    day = (night) => {
      light.color.setScalar(0.62 + 1.09 * night);
      panes.emissive.setRGB(0.009 * night, 0.014 * night, 0.023 * night);
    };
    day(0);
  };
  return {
    dispose: kit.dispose,
    forest: eifelForest(survey, gpSite),
    contour: survey.contour,
    landscape: install,
    light: (night: number) => day?.(night),
  };
}
