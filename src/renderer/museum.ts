import * as T from 'three';
import type { Face } from './portico';
import { museumPlan as m, museumStairs, museumOrders, pedimentRise, cornice } from './museum-plan';

const warm = 0xd7ac75,
  sandstone = 0xe7c692,
  limestone = 0xb7a690;

function stair(f: Face) {
  const { box, art } = f;
  const last = museumStairs.at(-1)!;
  // The solid plane runs only from the ground up to the first stair.
  // Tread depth is taken out of the building, clear of the original road.
  for (let i = -8; i <= 8; i++)
    art('ashlar', limestone, 80 / 17, m.plinth, (i * 80) / 17, m.plinth / 2, 0);
  box(0x77695a, 79.912, m.plinth, 25, 0, m.plinth / 2, -12.525);
  for (const [index, step] of museumStairs.entries()) {
    const { top, begin, end, width, level } = step,
      depth = end - begin,
      z = -(end + begin) / 2;
    const h = top - m.plinth;
    // At road height the risers hide most of the tread. A dark bed under
    // the lip and a deeper stone at each landing keep the four flights legible.
    box(depth > 1 ? 0x7c6b56 : 0xa89883, width, h, depth, 0, top - h / 2, z);
    box(0x716454, width, 0.031, 0.036, 0, top - 0.062, -begin);
    const joints = 13 - level;
    for (let i = 1; i < joints; i++)
      box(
        0x74695a,
        0.033,
        0.129,
        0.03,
        ((i + 0.39 * (index % 2)) / joints - 0.5) * width,
        top - 0.111,
        -begin,
      );
    box(0xe4d0b5, width + 0.019, 0.043, 0.074, 0, top - 0.022, -begin - 0.016);
    for (const side of [-1, 1]) {
      const w = m.wing - width / 2;
      const edge = side * (width / 2 + w / 2);
      box(0x9e886f, w, h + 0.51, depth, edge, m.plinth + (h + 0.51) / 2, z);
      box(sandstone, 0.765, 0.172, depth, side * (width / 2 + 0.314), top + 0.487, z);
      if (depth > 1) {
        const x = side * (width / 2 + 0.4);
        box(0x927a5f, 1.145, 1.21, 1.08, x, top + 0.481, z);
        box(sandstone, 1.37, 0.19, 1.33, x, top + 1.085, z);
        box(0xffcc80, 1.13, 0.087, 0.074, x, top + 0.888, z + 0.544, f.glow);
        box(
          0x96a693,
          0.068,
          0.073,
          depth,
          side * (width / 2 + 1.38 + level * 0.33),
          top + 0.544,
          z,
        );
      }
    }
  }
  const d = 22 - last.end;
  box(limestone, m.wing * 2, m.terrace - m.plinth, d, 0, (m.terrace + m.plinth) / 2, -22 + d / 2);
  for (const side of [-1, 1]) {
    const x = (side * (40 + m.wing)) / 2,
      w = 40 - m.wing;
    for (let j = 0; j < 3; j++) {
      const h = (m.terrace - m.plinth) / 3,
        y = m.plinth + (j + 0.5) * h;
      box(limestone, w, h, 22, x, y, -11.06);
      for (let k = -1; k <= 1; k++)
        art('ashlar', j === 1 ? 0xb59e80 : 0xcebea4, w / 3, h, x + (k * w) / 3, y, -0.02);
      box(0x84715c, w, 0.093, 0.178, x, y + h / 2 - 0.046, -0.052);
    }
    for (let j = -1; j <= 1; j++) {
      box(0x514134, 2.83, 3.46, 0.05, x + j * 4, 4.406, 0.008);
      art('lattice', 0x92979b, 2.393, 3.059, x + j * 4, 4.381, 0.041);
    }
    box(sandstone, w, 0.39, 0.627, x, m.terrace - 0.19, -0.182);
  }
}

