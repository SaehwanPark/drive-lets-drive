import * as THREE from 'three';
import type { LandmarkDef } from '../shared/city-pack';
import type { MeshBatch } from './mesh-batch';

const marble = 0xdad6c9,
  returnStone = 0xa49c91,
  cornice = 0xf5edd8;
const bronze = 0x405358,
  recess = 0x384455,
  shadow = 0x706c67;

// The clock hands and their four sight lines use the same centre and radius
// as tower-clock. The depth below the dial comes from a separate arcade.
function clockStage(wall: MeshBatch, glow: MeshBatch, h: number, angle: number) {
  const r = h * 0.071;
  function piece(geo: THREE.BufferGeometry, x: number, y: number, z: number, tint: number) {
    wall.add(geo.translate(x * r, y * h, z * r).rotateY(angle), tint);
  }
  function box(
    x: number,
    y: number,
    z: number,
    w: number,
    height: number,
    depth: number,
    tint: number,
  ) {
    piece(new THREE.BoxGeometry(w * r, height * h, depth * r), x, y, z, tint);
  }
  function arch(y: number, inner: number, outer: number, z: number, tint: number) {
    piece(new THREE.RingGeometry(inner * r, outer * r, 24, 1, 0, Math.PI), 0, y, z, tint);
  }
  function column(x: number, y: number, height: number, depth: number, radius: number) {
    piece(
      new THREE.CylinderGeometry(r * radius * 0.84, r * radius, h * height, 10),
      x,
      y,
      depth,
      marble,
    );
    for (const s of [-1, 1]) {
      box(x, y + s * height * 0.49, depth, radius * 2.53, 0.009, radius * 2.53, cornice);
      box(x, y + s * height * 0.41, depth, radius * 2.08, 0.004, radius * 2.08, returnStone);
    }
  }
  // Narrow the arcade in three stages towards the clock.
  for (const [y, width, height, depth] of [
    [0.297, 0.38, 0.052, 1.156],
    [0.408, 0.42, 0.055, 1.156],
    [0.529, 0.35, 0.067, 1.063],
  ] as const) {
    const spring = y + height / 2;
    box(0, y, depth, width * 2, height, 0.028, recess);
    piece(new THREE.CircleGeometry(width * r, 18, 0, Math.PI), 0, spring, depth + 0.018, recess);
    arch(spring, width, width + 0.12, depth + 0.068, cornice);
    arch(spring, width + 0.12, width + 0.175, depth + 0.059, returnStone);
    box(0, spring + width * 0.071, depth + 0.081, 0.138, 0.024, 0.173, marble);
    for (const side of [-1, 1]) {
      box(side * width * 0.5, y, depth + 0.038, 0.059, height, 0.051, bronze);
      box(side * (width + 0.06), y, depth + 0.04, 0.115, height, 0.158, marble);
      box(side * 0.837, y + 0.002, depth + 0.02, 0.436, height * 1.22, 0.105, returnStone);
    }
    for (let i = -1; i <= 1; i++)
      box(0, y + i * 0.016, depth + 0.049, width * 2, 0.0029, 0.053, 0x969182);
  }
  for (const s of [-1, 1]) {
    column(s * 0.67, 0.535, 0.105, 1.203, 0.092);
    column(s * 1.032, 0.535, 0.107, 1.172, 0.133);
    column(s * 1.17, 0.699, 0.107, 1.076, 0.116);
    box(s * 0.983, 0.694, 1.014, 0.154, 0.105, 0.217, marble);
    box(s * 1.06, 0.615, 1.067, 0.312, 0.037, 0.227, returnStone);
    box(s * 1.074, 0.405, 1.194, 0.3, 0.098, 0.28, marble);
    for (const i of [-1, 1])
      box(s * (0.845 + i * 0.101), 0.615, 1.186, 0.074, 0.037, 0.122, marble);
    column(s * 0.936, 0.294, 0.102, 1.188, 0.133);
  }
  // Each face owns the ornament at its clockwise corner.
  box(1.08, 0.781, 1.08, 0.256, 0.02, 0.256, returnStone);
  piece(new THREE.SphereGeometry(r * 0.128, 10, 8), 1.08, 0.792, 1.08, bronze);
  piece(new THREE.ConeGeometry(0.117 * r, 0.039 * h, 8), 1.08, 0.806, 1.08, bronze);
  for (let i = -6; i <= 6; i++) {
    box(i * 0.181, 0.467, 1.314, 0.087, 0.015, 0.097, marble);
    box(i * 0.181, 0.593, 1.278, 0.104, 0.01, 0.146, cornice);
  }
  for (let i = -2; i <= 2; i++) box(i * 0.212, 0.614, 1.077, 0.117, 0.024, 0.108, recess);
  const dial = (radius: number, depth: number) =>
    new THREE.CylinderGeometry(r * radius, r * radius, 0.115, 48)
      .rotateX(Math.PI / 2)
      .translate(0, h * 0.705, r + depth)
      .rotateY(angle);
  wall.add(dial(0.936, 0.025), recess);
  for (const [radius, tint] of [
    [0.923, marble],
    [0.828, 0xc8af70],
    [0.766, bronze],
  ] as const)
    piece(new THREE.TorusGeometry(r * radius, r * 0.028, 6, 48), 0, 0.705, 1.015, tint);
  glow.add(dial(0.732, 0.133), 0xffedbe);
  for (let n = 0; n < 12; n++) {
    const length = n % 3 === 0 ? 0.173 : 0.124;
    wall.add(
      new THREE.BoxGeometry(r * 0.049, r * length, 0.033)
        .translate(0, r * (0.708 - length * 0.5), 0)
        .rotateZ((n * Math.PI) / 6)
        .translate(0, 0.705 * h, r + 0.218)
        .rotateY(angle),
      bronze,
    );
  }
  glow.add(dial(0.066, 0.313), 0x9a752d);
  // The curved pediment sits behind the ribs of the metal lantern.
  arch(0.744, 0.467, 0.596, 1.121, shadow);
  arch(0.744, 0.597, 0.704, 1.137, cornice);
  for (const side of [-1, 1]) box(side * 0.903, 0.757, 1.113, 0.48, 0.013, 0.29, marble);
}

