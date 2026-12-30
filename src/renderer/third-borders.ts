import * as T from 'three';
import { SeededRng } from '../shared/math';
import { sidewalk } from '../shared/street-border';
import type { WorldLayout } from '../shared/world-layout';
import { MeshBatch, type Point } from './mesh-batch';
import { gardenAxis, insideCourt, terraceAxis } from './third-garden';

type Street = NonNullable<WorldLayout['street']>;

// A herbaceous clump with arched, opposing leaves. Broad leaves keep
// the beds dark near the soil. Only the tallest stems carry flower heads.
export function summerBorder() {
  const plant = new MeshBatch();
  const rng = new SeededRng(276349);
  for (let i = 0; i < 9; i++) {
    const a = 2.39996 * i,
      radius = 0.09 + 0.034 * i;
    const height = rng.range(1.12, 1.36) - 0.054 * i;
    const stem = (h: number): Point => [
      Math.cos(a) * radius * (0.42 + 0.58 * h),
      h * height,
      Math.sin(a) * radius * (0.42 + 0.58 * h),
    ];
    const low = stem(-0.02),
      high = stem(1);
    const rod = new T.Vector3(...high).sub(new T.Vector3(...low));
    const centre = new T.Vector3(...low).addScaledVector(rod, 0.5);
    const twig = new T.CylinderGeometry(0.005, 0.012, rod.length(), 4);
    twig.applyQuaternion(
      new T.Quaternion().setFromUnitVectors(new T.Vector3(0, 1, 0), rod.normalize()),
    );
    plant.add(twig.translate(...centre.toArray()), 0x646032);
    for (let k = 0; k < 8; k++) {
      const t = 0.17 + k * 0.104;
      const base = stem(t);
      const reach = rng.range(0.23, 0.35) * (1.16 - 0.45 * t);
      for (const side of [-1, 1]) {
        const dir = a + 1.55 * k + rng.range(-0.33, 0.33);
        const dx = side * Math.cos(dir) * reach,
          dz = side * Math.sin(dir) * reach;
        const leaf = (u: number, h: number, v: number): Point => [
          base[0] + dx * u - dz * v,
          base[1] + h * reach,
          base[2] + dz * u + dx * v,
        ];
        const tip = leaf(1, rng.range(-0.39, 0.23) + t * 0.28, 0);
        const vein = leaf(0.46, 0.28, 0);
        const lit = k > 5;
        plant.quad(lit ? 0x809542 : 0x526634, base, leaf(0.4, 0.39, -0.24), tip, vein);
        plant.quad(lit ? 0x6e883d : 0x435b31, base, vein, tip, leaf(0.53, 0.37, 0.24));
      }
    }
    if (i > 2) continue;
    for (let j = 0; j < 9; j++) {
      const d = j * 2.39996,
        r = 0.029 * Math.sqrt(j);
      const floret = new T.IcosahedronGeometry(rng.range(0.032, 0.05), 0).scale(1, 0.74, 1);
      plant.add(
        floret.translate(
          high[0] + Math.cos(d) * r,
          high[1] + 0.014 - r * 0.55,
          high[2] + Math.sin(d) * r,
        ),
        j % 3 ? 0xd4cf95 : 0xf4e7c3,
      );
    }
  }
  return plant.build();
}

export function entranceLamps(street: Street) {
  // Only the two posts immediately north of the gathering spaces.
  return street.lamps.filter(
    ({ center: [x, , z] }) =>
      Math.abs(x - 845.76) < 0.01 &&
      [terraceAxis, gardenAxis].some((axis) => axis - z > 0 && axis - z < 14),
  );
}

// Keep both ties and the stamped bell on the same breakaway lamp.
// The short bracket points back over the footway, clear of the lane.
export function bellPennant() {
  const pennant = new MeshBatch();
  const gold = 0xe4be7c;
  const nightBlue = 0x214358;
  for (const y of [3.47, 5.55]) {
    pennant.box(0x393632, [1.17, 0.044, 0.051], [0.531, y, 0]);
    pennant.box(0x997242, [0.18, 0.093, 0.18], [0, y, 0]);
    pennant.box(gold, [0.065, 0.079, 0.075], [1.112, y, 0]);
  }
  pennant.box(nightBlue, [0.91, 2.06, 0.023], [0.61, 4.51, 0]);
  for (const side of [-1, 1]) {
    const face = side * 0.014;
    for (const y of [3.57, 5.45]) pennant.box(gold, [0.89, 0.026, 0.009], [0.61, y, face]);
    const bell = new T.Shape();
    bell.moveTo(-0.31, -0.27);
    bell.bezierCurveTo(-0.09, -0.1, -0.29, 0.26, 0, 0.27);
    bell.bezierCurveTo(0.29, 0.26, 0.09, -0.1, 0.31, -0.27);
    bell.closePath();
    pennant.add(new T.ShapeGeometry(bell).translate(0.61, 4.58, face), gold);
    pennant.box(gold, [0.55, 0.065, 0.009], [0.61, 4.922, face]);
    pennant.add(new T.CircleGeometry(0.066, 12).translate(0.61, 4.238, face), gold);
    for (const y of [4.025, 5.12]) {
      for (let j = -2; j <= 2; j++)
        pennant.add(
          new T.PlaneGeometry(0.069, 0.069)
            .rotateZ(Math.PI / 4)
            .translate(0.61 + j * 0.137, y, face),
          0xb15b41,
        );
    }
  }
  return pennant.build();
}

export function seatPaving(street: Street) {
  const stone = new MeshBatch();
  const y = sidewalk.height + 0.004;
  function surround(x: number, z: number, tree: boolean) {
    if (Math.abs(Math.abs(x - 840) - 7.1) > 0.2 || !insideCourt(z)) return;
    const end = tree ? 0.79 : 1.14;
    const w = tree ? 0.76 : 0.61;
    for (const s of [-1, 1]) {
      stone.box(0xa89a86, [2 * w, 0.012, 0.127], [x, y, z + s * (end + 0.07)]);
      if (tree) stone.box(0x847564, [0.118, 0.012, end * 2], [x + s * (w - 0.059), y, z]);
    }
    if (!tree)
      for (let i = -1; i <= 1; i++)
        stone.box(i === 0 ? 0x675c50 : 0x575049, [w * 2, 0.009, 0.744], [x, y, z + i * 0.76]);
  }
  for (const {
    center: [x, , z],
  } of street.trees)
    surround(x, z, true);
  for (const {
    center: [x, , z],
  } of street.benches)
    surround(x, z, false);
  return stone.build();
}
