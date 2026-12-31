import * as T from 'three';
import type { Elevation } from './city-pavilions';

const marble = 0xe2dbca,
  limestone = 0xc6bcaa,
  reveal = 0x817b72,
  bronze = 0x765b3d,
  glass = 0x273846;

// The arch has a shaded intrados and a real return to its backing.
// The upper pediment uses the same section flattened in elevation.
function vault(r: number, width: number, depth: number, rise = 1) {
  const outline = new T.Shape();
  outline.absarc(0, 0, r + width, 0, Math.PI, false);
  outline.absarc(0, 0, r, Math.PI, 0, true);
  outline.closePath();
  return new T.ExtrudeGeometry(outline, { depth, curveSegments: 12, bevelEnabled: false })
    .scale(1, rise, 1)
    .translate(0, 0, -depth);
}

// The south view down Broad Street stacks a door, a single balcony
// window and a triplet below the curved pediment. Keep the door leaves
// and the entire 2.72 m collision band on the existing atlas plane.
export function southPortal(e: Elevation, base: number) {
  const { roof, radius: r, face, block, piece, pier, belt, arch, sash, h } = e;
  const p = roof.portal;
  const spring = 4.02;
  const ledge = 8.35;
  const balcony = 13.29;
  const crown = h * 0.227;
  face(0, base, spring, -0.035, 2 * p);
  block(0, (crown + spring) / 2, -0.79, 2 * p, crown - spring, 0.66, limestone);

  // A bronze transom and fanlight close the bottom of the vista.
  block(0, spring - 0.09, -0.405, 2 * p, 0.18, 0.81, limestone);
  block(0, spring, 0.034, 2 * r, 0.28, 0.48, bronze);
  piece(new T.CircleGeometry(r, 28, 0, Math.PI), 0, spring, -0.17, glass);
  for (let k = 1; k < 8; k++) {
    const angle = (Math.PI * k) / 8;
    piece(
      new T.BoxGeometry(r, 0.094, 0.11).rotateZ(angle),
      (r * Math.cos(angle)) / 2,
      spring + (r * Math.sin(angle)) / 2,
      -0.083,
      bronze,
    );
  }
  arch(0, spring, 0.012, r * 0.51, 0.13, 0xb19263);
  piece(vault(r - 0.1, 0.61, 0.94), 0, spring, 0.27, marble);
  arch(0, spring, 0.29, r + 0.26, 0.095, reveal);
  block(0, spring + r + 0.19, 0.39, 0.72, 0.95, 0.49, marble);
  for (const s of [-1, 1]) {
    block(s * (r + 0.21), (base + spring) / 2, 0.048, 0.62, spring - base, 0.44, marble);
    for (const x of [p - 0.97, p - 0.21]) {
      pier(s * x, base + 0.25, ledge - 0.41, 0.261, 0.273);
      pier(s * x, ledge + 0.42, balcony - 0.46, 0.252, 0.257);
    }
    block(s * (p - 0.65), (spring + ledge) / 2, -0.36, 1.3, ledge - spring, 0.54, limestone);
    block(s * (p - 0.65), ledge - 0.48, 0.24, 1.87, 0.35, 1.07, marble);
  }
  block(0, ledge, -0.19, 2 * p, 0.66, 1.01, reveal);
  belt(0, ledge, 0.03, 2 * p);

  // Recess the glazing inside the pairs of piers. Rail and lintel
  // shadows separate the intermediate floor from the loggia above it.
  sash(0, ledge + 1.88, -0.44, 2.24, 2.72);
  piece(vault(1.12, 0.32, 0.88), 0, ledge + 3.24, 0.208, marble);
  for (const s of [-1, 1]) {
    pier(s * 1.76, ledge + 0.46, balcony - 0.44, 0.07, 0.227);
    const x = s * 3.21;
    block(x, ledge + 1.79, -0.34, 1.82, 2.61, 0.62, marble);
    block(x, ledge + 1.78, -0.002, 1.27, 2.13, 0.088, limestone);
    piece(new T.CircleGeometry(0.53, 16), x, ledge + 3.66, -0.4, reveal);
    piece(new T.TorusGeometry(0.54, 0.128, 6, 18), x, ledge + 3.66, -0.34, marble);
  }
  block(0, ledge + 0.42, 0.19, 4.35, 0.24, 1.59, marble);
  block(0, ledge + 1.36, 0.876, 4.08, 0.106, 0.138, bronze);
  for (let i = -5; i <= 5; i++) block(i * 0.388, ledge + 0.93, 0.87, 0.071, 0.82, 0.089, bronze);
  block(0, balcony, -0.16, 2 * p, 0.79, 0.92, reveal);
  belt(0, balcony, 0.143, 2 * p);

  for (const i of [-1, 0, 1]) {
    const x = i * 1.96;
    sash(x, balcony + 1.91, -0.467, 1.48, 2.83);
    piece(vault(0.74, 0.22, 0.74), x, balcony + 3.325, 0.115, marble);
    block(x, balcony + 0.423, -0.068, 1.86, 0.181, 1.05, marble);
  }
  for (const s of [-1, 1]) {
    pier(s * 0.98, balcony + 0.52, balcony + 3.22, -0.02, 0.154);
    pier(s * 3.19, balcony + 0.48, balcony + 4.35, 0.117, 0.235);
    sash(s * 4.52, balcony + 1.89, -0.443, 1.06, 2.73);
    block(s * 4.53, balcony + 4.41, -0.03, 2.01, 0.341, 1.14, marble);
  }
  const springTop = balcony + 4.62;
  block(0, springTop - 0.147, -0.195, 2 * p, 0.284, 0.67, limestone);
  block(0, springTop, 0.04, 7.01, 0.325, 1.39, marble);
  piece(new T.CircleGeometry(3.16, 24, 0, Math.PI).scale(1, 0.49, 1), 0, springTop, -0.45, reveal);
  piece(vault(3.17, 0.57, 1.24, 0.5), 0, springTop, 0.577, marble);
  piece(new T.TorusGeometry(0.477, 0.143, 6, 20), 0, springTop + 0.751, -0.335, limestone);
  belt(0, crown, 0.148, 2 * p);
}

// The side bays continue the upper stone storey beneath a narrow slate
// roof. The masonry sits behind the portal and returns at the corners.
export function southWing(e: Elevation, sign: number, z: number) {
  const { roof, h, block, pier, belt, sash } = e;
  const { portal, pier: edge, lights, step } = roof;
  const x = (sign * (edge + portal)) / 2;
  const width = edge - portal;
  const sill = h * 0.175;
  block(x, sill + 1.77, z - 0.154, width, 3.54, 0.347, limestone);
  for (const [j, u] of lights.slice(0, 6).entries()) {
    const a = sign * u;
    sash(a, sill + 1.45, z + 0.088, 1.43, 1.991);
    if (j === 1 || j === 4) {
      block(a, sill + 0.443, z + 0.31, 1.99, 0.275, 0.723, marble);
      block(a, sill + 3.16, z + 0.39, 2.13, 0.202, 0.77, marble);
    }
    if (j > 0) pier(a - (sign * step) / 2, sill + 0.42, sill + 3.32, z + 0.263, 0.173);
  }
  belt(x, sill + 3.62, z + 0.013, width);
}
