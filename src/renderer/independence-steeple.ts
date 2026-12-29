import * as T from 'three';
import type { LandmarkDef } from '../shared/city-pack';
import type { MeshBatch } from './mesh-batch';
import { steepleFrame } from './state-house-plan';

const timber = 0xeee6dc,
  shadow = 0x65656a,
  brass = 0xc79f55,
  ink = 0x23343c;
const cream = 0xcfc3b0,
  copper = 0x445052;

function stair(lm: LandmarkDef, wall: MeshBatch, z: number) {
  const d = lm.halfLengthZ;
  const brick = 0x994d39;
  const out = (
    width: number,
    height: number,
    depth: number,
    x: number,
    y: number,
    p: number,
    tint: number,
  ) => {
    wall.box(tint, [width, height, depth], [x, y, d + p]);
  };
  wall.box(brick, [9.71, 10.51, 2 * (d - z)], [0, 16.652, z]);
  out(9.81, 9.11, 0.407, 0, 7.287, 0.211, 0xa45340);
  for (const side of [-1, 1]) {
    for (const x of [2.52, 4.568]) {
      out(0.491, 9.68, 0.411, x * side, 16.769, 0.136, 0xae5941);
      for (const y of [12.67, 16.987, 20.778])
        out(0.663, 0.247, 0.531, x * side, y, 0.243, 0xa97359);
    }
    out(0.343, 2.042, 0.326, 1.219 * side, 3.746, 0.557, cream);
    out(0.487, 0.278, 0.514, 1.219 * side, 4.66, 0.632, timber);
  }
  out(2.129, 1.944, 0.258, 0, 3.7, 0.378, timber);
  out(0.062, 1.948, 0.187, 0, 3.708, 0.519, shadow);
  out(3.65, 0.308, 1.14, 0, 4.788, 0.901, cream);
  for (const side of [-1, 0, 1]) {
    const x = 1.691 * side;
    const w = side === 0 ? 1.721 : 0.763;
    out(w + 0.213, 3.826, 0.295, x, 7.067, 0.601, timber);
    out(w, 3.624, 0.122, x, 7.081, 0.762, ink);
    const bars = side === 0 ? 5 : 2;
    for (let j = 1; j < bars; j++)
      out(0.052, 3.654, 0.069, x + w * (j / bars - 0.5), 7.081, 0.845, timber);
    for (let i = 1; i < 7; i++) out(w, 0.053, 0.082, x, 5.279 + 0.518 * i, 0.845, timber);
  }
  const fan = new T.CircleGeometry(0.883, 18, 0, Math.PI).translate(0, 8.893, d + 0.791);
  wall.add(fan, ink);
  wall.add(
    new T.TorusGeometry(0.935, 0.118, 6, 18, Math.PI).translate(0, 8.893, d + 0.834),
    timber,
  );
  for (let k = -3; k <= 3; k++) {
    wall.add(
      new T.BoxGeometry(0.038, 0.875, 0.082)
        .translate(0, 0.436, 0)
        .rotateZ((k * Math.PI) / 8)
        .translate(0, 8.893, d + 0.857),
      cream,
    );
  }
  out(4.68, 0.267, 0.679, 0, 5.121, 0.708, cream);
  for (const x of [-1.753, 1.753]) out(1.461, 0.305, 0.713, x, 8.935, 0.671, cream);
  for (const [y, w] of [
    [11.882, 10.963],
    [16.362, 10.428],
    [21.532, 10.72],
  ] as const) {
    wall.box(shadow, [w, 0.316, w + 1.02], [0, y, z]);
    wall.box(timber, [w + 0.35, 0.241, w + 1.322], [0, y + 0.239, z]);
  }
  for (let side = 0; side < 4; side++) {
    const yaw = (side * Math.PI) / 2;
    const depth = side % 2 ? 4.855 : d - z;
    const trim = (geo: T.BufferGeometry, y: number, front: number, color: number) => {
      wall.add(
        geo
          .translate(0, y, depth + front)
          .rotateY(yaw)
          .translate(0, 0, z),
        color,
      );
    };
    trim(new T.CircleGeometry(0.813, 18), 14.427, 0.102, ink);
    trim(new T.TorusGeometry(0.879, 0.105, 5, 20), 14.427, 0.164, timber);
    for (let j = 0; j < 4; j++)
      trim(new T.BoxGeometry(0.057, 1.56, 0.069).rotateZ((j * Math.PI) / 4), 14.427, 0.151, timber);
    trim(new T.BoxGeometry(1.715, 3.315, 0.191), 19.098, 0.105, timber);
    trim(new T.BoxGeometry(1.437, 3.056, 0.171), 19.098, 0.153, ink);
    for (const dx of [-0.34, 0, 0.34])
      trim(new T.BoxGeometry(0.046, 3.029, 0.103).translate(dx, 0, 0), 19.098, 0.212, timber);
    for (let j = 0; j < 4; j++)
      trim(new T.BoxGeometry(1.413, 0.06, 0.139), 18.15 + 0.59 * j, 0.201, timber);
    for (const s of [-1, 1])
      trim(
        new T.BoxGeometry(2.008, 0.219, 0.356).rotateZ(s * -0.319).translate(s * 0.906, 0, 0),
        17.013,
        0.249,
        cream,
      );
  }
}