function pediment(f: Face, span: number, top: number, center: boolean) {
  const { box, wall, pos, art } = f;
  const base = top + cornice,
    rise = pedimentRise(span);
  box(warm, span * 2, 1.99, 4.547, 0, top + 0.967, -2.133);
  box(0x704430, span * 2, 0.128, 0.43, 0, top + 0.603, 0.209);
  box(sandstone, span * 2 + 0.21, 0.286, 0.542, 0, top + 0.161, 0.141);
  box(sandstone, span * 2 + 0.51, 0.227, 4.911, 0, base - 0.117, -1.893);
  if (center) art('museum', 0xeedcba, 18.342, 1.038, 0, top + 1.254, 0.164);
  const n = Math.floor(span / 0.656);
  for (let i = -n; i <= n; i++) box(0xc39058, 0.313, 0.159, 0.45, i * 0.656, base - 0.308, 0.19);
  const apex = base + rise;
  wall.quad(
    0x9e583e,
    pos(-span, base, 0),
    pos(span, base, 0),
    pos(0.01, apex, 0),
    pos(-0.01, apex, 0),
  );
  const length = Math.hypot(span, rise);
  wall.quad(
    0x904b37,
    pos(span, base, -4.28),
    pos(-span, base, -4.28),
    pos(-0.01, apex, -4.28),
    pos(0.01, apex, -4.28),
  );
  for (const sign of [-1, 1]) {
    const beam = (y: number, h: number, d: number, ink: number) => {
      wall.add(
        new T.BoxGeometry(length + 0.24, h, d)
          .rotateZ(-sign * Math.atan2(rise, span))
          .translate(...pos((sign * span) / 2, base + rise / 2 + y, 0.592 - d / 2)),
        ink,
      );
    };
    const x = sign * span;
    const ridge = (z: number) => pos(0, apex + 0.135, z);
    const eave = (z: number) => pos(x, base + 0.135, z);
    if (sign < 0) wall.quad(m.roof, eave(0), ridge(0), ridge(-4.28), eave(-4.28));
    else wall.quad(m.roof, ridge(0), eave(0), eave(-4.28), ridge(-4.28));
    beam(-0.069, 0.417, 4.955, sandstone);
    beam(0.191, 0.153, 4.878, m.roof);
    for (let j = 0; j < n; j++)
      box(
        0x6c6554,
        0.106,
        0.213,
        0.108,
        (sign * (j + 0.5) * span) / n,
        apex + 0.33 - (rise * (j + 0.5)) / n,
        0.292,
      );
  }
}

type Column = (face: Face, at: number, top: number) => void;

export function eastStair(f: Face, shifted: (axis: number, back: number) => Face, column: Column) {
  stair(f);
  for (const { axis, back, span, count, pitch, top, base } of museumOrders) {
    const face = { ...shifted(axis, back), base };
    const { art, box } = face;
    const center = axis === 0;
    box(warm, 2 * span, top - base, 0.449, 0, (base + top) / 2, -4.163);
    for (let i = 0; i < count; i++) {
      const x = (i - (count - 1) / 2) * pitch;
      column(face, x, top);
      if (i === count - 1) break;
      const middle = x + pitch / 2;
      const door = center && Math.abs(middle) < 4;
      const h = top - base - (door ? 0.468 : 3.42);
      box(0x473b30, pitch - 0.29, h + 0.455, 0.19, middle, (base + top) / 2, -3.874);
      art(
        door ? 'glass' : 'lattice',
        door ? 0x999394 : 0xbfb9a8,
        pitch - 0.629,
        h,
        middle,
        (base + top) / 2,
        -3.769,
      );
      if (center && Math.abs(middle) > 8.9) {
        box(0x643621, 2.331, 0.14, 0.16, middle, top - 0.294, -1.797);
        art('banner', 0xffffff, 2.246, 8.586, middle, top - 4.653, -1.788);
      }
    }
    pediment(face, span, top, center);
  }
  for (const side of [-1, 1]) {
    const w = m.wing - museumOrders[0]!.span;
    const x = side * (m.wing - w / 2),
      h = m.gallery - m.terrace;
    f.box(warm, w, h, 3.98, x, m.terrace + h / 2, -18.966);
    for (let j = -1; j <= 1; j++)
      f.art('lattice', 0x999591, 2.092, h - 3.926, x + j * 3.694, m.terrace + h / 2, -16.95);
    f.box(sandstone, w, 0.69, 4.22, x, m.gallery, -18.848);
    // Inner return from the end pavilion to the recessed gallery.
    const j = side * (m.wing + 0.091);
    f.box(warm, 0.266, h, 13.6, j, m.terrace + h / 2, -10.8);
    for (let k = 0; k < 4; k++) {
      const z = -5.77 - k * 3.144;
      f.box(0x59453b, 0.32, 5.79, 1.646, j, m.terrace + 5.59, z);
      f.box(0xe2c08e, 0.48, 0.24, 1.971, j, m.terrace + 2.672, z);
    }
  }
}

