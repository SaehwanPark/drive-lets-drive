import * as THREE from 'three';
import type { LandmarkDef } from '../shared/city-pack';
import type { HallFinish } from './hall-atlas';
import { cityFloors, hallProfile, pavilionProfile } from './hall-profile';
import { southPortal, southWing } from './city-hall-south';
import type { MeshBatch } from './mesh-batch';

const stone = 0xd9d4c5,
  white = 0xeee8d4,
  joint = 0x857e75,
  granite = 0xb9b1a4;
const slate = 0x414b58,
  ink = 0x243040,
  patina = 0x48615e;
const base = 2.72,
  setback = 1.24;

// A face is measured from the outside plane of the existing masonry collider.
// All stone below the sill is a single flush course. Even the portal is closed.
function front(lm: LandmarkDef, wall: MeshBatch, finish: HallFinish, side: number) {
  const yaw = (side * Math.PI) / 2;
  const { w, d, h, radius, spring, paneWidth, paneHeight } = hallProfile(lm, side % 2 === 1);
  const roof = pavilionProfile(w, h);
  function piece(
    g: THREE.BufferGeometry,
    x: number,
    y: number,
    z: number,
    tint: number,
    paint = false,
  ) {
    const start = wall.vertexCount;
    wall.add(g.translate(x, y, d + z).rotateY(yaw), tint);
    if (paint) finish.push([start, wall.vertexCount]);
  }
  function block(
    x: number,
    y: number,
    z: number,
    width: number,
    height: number,
    depth: number,
    tint: number,
  ) {
    piece(new THREE.BoxGeometry(width, height, depth), x, y, z, tint);
  }
  function face(x: number, lo: number, hi: number, z: number, width: number) {
    // Sample the low uplights across the bases of the pilasters.
    const spans = Math.ceil(width / 0.66);
    piece(
      new THREE.PlaneGeometry(width, hi - lo, spans),
      x,
      (lo + hi) / 2,
      z,
      lo === 0 ? granite : stone,
      true,
    );
  }
  function arch(x: number, y: number, z: number, r: number, width: number, tint: number) {
    piece(new THREE.RingGeometry(r, r + width, 18, 1, 0, Math.PI), x, y, z, tint);
  }
  function pier(x: number, lo: number, hi: number, z: number, r: number) {
    piece(new THREE.CylinderGeometry(r * 0.88, r, hi - lo, 10), x, (lo + hi) / 2, z, stone);
    for (const sign of [-1, 1]) {
      const y = sign === 1 ? hi : lo;
      block(x, y, z, r * 2.83, 0.28, r * 2.89, white);
      block(x, y - sign * 0.24, z, r * 2.31, 0.156, r * 2.53, granite);
    }
  }
  function belt(x: number, y: number, z: number, width: number) {
    block(x, y - 0.246, z + 0.064, width + 0.28, 0.221, 0.48, joint);
    block(x, y, z + 0.126, width + 0.56, 0.327, 0.776, white);
    block(x, y + 0.223, z + 0.097, width + 0.33, 0.083, 0.564, granite);
  }
  function hood(x: number, y: number, z: number, width: number, rise: number) {
    const run = width / 2;
    for (const s of [-1, 1])
      piece(
        new THREE.BoxGeometry(Math.hypot(run, rise) + 0.07, 0.22, 0.51).rotateZ(
          -s * Math.atan2(rise, run),
        ),
        x + (s * run) / 2,
        y + rise / 2,
        z,
        white,
      );
    block(x, y - 0.05, z, width + 0.1, 0.15, 0.57, granite);
  }
  function sash(x: number, y: number, z: number, span: number, height: number) {
    block(x, y, z, span, height, 0.122, ink);
    block(x, y, z + 0.079, 0.083, height, 0.064, granite);
    block(x, y + height * 0.14, z + 0.088, span, 0.072, 0.052, granite);
    for (const s of [-1, 1])
      block(x + s * span * 0.56, y, z + 0.08, span * 0.128, height + 0.12, 0.281, stone);
    piece(
      new THREE.CircleGeometry(span * 0.5, 12, 0, Math.PI),
      x,
      y + height * 0.5,
      z + 0.065,
      ink,
    );
    arch(x, y + height * 0.5, z + 0.16, span * 0.5, 0.18, white);
  }
  return {
    w,
    d,
    h,
    radius,
    spring,
    paneWidth,
    paneHeight,
    roof,
    block,
    face,
    arch,
    piece,
    belt,
    pier,
    hood,
    sash,
  };
}

export type Elevation = ReturnType<typeof front>;

