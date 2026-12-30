import * as T from 'three';
import { MeshBasicNodeMaterial, MeshStandardNodeMaterial } from 'three/webgpu';
import {
  attribute,
  float,
  mix,
  output,
  positionWorld,
  reflectVector,
  smoothstep,
  vec3,
  vec4,
} from 'three/tsl';
import type { LandmarkDef } from '../shared/city-pack';
import type { CitySky } from './city-sky';
import type { Night } from './shop-glass';
import { MeshBatch, type Point, type Disposable } from './mesh-batch';
import { SeededRng } from '../shared/math';

// The folded northeast corner opens out towards the roof. Each floor
// shares the mullions above and below, including across the sloping face.
function tower(x: number, stone: MeshBatch, panes: MeshBatch, lights: MeshBatch) {
  const rng = new SeededRng(3041);
  const ring = (t: number) =>
    [
      [x - 17.5, -87.5],
      [x - 5 + 4 * t, -87.5],
      [x, -101.5 + 11.2 * t],
      [x, -137 + 11 * t],
      [x - 7.6 - 8.36 * t, -147],
      [x - 17.5, -147],
    ] as const;
  const glass = [0x567387, 0x435f70, 0x355a72, 0x65849a, 0x3a5261];
  const bays = [4, 4, 11, 6, 2];
  const y0 = 8.7;
  // Two courses of roof glass close the folds at a single high corner.
  // Keep the horizontal office rows below them and the original peak.
  const fall = [5.9, 5.6, 5.1, 0, 4.2, 4.8];
  // A recessed plinth between the two chamfers, still inside the original
  // footprint. From across the car park it shows through the steel bents.
  stone.box(0x293740, [10.5, y0, 58], [x - 12.25, y0 / 2, -117.25]);
  stone.box(0x263945, [5.7, y0, 36], [x - 4.2, y0 / 2, -119]);
  for (let j = 0; j <= 6; j++)
    stone.box(0x958d80, [1.35, y0, 0.84], [x - 0.77, y0 / 2, -137 + 6 * j]);
  stone.box(0x54636a, [7, 1.12, 36], [x - 3.5, y0 - 0.56, -119]);
  for (let floor = 0; floor < 29; floor++) {
    const low = ring(floor / 29);
    const high = ring((floor + 1) / 29);
    for (const [face, n] of bays.entries()) {
      const at = (s: number, t: number): Point => {
        const [a, b] = low[face]!,
          [c, d] = low[face + 1]!;
        const [e, f] = high[face]!,
          [g, h] = high[face + 1]!;
        const mix = (u: number, v: number, r: number) => u + (v - u) * r;
        return [
          mix(mix(a, c, s), mix(e, g, s), t),
          y0 +
            (floor + t) * 3.45 -
            Math.max(0, floor + t - 27) * 0.5 * mix(fall[face]!, fall[face + 1]!, s),
          mix(mix(b, d, s), mix(f, h, s), t),
        ];
      };
      const band = (b: MeshBatch, color: number, s: number, u: number, t: number, v: number) =>
        b.quad(color, at(s, t), at(u, t), at(u, v), at(s, v));
      band(stone, 0x253949, 0, 1, 0, 0.039);
      for (let j = 0; j < n; j++) {
        const on = rng.next();
        const s = j / n,
          u = (j + 0.97) / n;
        // The backing behind the slab edge is darker. Daylight on the
        // clear section follows the whole fold, independent of office lights.
        if (floor < 27) band(panes, 0x183446, s, u, 0.039, 0.214);
        band(panes, glass[face]!, s, u, floor < 27 ? 0.214 : 0.039, 1);
        if (floor < 27 && on > 0.896)
          band(lights, on > 0.96 ? 0xf8cb96 : 0xcee3e4, s + 0.03 / n, u - 0.03 / n, 0.24, 0.78);
        band(stone, 0x344857, u, (j + 1) / n, 0.039, 1);
      }
    }
  }
}