export function museumSide(f: Face, back: boolean) {
  const { box, art, span } = f;
  const count = back ? 18 : 12,
    w = (span * 2) / count;
  for (let i = 0; i < count; i++) {
    const x = (i + 0.5) * w - span;
    art('ashlar', limestone, w, m.plinth, x, m.plinth / 2, 0);
    art('ashlar', 0xb4a085, w, m.terrace - m.plinth, x, (m.terrace + m.plinth) / 2, 0);
    box(0x624939, w * 0.524, 3.15, 0.07, x, 4.239, 0.024);
    art('lattice', 0x91887a, w * 0.46, 2.931, x, 4.249, 0.063);
    const h = m.gallery - m.terrace;
    box(warm, w, h + 0.414, 1.156, x, m.terrace + (h + 0.414) / 2, -0.59);
    box(0x725135, w * 0.518, 6.648, 0.142, x, 13.73, -0.014);
    art('lattice', 0xcfc5b0, w * 0.461, 6.26, x, 13.73, 0.069);
    box(sandstone, w * 0.643, 0.238, 0.516, x, 10.4, 0.109);
    box(sandstone, 0.526, h, 0.57, x - w / 2, m.terrace + h / 2, 0.07);
    if (i === 2 || i === count - 3) {
      box(0x59483b, 2.692, 0.152, 0.36, x, 18.89, 0.434);
      art('banner', 0xffffff, 2.336, 9.25, x, 14.271, 0.462);
    }
  }
  for (const y of [m.plinth, m.terrace, m.gallery]) {
    box(sandstone, span * 2, 0.285, 0.735, 0, y + 0.128, 0.054);
    box(0x805b42, span * 2, 0.137, 0.62, 0, y - 0.12, 0.066);
  }
  box(warm, span * 2, 1.455, 1.68, 0, m.gallery + 0.998, -0.59);
  box(sandstone, span * 2, 0.37, 1.811, 0, m.gallery + 1.896, -0.498);
  for (let j = -span + 0.596; j < span; j += 0.77)
    box(0xb1865c, 0.378, 0.235, 0.36, j, m.gallery + 1.664, 0.274);
}

export function galleryRoof(f: Face) {
  const { box } = f;
  const rear = m.portico + 4.265;
  box(0xb4926d, 79.918, m.gallery - 0.054, 51.94 - rear, 0, m.gallery / 2, -(52 + rear) / 2);
  box(m.roof, 79.818, 1.961, 51.94 - rear, 0, m.gallery + 1.042, -(52 + rear) / 2);
  box(0x2a3641, 79.913, 0.382, 34.085, 0, m.gallery + 2.213, -34.927);
  // Seamed metal with a low central rooflight over the rear gallery.
  box(0x435c65, 44.79, 0.997, 14.62, 0, 21.924, -34.97);
  for (let i = -18; i <= 18; i++) box(0x978a6a, 0.15, 0.174, 14.64, i * 1.217, 22.416, -34.97);
  const w = 40 - m.wing;
  for (const side of [-1, 1]) {
    const x = (m.wing + w / 2) * side;
    box(0xc1986b, w - 0.33, m.gallery - m.terrace, 17.011, x, (m.gallery + m.terrace) / 2, -12.721);
    box(warm, w, 2.009, 17.128, x, m.gallery + 1.016, -12.754);
    box(m.roof, w, 0.39, 17.229, x, m.gallery + 2.126, -12.751);
    for (let i = 0; i < 17; i++)
      box(
        0x57615e,
        0.12,
        0.186,
        16.988,
        side * (m.wing + 0.28 + i * 0.889),
        m.gallery + 2.315,
        -12.848,
      );
  }
}
