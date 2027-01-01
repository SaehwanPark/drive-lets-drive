import { shopHeight, storeys, windowCount, type BlockDesign } from './block-design';
import type { Front } from './shop-glass';
import type { MeshBatch } from './mesh-batch';
import type { Placement } from './nearby-instances';

// Number of upper windows sharing a pier or a parapet on these elevations.
export const pierStride = { cafe: 3, garment: 4, exhibition: 3, theatre: 5, exchange: 3 } as const;

export function section(b: BlockDesign, side: number) {
  const width = 2 * (side % 2 ? b.halfLengthZ : b.halfWidthX);
  const floors = storeys(b, shopHeight);
  const columns = windowCount(b, width);
  const pitch = width / columns;
  const rise = (b.heightM - shopHeight) / floors;
  const axis = (i: number) => pitch * i - width / 2;
  const level = (i: number) => shopHeight + rise * i;
  return { width, floors, columns, pitch, rise, axis, level };
}

// An opaque spandrel and a return into the street give each storey
// depth at a grazing angle. Glass remains at the collision line.
export function marketEast(
  b: BlockDesign,
  side: number,
  yaw: number,
  at: Front,
  trim: Placement[],
) {
  const { width, floors, columns, pitch, rise, axis, level } = section(b, side);
  const top = b.heightM;
  const panel = (x: number, y: number, w: number, h: number, d: number, color: number) => {
    trim.push({ center: at(x, y, d / 2 - 0.013), size: [w, h, d + 0.026], yaw, color });
  };
  function belt(y: number, h: number, d: number, t: number) {
    panel(0, y, width + d * 1.66, h, d, t);
  }
  function fluting(i: number, base: number, end: number, span: number, d: number, t: number) {
    const x = axis(i),
      height = end - base,
      y = (base + end) * 0.5;
    panel(x, y, span, height, d, t);
    for (const sign of [-1, 1])
      panel(x + sign * span * 0.39, y, 0.059, height, d + 0.067, 0xd8c1a4);
  }
  const head = (y: number, d: number, low: number, high: number) => {
    belt(y - 0.215, 0.127, d * 0.56, 0x50423d);
    belt(y, 0.334, d * 0.86, low);
    belt(y + 0.144, 0.089, d, high);
  };
  if (b.east === 'bank') {
    // Continuous pale fins with a dark service spine on the south return.
    for (let i = 1; i < floors; i++) {
      const y = level(i);
      belt(y, 0.514, 0.158, 0x3d474f);
      belt(y + 0.246, 0.055, 0.192, 0x96a0a2);
      belt(y - 0.255, 0.072, 0.181, 0x252d32);
    }
    for (let k = 0; k <= columns; k++) {
      const x = axis(k);
      if (k % 3 === 0 || k === columns) {
        panel(x, (top + level(2)) / 2, 0.538, top - level(2), 0.493, 0xbbb8aa);
        panel(x + 0.217, (top + level(2)) / 2, 0.128, top - level(2), 0.547, 0xe2ded0);
      } else panel(x, (top + level(2)) / 2, 0.067, top - level(2), 0.199, 0x30373e);
    }
    const south = side === 0;
    if (side !== 2) {
      const size = (south ? 5 : 3) * pitch,
        x = south ? 0 : (side === 1 ? -1 : 1) * (width - size) * 0.5;
      const h = top - level(2) + 0.42;
      panel(x, top + 0.42 - h * 0.5, size, h, 0.612, 0x292f33);
      for (let k = 1; k <= 5; k++)
        panel(x + size * (k / 6 - 0.5), top + 0.42 - h * 0.5, 0.096, h, 0.646, 0x4f5354);
    }
    // Two mezzanines wrap the corner. The canopy sits below these.
    const y = level(1);
    for (let i = 0; i <= columns; i++) {
      const heavy = i % 4 === 0 || i === columns;
      panel(
        axis(i),
        y,
        heavy ? 0.408 : 0.081,
        2 * rise,
        heavy ? 0.427 : 0.123,
        heavy ? 0x303335 : 0xa2a29d,
      );
    }
    for (const k of [0, 1, 2]) belt(level(k), k === 1 ? 0.275 : 0.471, 0.44, 0x252b31);
    for (const u of [-1, 1]) belt(level(2) + u * 0.269, 0.073, 0.515, 0xbfbdb3);
    head(top - 0.25, 0.514, 0x434950, 0xc0bcb1);
    return;
  }
  if (b.east === 'terminal') {
    // Pairs of windows in deep red terracotta piers. Silhouette and
    // string courses continue behind the separately modelled arches.
    for (let i = 0; i <= columns; i += 2) {
      const end = i === 0 || i === columns;
      fluting(i, level(2) + 0.27, level(11), end ? 0.89 : 0.479, end ? 0.573 : 0.324, 0xb65e43);
      panel(axis(i), level(1), 0.616, 2 * rise, 0.36, 0xb47551);
      for (let j = 2; j < 12; j++)
        panel(axis(i), level(j), 0.677, 0.23, 0.414, j === 2 ? 0xe9b485 : 0xae6244);
    }
    for (let j = 1; j <= floors; j++) {
      const broad = j === 2 || j === 11 || j === floors;
      if (broad) head(level(j) - 0.236, j === floors ? 0.831 : 0.604, 0xaa5539, 0xe1ad7e);
      else {
        belt(level(j) - 0.062, 0.144, 0.178, 0x843a2a);
        belt(level(j) + 0.063, 0.101, 0.224, 0xd99e76);
      }
    }
    for (let k = 0; k < columns * 4; k++)
      panel(axis(k / 4 + 0.125), top - 0.69, 0.27, 0.392, 0.438, 0xd79971);
    return;
  }
  if (b.east === 'garment' || b.east === 'cafe') {
    // Individual parapets and family groups of lintels break up a long
    // cadastral rectangle without inventing another collision volume.
    const n = pierStride[b.east];
    for (let i = 0; i < columns; i += n) {
      const end = Math.min(i + n, columns),
        span = (end - i) * pitch,
        x = axis((end + i) / 2);
      const variant = (i / n + side + b.seed) % 4;
      const trim = [0xe0c3a0, 0xb8a18c, 0x7d8078, 0xd7bb93][variant]!;
      const clay = [0xa7604e, 0x743f33, 0x8c5646, 0xb1785e][variant]!;
      const h = top - shopHeight;
      panel(axis(i), (top + shopHeight) / 2, 0.56, h, 0.197, clay);
      panel(axis(i) + 0.241, (top + shopHeight) / 2, 0.071, h, 0.246, trim);
      panel(x, top - 0.518, span - 0.067, 0.669, 0.276, clay);
      panel(x, top - 0.23 + variant * 0.15, span - 0.047, 0.128, 0.606, trim);
      panel(x, top - 0.361 + variant * 0.15, span - 0.048, 0.17, 0.501, 0x50413a);
      for (let j = i; j < end; j++) {
        panel(axis(j + 0.5), top - 0.591, 0.263, 0.459, 0.45, trim);
        for (let f = 0; f < floors; f++) {
          const y = level(f);
          panel(
            axis(j + 0.5),
            y + 0.888 * rise,
            pitch * 0.785,
            0.253,
            0.216,
            variant === 1 ? clay : trim,
          );
          panel(axis(j + 0.5), y + 0.142 * rise, pitch * 0.738, 0.142, 0.239, trim);
          if (variant === 3) panel(axis(j + 0.5), y + 0.842 * rise, 0.251, 0.429, 0.279, trim);
        }
      }
    }
    return;
  }
  if (b.east === 'exhibition' || b.east === 'theatre') {
    const truss = b.east === 'exhibition';
    const span = pierStride[b.east];
    const colour = truss ? 0x848278 : 0x4b5358;
    for (let i = 0; i <= columns; i++) {
      const major = i % span === 0 || i === columns;
      const h = top - shopHeight;
      panel(
        axis(i),
        top - h / 2,
        major ? 0.624 : 0.126,
        h,
        major ? 0.593 : 0.21,
        major ? colour : 0x778587,
      );
      if (major) {
        panel(axis(i), level(1.35), 0.831, 2.7 * rise, 0.685, 0x454944);
        panel(axis(i), level(1.35), 0.103, 2.69 * rise, 0.72, 0xa5977e);
      }
    }
    for (let j = 1; j <= floors; j++) {
      if (j === 3 || j === floors) head(level(j) - 0.219, 0.831, colour, 0xcdc5b5);
      else belt(level(j), truss ? 0.25 : 0.587, 0.233, colour);
    }
    return;
  }
  const split = b.east === 'exchange' ? pierStride.exchange : 2;
  const field = b.east === 'exchange' ? 0x9e8a75 : 0xc1b7a3;
  for (let i = 0; i <= columns; i++) {
    const broad = i % split === 0 || i === columns;
    if (broad) fluting(i, level(1), top - 0.896, 0.812, 0.51, field);
    else panel(axis(i), level(floors / 2), 0.36, top - shopHeight, 0.205, field);
    if (broad) {
      panel(axis(i), level(0.48), 1.072, 0.96 * rise, 0.433, 0x786758);
      for (let j = 0; j < 7; j++)
        panel(axis(i), level(0.07 + 0.136 * j), 1.12, 0.448, 0.538, field);
    }
  }
  for (const j of [1, Math.max(2, floors - 2), floors])
    head(level(j) - 0.258, 0.716, field, 0xe0d6bf);
}