function garage(x: number, stone: MeshBatch, lights: MeshBatch) {
  for (const [z, length, floors] of [
    [-192, 82, 5],
    [139, 142, 4],
  ] as const) {
    const slab = 3.49;
    const w = length / 9;
    stone.box(0x292e36, [12, floors * slab, length], [x - 8, (floors * slab) / 2, z]);
    for (let i = 0; i <= floors; i++) {
      const y = i * slab;
      stone.box(0xa29e94, [15, 0.875, length], [x - 7.5, y + 0.4375, z]);
      if (i === floors) break;
      for (let j = 0; j < 9; j++) {
        const at = z - length / 2 + (j + 0.5) * w;
        stone.box(0x5d544e, [1.84, 2.9, 1.13], [x - 0.84, y + 2.061, at]);
        lights.box(0xfbdcb6, [0.16, 0.152, 2.34], [x - 1.55, y + 3.18, at + w * 0.26]);
      }
    }
    for (const end of [-1, 1])
      stone.box(
        0x877264,
        [13, slab * floors + 2, 3],
        [x - 6, (slab * floors) / 2 + 1, z + end * (length / 2 - 1.5)],
      );
  }
}

// Retain each wagon and its bogies. Vary the load on the existing decks
// beside the tower, leaving one deck bare in front of the garage.
function intermodal(steel: MeshBatch, x: number, center: number, span: number) {
  const base = 10.904;
  const slot = (offset: number, length: number, tint: number, y = base) => {
    const z = center + offset;
    steel.box(tint, [2.44, 2.59, length], [x, y + 1.295, z]);
    const edge = new T.Color(tint).multiplyScalar(0.57).getHex();
    for (const sign of [-1, 1]) {
      steel.box(edge, [0.14, 2.59, 0.17], [x + 1.21, y + 1.295, z + sign * (length / 2 - 0.085)]);
      steel.box(edge, [0.105, 0.13, length], [x + 1.21, y + 1.295 + sign * 1.23, z]);
    }
    for (let r = 0.53; r < length - 0.3; r += 0.71)
      steel.box(edge, [0.052, 2.28, 0.08], [x + 1.23, y + 1.295, z - length / 2 + r]);
  };
  switch (span) {
    case -4:
      slot(-2.2, 16.15, 0x7c918e);
      break;
    case -5:
      slot(0, 12.19, 0xa45532);
      slot(0, 12.19, 0xb0b6af, base + 2.59);
      break;
    case -6:
      slot(-5.1, 12.19, 0x536f7c);
      slot(4.15, 6.06, 0x93482f);
      break;
    case -7:
      slot(2.6, 16.15, 0xa87442);
      break;
    case -9:
      slot(0, 12.19, 0x874633);
      slot(0, 12.19, 0x677f87, base + 2.59);
      break;
  }
}

