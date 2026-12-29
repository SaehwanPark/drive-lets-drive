import { type BlockDesign, shopHeight } from './block-design';
import { section } from './market-east';
import type { Placement } from './nearby-instances';
import { bankFront } from './old-addresses';
import type { Front } from './shop-glass';

const sandstone = 0xd1bfa6;
const steel = 0x505955;

// Draw a continuous cornice, but split the wall beneath it into
// individual narrow lots. The dark fillet at each joint is recessed.
export function oldMasonry(
  b: BlockDesign,
  side: number,
  yaw: number,
  at: Front,
  trim: Placement[],
) {
  const address = b.old;
  if (!address) return;
  const { columns, width, floors, axis, level, pitch, rise } = section(b, side);
  const { kind } = address;
  const height = b.heightM;
  const cast = kind === 'press' || kind === 'bank';
  const render = kind === 'plaster';
  const detail = cast ? steel : render ? 0xf2e1bf : 0xd5c4a7;
  const shadow = cast ? 0x32362f : 0x53382c;
  const pad = (x: number, y: number, w: number, h: number, d: number, color: number) => {
    trim.push({ center: at(x, y, d * 0.5 - 0.008), size: [w, h, d + 0.016], yaw, color });
  };
  const cornice = (y: number, w: number, t: number, color: number) =>
    pad(0, y, width + t, w, t, color);
  cornice(height - 0.345, 0.38, 0.472, shadow);
  cornice(height - 0.161, 0.204, 0.689, detail);
  cornice(height - 0.043, 0.119, 0.823, render ? 0xe4cfa5 : 0x7f7964);
  for (let j = 1; j < columns; j++) {
    const inBank = kind === 'bank' && j >= bankFront.start && j <= bankFront.stop;
    const x = axis(j);
    if (inBank) {
      const edge = j === bankFront.start || j === bankFront.stop;
      const h = height - shopHeight;
      pad(x, shopHeight + h / 2, edge ? 0.466 : 0.32, h, 0.357, 0xb2a693);
      pad(x, shopHeight + h / 2, edge ? 0.221 : 0.153, h, 0.396, sandstone);
      for (const y of [shopHeight + 0.65, height - 0.699]) pad(x, y, 0.535, 0.221, 0.511, 0xd6c6aa);
      continue;
    }
    const party = j % (render ? 4 : 3) === 0;
    if (!cast && !party) continue;
    if (party) {
      pad(
        x,
        (height + shopHeight) / 2,
        0.336,
        height - shopHeight,
        0.318,
        render ? 0xb5a486 : 0x784837,
      );
      pad(x, height + 0.26, 0.538, 0.682, 0.447, 0x866350);
      pad(x, height + 0.624, 0.621, 0.115, 0.461, detail);
    } else {
      for (let k = 0; k < floors; k++) {
        pad(x, level(k + 0.5), 0.176, rise, 0.242, steel);
        pad(x, level(k + 0.527), 0.081, rise * 0.677, 0.268, 0x7b847a);
        pad(x, level(k + 0.94), 0.288, rise * 0.08, 0.327, 0x99866e);
      }
    }
  }
  for (let i = 0; i < columns; i++) {
    const bank = kind === 'bank' && i >= bankFront.start && i < bankFront.stop;
    const x = axis(i + 0.5);
    const base = bank ? sandstone : detail;
    for (let j = 0; j < floors; j++) {
      const sill = level(j + 0.128);
      pad(x, sill, pitch * 0.809, 0.114, 0.228, base);
      pad(x, sill - 0.091, pitch * 0.732, 0.075, 0.164, bank ? 0x847664 : shadow);
      if (j + 1 === floors && bank) continue;
      const head = level(j + 0.864);
      if (cast) {
        pad(x, head + 0.081, pitch * 0.829, 0.179, 0.236, bank ? 0xb5aa94 : steel);
        pad(x, head + 0.176, pitch * 0.76, 0.064, 0.278, bank ? 0xcfb593 : 0x736c5a);
        if (j + 1 < floors)
          pad(x, level(j + 1), pitch * 0.594, rise * 0.11, 0.129, bank ? 0xa69883 : 0x353533);
      } else {
        pad(x, head, pitch * 0.744, 0.176, 0.17, render ? 0xd5c0a4 : 0x9a654f);
        pad(x, head + 0.022, 0.219, 0.287, 0.226, base);
      }
    }
    if (bank) continue;
    if (i % 3 === 0 || render) {
      pad(x, height - 0.536, 0.289, 0.331, 0.582, base);
      pad(x, height - 0.651, 0.331, 0.088, 0.359, shadow);
    }
  }
  if (kind === 'bank') {
    const center = axis((bankFront.start + bankFront.stop) / 2);
    const span = pitch * (bankFront.stop - bankFront.start);
    pad(center, 4.564, span + 0.8, 0.408, 0.724, sandstone);
    pad(center, height, span + 0.545, 0.314, 0.951, sandstone);
    pad(center, height + 0.749, span * 0.611, 1.25, 0.324, 0xb69d85);
    pad(center, height + 1.405, span * 0.682, 0.215, 0.489, sandstone);
    for (const sign of [-1, 1]) {
      const x = center + sign * span * 0.435;
      pad(x, height + 0.688, 0.775, 1.163, 0.451, 0xb6aa95);
      pad(x, height + 1.207, 0.938, 0.188, 0.601, sandstone);
    }
  }
}