function lantern(wall: MeshBatch, h: number) {
  const r = h * 0.071;
  const profile = [
    [0.764, 1.248],
    [0.791, 1.176],
    [0.826, 1.109],
    [0.866, 0.996],
    [0.894, 0.792],
    [0.904, 0.63],
    [0.912, 0.48],
  ] as const;
  const drum = (y0: number, y1: number, base: number, top: number, color: number, sides = 16) => {
    wall.add(
      new THREE.CylinderGeometry(top * r, base * r, (y1 - y0) * h, sides)
        .rotateY(Math.PI / sides)
        .translate(0, 0.5 * (y0 + y1) * h, 0),
      color,
    );
  };
  for (let i = 1; i < profile.length; i++) {
    const [lo, a] = profile[i - 1]!,
      [hi, b] = profile[i]!;
    drum(lo, hi, a, b, i < 2 ? returnStone : 0x889597);
    const run = (b - a) * r,
      rise = (hi - lo) * h;
    for (let j = 0; j < 12; j++) {
      const yaw = (Math.PI * (j + 0.5)) / 6;
      wall.add(
        new THREE.BoxGeometry(0.062 * r, Math.hypot(run, rise) + 0.075, 0.067 * r)
          .rotateX(Math.atan2(run, rise))
          .translate(0, (h * (hi + lo)) / 2, (r * (a + b)) / 2)
          .rotateY(yaw),
        marble,
      );
    }
    if (i === 2 || i === 3)
      for (let j = 0; j < 6; j++) {
        const t = j / 6,
          k = a + (b - a) * t;
        drum(lo + (hi - lo) * t, lo + (hi - lo) * t + 0.0019, k + 0.013, k + 0.01, 0x58666a);
      }
  }
  for (let i = 0; i < 8; i++) {
    const angle = ((i + 0.5) * Math.PI) / 4;
    wall.add(
      new THREE.TorusGeometry(0.104 * r, 0.024 * r, 5, 14)
        .translate(0, h * 0.88, 0.915 * r)
        .rotateY(angle),
      cornice,
    );
    wall.add(
      new THREE.CircleGeometry(0.094 * r, 14).translate(0, h * 0.88, 0.921 * r).rotateY(angle),
      bronze,
    );
  }
  drum(0.91, 0.917, 0.53, 0.534, returnStone);
  drum(0.917, 0.929, 0.477, 0.344, marble);
  drum(0.929, 0.938, 0.365, 0.352, cornice);
  // An abstract, patinated metal finial at the compressed skyline height.
  drum(0.938, 0.95, 0.224, 0.177, bronze, 8);
  drum(0.95, 0.978, 0.191, 0.142, 0x334847, 8);
  drum(0.978, 0.988, 0.144, 0.072, bronze, 8);
  drum(0.988, 0.992, 0.126, 0.129, 0x304343, 8);
  drum(0.992, 1, 0.077, 0.062, 0x364c49, 8);
}

// The iron upper stage starts at 361 ft on a 548 ft tower. Set the clock
// back towards the north wing, keeping all four faces and hands in register.
export function clockFrame(lm: LandmarkDef) {
  const scale = 0.72;
  return { scale, y: lm.heightM * (361 / 548 - 0.766 * scale), z: -lm.halfLengthZ * 0.57 };
}

export function municipalTower(wall: MeshBatch, glow: MeshBatch, lm: LandmarkDef) {
  const h = lm.heightM;
  const r = h * 0.071;
  function course(bottom: number, top: number, width: number, tint: number) {
    wall.box(
      tint,
      [2 * r * width, (top - bottom) * h, 2 * r * width],
      [0, (h * (bottom + top)) / 2, 0],
    );
  }
  course(0.16, 0.463, 1.15, 0xbeb5a8);
  course(0.463, 0.64, 1.055, 0xc4bbb1);
  course(0.64, 0.765, 1, marble);
  for (const [y, reach] of [
    [0.242, 1.297],
    [0.356, 1.315],
    [0.469, 1.354],
    [0.597, 1.306],
    [0.639, 1.313],
    [0.766, 1.279],
  ] as const) {
    course(y - 0.012, y - 0.007, reach - 0.045, shadow);
    course(y - 0.007, y, reach, marble);
    course(y, y + 0.003, reach - 0.014, returnStone);
    course(y + 0.003, y + 0.007, reach + 0.038, cornice);
  }
  for (let i = 0; i < 4; i++) clockStage(wall, glow, h, (i * Math.PI) / 2);
  lantern(wall, h);
  const frame = clockFrame(lm);
  // Shape the shaft before the unscaled, wider street elevations are appended.
  wall.shape((x, y, z) => {
    const cap = h * 0.766;
    const rise =
      y <= cap ? frame.y + y * frame.scale : h - ((h - y) * (1 - 361 / 548)) / (1 - 0.766);
    return [x * frame.scale, rise, z * frame.scale + frame.z];
  });
}