function trestle(x: number, steel: MeshBatch, lights: MeshBatch) {
  const length = 23.7;
  const rust = 0x7e4836,
    beam = 0x363e41;
  for (let i = -23; i <= 14; i++) {
    const z = i * length;
    steel.box(0x9d8d7e, [7.2, 0.96, 1.79], [x, 0.48, z]);
    steel.box(beam, [7.34, 0.611, 1.22], [x, 8.1, z]);
    for (const sign of [-1, 1]) {
      const side = x + sign * 2.91;
      steel.box(beam, [0.72, 7.9, 0.87], [side, 4.55, z]);
      steel.box(0x62574d, [0.905, 0.722, 1.1], [side, 1.14, z]);
      steel.box(rust, [0.325, 1.262, length], [side, 8.93, z + length * 0.5]);
      steel.box(beam, [0.45, 0.182, length], [side, 8.43, z + length * 0.5]);
      steel.box(0x7a7d79, [0.16, 0.201, length], [x + sign * 0.77, 9.59, z + length * 0.5]);
      for (const d of [-1, 1])
        steel.add(
          new T.BoxGeometry(0.32, 5.488, 0.36)
            .rotateX(d * 0.905)
            .translate(side, 6.37, z + d * 2.066),
          beam,
        );
    }
    steel.box(0x6e6961, [6.788, 0.272, length], [x, 9.329, z + length / 2]);
    if (i % 3 === 0) {
      steel.box(0x516059, [0.186, 6.96, 0.163], [x + 2.98, 12.68, z]);
      steel.box(0x737472, [2.1, 0.14, 0.11], [x + 1.97, 16.1, z]);
      lights.box(0xffce76, [0.714, 0.181, 0.42], [x + 1.211, 15.93, z]);
    }
    if (i < -17 || i > -4) continue;
    // A standing string of boxcars. Recess the wheels into the chassis.
    const car = [0x8a3e24, 0x9a9e92, 0xa97640, 0x5a6874, 0x6d7d6d][(i + 20) % 5]!;
    const center = z + length / 2;
    for (const j of [-1, 1]) steel.box(0x212529, [2.4, 0.894, 3.1], [x, 10.053, center + j * 7.8]);
    steel.box(0x3c3634, [3, 0.5, length - 0.673], [x, 10.654, center]);
    if (i >= -9) {
      intermodal(steel, x, center, i);
      continue;
    }
    steel.box(car, [2.9, 3.15, length - 1.115], [x, 12.41, center]);
    for (let j = -9; j <= 9; j++)
      steel.box(0x67554a, [0.085, 2.98, 0.086], [x + 1.47, 12.41, center + j * 1.195]);
  }
}

export function railYard(edge: number) {
  const solid = new MeshBatch(),
    panes = new MeshBatch(),
    glow = new MeshBatch();
  tower(-edge - 17, solid, panes, glow);
  garage(-edge - 17, solid, glow);
  trestle(-edge - 12, solid, glow);
  return { structure: solid.build(), glass: panes.build(), lamps: glow.build() };
}

export function lineWest(
  group: T.Group,
  edge: number,
  night: NonNullable<Night>,
  owned: Disposable[],
) {
  const { structure, lamps, glass } = railYard(edge);
  const paint = new T.MeshStandardMaterial({
    vertexColors: true,
    roughness: 0.48,
    metalness: 0.12,
  });
  const lit = new MeshBasicNodeMaterial();
  lit.colorNode = attribute('color', 'vec3').mul(night.mul(0.977).add(0.028));
  lit.transparent = true;
  lit.opacityNode = night;
  lit.depthWrite = false;
  lit.polygonOffset = true;
  lit.polygonOffsetFactor = -2;
  lit.polygonOffsetUnits = -2;
  const facade = new MeshStandardNodeMaterial({
    vertexColors: true,
    roughness: 0.28,
    metalness: 0.31,
  });
  group.add(new T.Mesh(structure, paint), new T.Mesh(glass, facade), new T.Mesh(lamps, lit));
  owned.push(structure, glass, lamps, paint, facade, lit);
  return (sky: CitySky, station?: LandmarkDef) => {
    // Use the same moving sky as the car. On the southward reflection
    // rays the station's north wall can hide the sky on the lower panes.
    const ray = reflectVector;
    let open = smoothstep(-0.035, 0.081, ray.y);
    if (station) {
      const distance = float(station.z - station.halfLengthZ)
        .sub(positionWorld.z)
        .div(ray.z.max(0.001));
      const hit = positionWorld.add(ray.mul(distance));
      const across = hit.x.sub(station.x).abs();
      const wall = smoothstep(station.halfWidthX - 1, station.halfWidthX + 1, across)
        .oneMinus()
        .mul(smoothstep(station.heightM - 1, station.heightM + 1, hit.y).oneMinus())
        .mul(smoothstep(0.01, 0.08, ray.z));
      open = open.mul(wall.oneMinus());
    }
    const film = sky.reflectedLight().mul(vec3(0.39, 0.64, 0.82));
    const backing = attribute('color', 'vec3').g;
    const weight = open.mul(backing.mul(1.9).add(0.27)).mul(night.mul(-0.76).add(1));
    facade.outputNode = vec4(mix(output.rgb, film, weight.clamp(0, 0.84)), output.a);
  };
}
