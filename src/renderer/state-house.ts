import * as T from 'three';
import type { LandmarkDef } from '../shared/city-pack';
import { stateHousePlan } from './state-house-plan';
import type { HallFinish } from './hall-atlas';
import type { MeshBatch, Point } from './mesh-batch';

const ash = 0x51474a,
  stone = 0xd6c5ae,
  white = 0xece6d7,
  brick = 0x994c39;
const datum = 2.72;

// The sill and the upper windows use the same projection. At car
// height, each metre of the collision face is covered exactly once.
function front(lm: LandmarkDef, batch: MeshBatch, finish: HallFinish, i: number) {
  const side = i % 2 === 1;
  const { w, d, core, gallery, top, arch, sill, eaves, windows, arcades, main } = stateHousePlan(
    lm,
    side,
  );
  const yaw = (i * Math.PI) / 2,
    cos = Math.round(Math.cos(yaw)),
    sin = Math.round(Math.sin(yaw));
  const p = (x: number, y: number, out: number): Point => [
    cos * x + sin * (d + out),
    y,
    cos * (d + out) - sin * x,
  ];
  const box = (
    x: number,
    y: number,
    out: number,
    sx: number,
    sy: number,
    sz: number,
    t: number,
  ) => {
    batch.box(t, side ? [sz, sy, sx] : [sx, sy, sz], p(x, y, out));
  };
  const begin = batch.vertexCount;
  const panel = (x: number, x2: number, y: number, high: number) => {
    batch.quad(lm.primaryColorHex, p(x, y, 0), p(x2, y, 0), p(x2, high, 0), p(x, high, 0));
  };
  for (let j = 0; j < 12; j++) {
    const left = (j / 6 - 1) * w,
      right = ((j + 1) / 6 - 1) * w;
    panel(left, right, 0, datum);
    if (side) panel(left, right, datum, eaves);
  }
  if (!side) {
    for (const sign of [-1, 1]) {
      const span = (a: number, b: number, y: number) =>
        panel(sign > 0 ? a : -b, sign > 0 ? b : -a, datum, y);
      span(gallery, w, eaves);
      span(core, gallery, sill);
      for (let j = 0; j < 5; j++) span((j * core) / 5, ((j + 1) * core) / 5, top);
    }
  }
  finish.push([begin, batch.vertexCount]);

  // The wing panes open below the collision split. Their reveals are
  // in the atlas up to the belt. Above, add the stone returns and keys.
  for (const { x, upper, lower, width, height } of windows) {
    if (x === 0 && side) continue;
    if (i === 0 && Math.abs(x) < 4.048) continue;
    for (const y of [lower, upper]) {
      if (y === lower && x === 0) continue;
      const head = y + height / 2;
      if (head < datum) continue;
      const bottom = Math.max(datum, y - height / 2);
      if (bottom > datum) box(x, bottom - 0.192, 0.079, width + 0.407, 0.121, 0.304, stone);
      box(x, head + 0.103, 0.065, width + 0.326, 0.153, 0.219, white);
      box(x, head + 0.216, 0.113, 0.289, 0.261, 0.268, stone);
      for (const s of [-1, 1])
        box(
          x + s * width * 0.551,
          (head + bottom) * 0.5,
          0.047,
          0.103,
          head - bottom,
          0.146,
          white,
        );
    }
  }
  if (side) {
    box(0, eaves - 0.175, 0.072, 2 * w, 0.486, 0.377, stone);
    box(0, eaves - 0.027, 0.185, 2 * w + 0.6, 0.143, 0.549, white);
    return;
  }
  for (const x of arcades) {
    const radius = arch * 0.395;
    const mould = new T.TorusGeometry(radius, 0.109, 5, 16, Math.PI)
      .translate(x, 4.27, d + 0.059)
      .rotateY(yaw);
    batch.add(mould, 0xb57958);
    box(x, 5.368, 0.13, 0.29, 0.318, 0.301, stone);
    for (const sign of [-1, 1]) {
      box(x + sign * radius, 3.47, 0.039, 0.168, 1.52, 0.174, 0x914933);
      box(x + sign * radius, 4.216, 0.088, 0.394, 0.17, 0.265, stone);
    }
  }
  for (const sign of [-1, 1]) {
    const x = (w + gallery) * 0.5;
    box(x, eaves - 0.187, 0.102, w - gallery, 0.39, 0.364, stone);
    box(x, eaves - 0.024, 0.206, w - gallery + 0.56, 0.172, 0.527, white);
    box(sign * (gallery + core) * 0.5, sill - 0.127, 0.11, gallery - core, 0.274, 0.395, 0xd0b89b);
    for (const edge of [core - 0.236, w - 0.214]) {
      const hi = edge > core ? eaves : top;
      for (let k = 0; k < Math.floor((hi - datum) / 0.365); k++) {
        box(
          sign * edge,
          datum + 0.183 + k * 0.365,
          0.033,
          k % 2 ? 0.408 : 0.216,
          0.344,
          0.137,
          stone,
        );
      }
    }
  }
  for (const x of main)
    if (x !== 0) {
      box(x, 6.109, 0.036, 1.57, 0.92, 0.165, 0xc0aea1);
      box(x, 6.146, 0.126, 1.363, 0.725, 0.057, stone);
    }
  for (const y of [5.127, 7.022]) box(0, y, 0.117, 2 * core, 0.153, 0.346, 0xc6997c);
  box(0, top - 0.51, 0.093, core * 2 + 0.485, 0.459, 0.306, 0x736052);
  for (let j = -33; j <= 33; j++)
    box((j * core) / 33, top - 0.443, 0.185, 0.168, 0.246, 0.394, stone);
  box(0, top - 0.163, 0.133, 2 * core + 0.94, 0.275, 0.631, white);
  box(0, top + 0.036, 0.132, 2 * core + 1.14, 0.141, 0.837, stone);
  for (const s of [-1, 1]) {
    box(1.22 * s, 3.661, 0.128, 0.298, 1.881, 0.335, white);
    box(1.22 * s, 4.455, 0.144, 0.493, 0.266, 0.421, stone);
  }
  box(0, 4.713, 0.207, 3.078, 0.248, 0.687, white);
}

