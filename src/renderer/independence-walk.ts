import * as T from 'three';
import { SeededRng, clamp01 } from '../shared/math';
import { sidewalk } from '../shared/street-border';
import { lawn } from './civic-ground';
import type { Garden } from './footway-beds';
import { MeshBatch, type Disposable, type Point } from './mesh-batch';
import { brickMap } from './old-paving';

// Fifth St, between the lamp at z 81.62 and the bench at 88.648.
// The west end opens under the trees. The return meets the level walk
// in the existing break in the kerb at z 105.
const back = 620 - 4.6 - sidewalk.offset - sidewalk.width / 2;
const toe = back - 4;
const grade = 0.018;
const north = 82.8;
const south = 87;
const seat = 91.3;
const height = (x: number) =>
  grade + (sidewalk.height - grade) * Math.max(0, (x - toe) / (back - toe));

export function mallWalk() {
  // One continuous brick surface around an unpaved lawn. Include the
  // bench landing in the slope but keep the through path clear of it.
  const court = new T.Shape();
  court.moveTo(568, -north);
  for (const [x, z] of [
    [toe, north],
    [toe, seat],
    [606, seat],
    [606, 102],
    [back, 102],
    [back, 105],
    [588, 105],
    [588, south],
    [568, south],
  ] as const)
    court.lineTo(x, -z);
  const green = new T.Path();
  green.absarc(597, -96, 6, 0, Math.PI * 2, true);
  court.holes.push(green);
  const paving = new MeshBatch();
  paving.add(new T.ShapeGeometry(court, 32).rotateX(-Math.PI / 2).translate(0, grade, 0), 0xffffff);
  paving.quad(
    0xffffff,
    [toe, grade, north],
    [toe, grade, seat],
    [back, sidewalk.height, seat],
    [back, sidewalk.height, north],
  );
  const brick = paving.build();
  const positions = brick.getAttribute('position');
  const uv = new T.BufferAttribute(new Float32Array(positions.count * 2), 2);
  for (let i = 0; i < positions.count; i++)
    uv.setXY(i, positions.getX(i) / 1.748, positions.getZ(i) / 1.748);
  brick.setAttribute('uv', uv);

  // Flush stone margins. Close the exposed sides of the ramp all the
  // way to the turf, including the triangular haunch beside the bench.
  const trim = new MeshBatch();
  function sill(x0: number, x1: number, z: number, side: number) {
    const count = Math.ceil((x1 - x0) / 1.15);
    const step = (x1 - x0) / count;
    const edge = z + side * 0.27;
    const top = (x: number, v: number): Point => [x, height(x), v];
    trim.quad(0x615249, [x0, 0, edge], top(x0, edge), top(x1, edge), [x1, 0, edge]);
    for (let i = 0; i < count; i++) {
      const a = x0 + i * step,
        b = a + step;
      const tone = [0xb5a794, 0xafa190, 0xbaad9a, 0xbbaa96][i % 4]!;
      trim.quad(0x615249, top(a, z), top(a, edge), top(a + 0.015, edge), top(a + 0.015, z));
      trim.quad(tone, top(a + 0.015, z), top(a + 0.015, edge), top(b, edge), top(b, z));
    }
  }
  sill(568, toe, north, -1);
  sill(toe, back, north, -1);
  sill(568, 588, south, 1);
  sill(606, toe, seat, 1);
  sill(toe, back, seat, 1);
  return { brick, trim: trim.build() };
}

// Short ground cover under the Fifth St tree. Taller drifts occupy the
// sunny backs of the two beds, leaving sightlines at both path mouths.
const beds = [
  { x: 609.3, z: 75.6, rx: 1.7, rz: 5.8, shade: true },
  { x: 605.3, z: 79.2, rx: 3.2, rz: 2.25, shade: false },
  { x: 609, z: 96.6, rx: 1.99, rz: 4.02, shade: false },
  { x: 586, z: 93.9, rx: 1.15, rz: 5.4, shade: true },
] as const;

export function mallPlanting(parts: Garden) {
  const rng = new SeededRng(58191);
  for (const { x: cx, z: cz, rx, rz, shade } of beds) {
    for (let dz = -rz; dz < rz; dz += 0.42) {
      for (let dx = -rx; dx < rx; dx += 0.44) {
        const u = dx + rng.range(-0.14, 0.14),
          v = dz + rng.range(-0.14, 0.14);
        const fill = 1 - (u / rx) ** 2 - (v / rz) ** 2;
        if (fill <= 0) continue;
        const x = cx + u,
          z = cz + v;
        const rim = fill < 0.21;
        const bloom = !shade && fill > 0.52 && Math.sin(u * 2 + v * 1.4) > 0.54;
        const plant = rim ? 'MownEdge' : shade ? 'Liriope' : bloom ? 'Coneflower' : 'Sedge';
        const width = rng.range(0.84, 1.19);
        const rise = (0.42 + 0.64 * fill) * rng.range(0.83, 1.17);
        parts.add(
          plant,
          [x, 0.008, z],
          rng.range(0, Math.PI * 2),
          [width, rise, width],
          shade ? 0xc6d2be : 0xffffff,
        );
      }
    }
  }
}

// The turf meets the old lawn at x 584. Recess the colour under the
// actual clumps and wear the two shortcuts at the mouth of the walk.
function gardenTurf() {
  const turf = new T.PlaneGeometry(back - 584, 56, 72, 144)
    .rotateX(-Math.PI / 2)
    .translate((back + 584) / 2, 0.008, 83);
  const p = turf.getAttribute('position');
  const colors = new T.BufferAttribute(new Float32Array(p.count * 3), 3);
  for (let i = 0; i < p.count; i++) {
    const x = p.getX(i),
      z = p.getZ(i);
    let soil = 0;
    for (const bed of beds) {
      const fill = 1 - ((x - bed.x) / bed.rx) ** 2 - ((z - bed.z) / bed.rz) ** 2;
      soil = Math.max(soil, clamp01(0.23 + fill * 2.6));
    }
    const corner = Math.min(Math.abs(z - north), Math.abs(z - seat));
    const wear = clamp01(1 - Math.hypot(x - back, corner) / 2.25);
    colors.setXYZ(
      i,
      1 - 0.51 * soil + 0.26 * wear,
      1 - 0.76 * soil - 0.34 * wear,
      1 - 0.57 * soil - 0.23 * wear,
    );
  }
  return turf.setAttribute('color', colors);
}

export function eastGarden(group: T.Group, owned: Disposable[], parts: Garden, nodes: boolean) {
  const { brick, trim } = mallWalk();
  const map = brickMap();
  const walk = new T.Mesh(brick, new T.MeshStandardMaterial({ map, roughness: 0.88 }));
  const edging = new T.Mesh(
    trim,
    new T.MeshStandardMaterial({ vertexColors: true, side: T.DoubleSide, roughness: 0.91 }),
  );
  const surface = nodes
    ? lawn(owned)
    : new T.MeshStandardMaterial({ color: 0x6c7c3d, roughness: 0.94 });
  surface.vertexColors = true;
  const grass = new T.Mesh(gardenTurf(), surface);
  for (const mesh of [grass, walk, edging]) {
    mesh.receiveShadow = true;
    group.add(mesh);
    owned.push(mesh.geometry, mesh.material);
  }
  owned.push(map);
  mallPlanting(parts);
}