// Decorative roof components use the same coordinate system as the site.
// The mast sits on the service block. No rooftop lettering is imported.
export function marketRoof(b: BlockDesign, roof: MeshBatch) {
  const top = b.heightM,
    w = b.halfWidthX,
    l = b.halfLengthZ;
  function box(x: number, y: number, z: number, a: number, h: number, d: number, t: number) {
    roof.box(t, [a, h, d], [b.centerX + x, top + y + h / 2, b.centerZ + z]);
  }
  if (b.east === 'bank') {
    box(0, 0.48, l - 6, 14.4, 7.29, 11.77, 0x30363c);
    for (let j = 0; j < 5; j++) box(0, 5.131 + j * 0.548, l - 5.98, 14.69, 0.14, 11.881, 0x616566);
    for (let i = 0; i < 4; i++)
      box(-4 + i * 2.31, 7.72, l - 7, 0.162, 4 + i * 2.6, 0.162, 0x525a61);
    for (const sign of [-1, 1]) {
      box(0, 3.78, sign * l * 0.53, w * 1.18, 0.421, 0.572, 0x555b60);
      box(0, 6.31, sign * l * 0.53, w * 1.18, 0.231, 0.398, 0x555b60);
      for (let i = -5; i <= 5; i++)
        box(i * w * 0.107, 0.49, sign * l * 0.53, 0.195, 5.821, 0.195, 0x4d545a);
    }
  } else if (b.east === 'terminal') {
    for (const a of [-1, 1])
      for (const c of [-1, 1]) {
        box(a * (w - 4.65), 0.494, c * (l - 3), 8.988, 1.46, 5.894, 0x9f513a);
        box(a * (w - 4.65), 1.901, c * (l - 3), 9.216, 0.225, 5.965, 0xd59e71);
      }
    for (let j = -9; j <= 9; j++) {
      const y = Math.sqrt(1 - (j / 10) ** 2) * 6;
      box(j * w * 0.083, 0.522, 0, w * 0.087, y, l * 1.692, j % 2 ? 0x556968 : 0x50605e);
      box(j * w * 0.083, y + 0.522, 0, w * 0.082, 0.19, l * 1.7, 0x819494);
    }
  }
}