function entrance({
  h,
  roof,
  radius: r,
  spring,
  block,
  face,
  arch,
  piece,
  belt,
  pier,
  sash,
}: Elevation) {
  const p = roof.portal;
  face(0, base, 0.23 * h, -0.035, 2 * p);
  arch(0, spring, 0.057, r, r * 0.24, joint);
  for (let i = 0; i < 15; i++)
    piece(
      new THREE.RingGeometry(r, r + 0.643, 3, 1, (i * Math.PI) / 15, Math.PI / 15 - 0.016),
      0,
      spring,
      0.136,
      i % 3 ? white : stone,
    );
  block(0, spring + r + 0.37, 0.17, 0.83, 1.14, 0.63, white);
  for (const s of [-1, 1]) {
    block(s * (r + 0.281), (spring + base) / 2, 0.028, 0.63, spring - base, 0.365, stone);
    for (const u of [0.81, 0.98]) {
      pier(s * p * u, base + 0.31, 0.117 * h, 0.273, 0.294);
      pier(s * p * u, 0.131 * h, 0.211 * h, 0.336, 0.323);
    }
    block(s * p * 0.699, 0.163 * h, 0.07, 0.19, h * 0.076, 0.543, joint);
    block(s * p * 0.885, 0.123 * h, 0.12, 2.1, 0.41, 1.07, granite);
  }
  belt(0, 0.122 * h, 0.14, 2 * p);
  for (const i of [-1, 0, 1]) {
    const x = i * p * 0.394;
    sash(x, 0.156 * h, 0.03, 1.68, 3.69);
    block(x, 0.132 * h, 0.19, 2.16, 0.27, 0.668, white);
  }
  arch(0, 0.178 * h, 0.23, 3.36, 0.476, granite);
  arch(0, 0.178 * h, 0.47, 3.59, 0.23, white);
  for (let i = -7; i <= 7; i++) block((i * p) / 7.3, 0.219 * h, 0.255, 0.37, 0.662, 0.68, granite);
  belt(0, h * 0.227, 0.148, 2 * p);
}

function centreRoof({ h, roof, piece, block, sash, belt, pier, hood }: Elevation) {
  const p = roof.portal;
  // Only the returns need stone. A solid core directly behind the doors
  // alternates with the atlas at the cockpit's long viewing distance.
  for (const s of [-1, 1])
    piece(
      new THREE.PlaneGeometry(4.12, h * 0.229 - base).rotateY((s * Math.PI) / 2),
      s * p,
      (base + h * 0.229) / 2,
      -2.095,
      granite,
    );
  // Convex outer slopes and recessed oculi around the high central dormer.
  const top = roof.centreTop;
  const profile = [
    [h * 0.228, 1.08],
    [h * 0.263, 1.04],
    [h * 0.289, 0.976],
    [h * 0.315, 0.806],
    [top - 0.48, 0.628],
  ] as const;
  for (let i = 1; i < profile.length; i++) {
    const [lo, a] = profile[i - 1]!,
      [hi, b] = profile[i]!;
    piece(
      new THREE.CylinderGeometry(b, a, hi - lo, 4)
        .rotateY(Math.PI / 4)
        .scale(p * Math.SQRT2, 1, 5.07 * Math.SQRT2),
      0,
      (lo + hi) / 2,
      -5.084,
      slate,
    );
    for (const s of [-1, 1]) {
      const drift = (b - a) * 5.07;
      piece(
        new THREE.BoxGeometry(0.137, Math.hypot(hi - lo, drift) + 0.047, 0.155).rotateX(
          Math.atan2(drift, hi - lo),
        ),
        s * p * 0.492,
        (lo + hi) / 2,
        -5.013 + (a + b) * 2.535,
        granite,
      );
    }
  }
  belt(0, top - 0.435, -1.874, p * 1.31);
  block(0, top - 0.213, -5.084, p * 1.307, 0.426, 6.56, patina);
  block(0, h * 0.274, -0.891, p * 0.72, h * 0.086, 2.78, granite);
  sash(0, h * 0.26, 0.569, 2.04, h * 0.045);
  for (const s of [-1, 1]) {
    pier(s * p * 0.297, h * 0.235, h * 0.298, 0.693, 0.243);
    const x = p * 0.727 * s;
    piece(new THREE.CircleGeometry(0.646, 16), x, h * 0.264, 0.291, ink);
    piece(new THREE.TorusGeometry(0.689, 0.153, 6, 18), x, h * 0.264, 0.286, stone);
    block(x, h * 0.251, 0.169, 1.78, 0.233, 0.446, granite);
  }
  hood(0, h * 0.303, 0.74, p * 0.897, h * 0.016);
}