export function stateHouse(lm: LandmarkDef, batch: MeshBatch, finish: HallFinish) {
  const { w, d, core, wing, gallery, top, eaves, sill } = stateHousePlan(lm, false);
  function roof(x: number, r: number, bottom: number, height: number, ratio: number) {
    const cap = new T.CylinderGeometry(ratio, 1, height, 4)
      .rotateY(Math.PI / 4)
      .scale(Math.SQRT2 * r, 1, Math.SQRT2 * (d + 0.329))
      .translate(x, bottom + height * 0.5, 0);
    batch.add(cap, ash);
    batch.box(
      0x625452,
      [r * 2 * ratio + 0.125, 0.145, 2 * (d + 0.331) * ratio + 0.109],
      [x, bottom + height, 0],
    );
  }
  for (let i = 0; i < 4; i++) front(lm, batch, finish, i);
  const fill = (x: number, width: number, high: number) => {
    batch.box(brick, [width - 0.034, high - datum, 2 * d - 0.129], [x, (high + datum) / 2, 0]);
  };
  fill(0, 2 * core, top);
  const rise = 2.38,
    taper = 0.871;
  roof(0, core + 0.327, top, rise, taper);
  // Follow the actual flat cap, not a fraction of the footprint on the slope.
  // North and south are visible in the NPS views. The short return behind
  // the chimney stacks on each end follows the compressed game plan.
  const deck = top + rise + 0.0725;
  const rx = (core + 0.327) * taper - 0.064;
  const rz = (d + 0.329) * taper - 0.064;
  function railing(side: number, end: boolean) {
    const span = end ? rz : rx;
    const place = (a: number, h: number, width: number, height: number, depth: number) => {
      batch.box(
        white,
        end ? [depth, height, width] : [width, height, depth],
        end ? [side * rx, deck + h, a] : [a, deck + h, side * rz],
      );
    };
    place(0, 0.07, 2 * span + 0.18, 0.16, 0.232);
    place(0, 1.012, 2 * span + 0.16, 0.144, 0.181);
    const count = 9 * Math.round((2 * span) / 3.1);
    for (let i = 0; i < count + (end ? 0 : 1); i++) {
      if (end && i === 0) continue;
      const pier = i % 9 === 0;
      const size = pier ? 0.201 : 0.084;
      place(span * ((2 * i) / count - 1), pier ? 0.601 : 0.55, size, pier ? 1.21 : 0.86, size);
    }
  }
  for (const s of [-1, 1]) {
    const x = s * (w - wing / 2);
    fill(x, wing, eaves);
    fill((s * (gallery + core)) / 2, gallery - core, sill);
    roof(x, wing / 2 + 0.338, eaves, 2.695, 0.36);
    roof((s * (gallery + core)) / 2, (gallery - core) / 2 + 0.088, sill, 0.632, 0.63);
    railing(s, false);
    railing(s, true);
    // Carry the cornice around the exposed end above the lower arcade.
    batch.box(0x674437, [0.45, 0.39, 2 * d], [core * s, top - 0.33, 0]);
    batch.box(stone, [0.67, 0.23, 2 * d + 0.55], [core * s, top - 0.07, 0]);
    for (const side of [-1, 1]) {
      const x = (core - 0.66) * side;
      const z = s * (d - 4.982);
      // A bonded shoulder emerges from the pitched roof below two flues.
      batch.box(brick, [1.103, 3.42, 3.118], [x, top + 1.66, z]);
      batch.box(0x804739, [1.24, 0.204, 3.22], [x, top + 3.31, z]);
      for (const offset of [-0.835, 0.835]) {
        batch.box(brick, [1.016, 1.59, 1.31], [x, top + 4.14, z + offset]);
        batch.box(0xad674c, [1.161, 0.219, 1.45], [x, top + 4.85, z + offset]);
        batch.box(0x58453e, [1.232, 0.141, 1.51], [x, top + 5.01, z + offset]);
      }
    }
  }
}