export function independenceSteeple(lm: LandmarkDef, wall: MeshBatch, glow: MeshBatch) {
  const { z, y, scale } = steepleFrame(lm);
  stair(lm, wall, z);
  const r = lm.heightM * 0.071;
  const dialY = lm.heightM * 0.705;
  const center = y + scale * dialY;
  const s = r * scale;
  const box = (span: number, level: number, h: number, tone: number) =>
    wall.box(tone, [span, h, span], [0, level, z]);
  box(2 * s, center, 7.832, timber);
  box(9.656, 22.133, 0.678, cream);
  for (const k of [-1, 1]) {
    box(2 * s + 0.628, center + k * 3.135, 0.452, cream);
    box(2 * s + 1.211, center + k * 3.292, 0.169, shadow);
    box(2 * s + 1.65, center + k * 3.469, 0.219, timber);
  }
  for (let j = 0; j < 4; j++) {
    const yaw = (j * Math.PI) / 2;
    const flat = (geo: T.BufferGeometry, out: number, tint: number) => {
      wall.add(
        geo
          .translate(0, dialY, r + out)
          .scale(scale, scale, scale)
          .rotateY(yaw)
          .translate(0, y, z),
        tint,
      );
    };
    flat(new T.TorusGeometry(2.29, 0.136, 6, 36), 0.123, cream);
    flat(new T.TorusGeometry(2.09, 0.082, 6, 36), 0.128, brass);
    for (const k of [-1, 1]) {
      flat(new T.BoxGeometry(0.348, 6.043, 0.204).translate(k * (r - 0.139), 0, 0), 0.031, timber);
    }
    const disc = (radius: number, out: number, tint: number) => {
      glow.add(new T.CircleGeometry(radius, 40).translate(0, dialY, r + out).rotateY(yaw), tint);
    };
    disc(2.104, 0.132, 0xffdeb1);
    disc(0.182, 0.336, brass);
    for (let k = 0; k < 12; k++) {
      const a = (k * Math.PI) / 6;
      flat(new T.BoxGeometry(0.092, 0.232, 0.073).translate(0, 1.911, 0).rotateZ(a), 0.184, ink);
    }
  }
  const drum = (start: number, end: number, low: number, high: number, tint: number, count = 8) => {
    wall.add(
      new T.CylinderGeometry(high, low, end - start, count)
        .rotateY(Math.PI / count)
        .translate(0, (end + start) / 2, z),
      tint,
    );
  };
  box(8.49, 29.955, 0.561, cream);
  box(7.201, 30.546, 0.709, timber);
  drum(30.862, 31.31, 3.695, 3.813, timber);
  drum(31.29, 35.813, 2.413, 2.413, ink);
  for (let i = 0; i < 8; i++) {
    const yaw = (i * Math.PI) / 4;
    const add = (obj: T.BufferGeometry, tint: number) =>
      wall.add(obj.rotateY(yaw).translate(0, 0, z), tint);
    for (const s of [-1, 1]) {
      add(
        new T.CylinderGeometry(0.174, 0.203, 3.997, 7).translate(s * 0.924, 33.31, 2.772),
        timber,
      );
      for (const h of [31.518, 34.873])
        add(new T.BoxGeometry(0.504, 0.247, 0.587).translate(s * 0.921, h, 2.69), cream);
    }
    add(new T.TorusGeometry(0.915, 0.187, 6, 12, Math.PI).translate(0, 34.913, 2.72), timber);
    for (let k = 0; k < 7; k++)
      add(new T.BoxGeometry(1.651, 0.109, 0.236).translate(0, 31.777 + k * 0.382, 2.318), 0x44464a);
  }
  drum(35.853, 36.262, 3.53, 3.756, timber);
  drum(36.261, 36.493, 3.816, 3.685, copper);
  drum(36.49, 37.443, 3.657, 2.768, copper);
  drum(37.443, 38.192, 2.768, 0.932, 0x546264);
  drum(38.192, 38.353, 0.955, 1.007, cream);
  drum(38.352, 39.71, 0.829, 0.712, shadow);
  for (let j = 0; j < 8; j++) {
    wall.add(
      new T.CylinderGeometry(0.063, 0.093, 1.421, 6)
        .translate(0, 39.044, 0.791)
        .rotateY((j * Math.PI) / 4)
        .translate(0, 0, z),
      timber,
    );
  }
  drum(39.692, 40.138, 1.071, 0.613, timber);
  drum(40.138, 42.994, 0.62, 0.112, copper);
  drum(42.994, 44, 0.053, 0.043, brass);
  wall.add(new T.SphereGeometry(0.238, 10, 7).translate(0, 43.112, z), brass);
  wall.box(brass, [1.33, 0.101, 0.105], [0, 43.748, z]);
  wall.box(brass, [0.338, 0.394, 0.101], [0.448, 43.768, z]);
}