function wings(e: Elevation, south: boolean) {
  const { w, h, roof, paneWidth, paneHeight, face, block, pier, belt, sash, hood, piece } = e;
  const { portal, corner, pier: edge, lights, step, wingTop, cornerTop } = roof;
  face(0, 0, base, 0, w * 2);
  block(0, base + 0.134, -0.564, w * 2, 0.26, 1.394, granite);
  for (const s of [-1, 1]) {
    const x = (s * (edge + portal)) / 2,
      cornerX = s * (w - corner * 0.5);
    const width = edge - portal;
    face(x, base, h * 0.176, -setback, width);
    face(cornerX, base, h * 0.203, -0.085, corner);
    piece(
      new THREE.PlaneGeometry(setback - 0.085, h * 0.203 - base).rotateY((-s * Math.PI) / 2),
      s * edge,
      (h * 0.203 + base) / 2,
      -(setback + 0.085) / 2,
      granite,
    );
    block(x, (h * 0.176 + wingTop) / 2, -setback - 1.82, width, wingTop - h * 0.176, 3.54, slate);
    belt(x, h * 0.103, -setback, width);
    belt(x, h * 0.175, -setback, width);
    belt(cornerX, h * 0.103, -0.085, corner - 0.28);
    belt(cornerX, h * 0.201, -0.085, corner - 0.28);
    if (south) southWing(e, s, -setback);
    for (const [i, u] of lights.entries()) {
      const a = u * s,
        z = i < 6 ? -setback : -0.085;
      for (const v of cityFloors) {
        const y = h * v;
        block(a, y - paneHeight * 0.536, z + 0.095, paneWidth * 1.44, 0.212, 0.578, white);
        block(a, y + paneHeight * 0.56, z + 0.109, paneWidth * 1.39, 0.304, 0.602, stone);
        if (v === cityFloors[1] && (i + 1) % 3 !== 0)
          hood(a, y + paneHeight * 0.647, z + 0.185, paneWidth * 1.53, 0.443);
        for (const dx of [-1, 1])
          block(
            a + dx * paneWidth * 0.556,
            y,
            z + 0.026,
            paneWidth * 0.124,
            paneHeight,
            0.343,
            granite,
          );
      }
      if (i < 6 && !south) {
        const y = h * 0.194;
        block(a, y, z - 0.142, 1.543, 2.873, 0.682, granite);
        sash(a, y - 0.298, z + 0.257, 1.026, 1.696);
        hood(a, y + 1.207, z + 0.313, 2.017, 0.443);
      }
      if (i > 0 && i < 6)
        pier(a - (s * step) / 2, base + 0.391, 0.169 * h, z + 0.16, i % 3 === 0 ? 0.294 : 0.19);
    }
    for (const u of [edge + 0.212, w - 0.463]) {
      pier(s * u, base + 0.317, h * 0.193, 0.107, 0.236);
      block(s * u, h * 0.166, 0.06, 0.843, 0.366, 0.914, stone);
    }
    block(cornerX, h * 0.229, -0.829, 2.86, 4.481, 2.31, granite);
    sash(cornerX, h * 0.223, 0.422, 1.872, 2.772);
    hood(cornerX, h * 0.251, 0.435, 3.69, 0.821);
    block(cornerX, cornerTop - 0.193, -1.523, corner * 0.64, 0.386, 0.433, white);
  }
}

export function cityPavilions(lm: LandmarkDef, wall: MeshBatch, finish: HallFinish) {
  const w = lm.halfWidthX,
    d = lm.halfLengthZ,
    h = lm.heightM;
  const { corner, cornerTop, wingTop } = pavilionProfile(w, h);
  wall.box(
    slate,
    [2 * (w - setback - 0.13), wingTop - base - 0.13, 2 * (d - setback - 0.13)],
    [0, (wingTop + base - 0.13) / 2, 0],
  );
  for (const sx of [-1, 1])
    for (const sz of [-1, 1]) {
      const x = sx * (w - corner / 2),
        z = sz * (d - corner / 2);
      wall.add(
        new THREE.CylinderGeometry(0.571, 1, cornerTop - h * 0.202, 4)
          .rotateY(Math.PI / 4)
          .scale(corner * 0.733, 1, corner * 0.733)
          .translate(x, (cornerTop + h * 0.202) / 2, z),
        slate,
      );
      wall.box(patina, [corner * 0.629, 0.416, corner * 0.629], [x, cornerTop - 0.208, z]);
    }
  for (let i = 0; i < 4; i++) {
    const elevation = front(lm, wall, finish, i);
    const south = i === 0;
    wings(elevation, south);
    if (south) southPortal(elevation, base);
    else entrance(elevation);
    centreRoof(elevation);
  }
}
