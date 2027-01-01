import type { ArchBay } from './arch-plan';
import { plinth, shopHeight, type BlockDesign } from './block-design';
import type { MarketRooms } from './market-rooms';
import type { MeshBatch } from './mesh-batch';
import type { Awnings } from './shop-awning';
import type { DisplayWindows, Front } from './shop-glass';

// Both street faces run east-west. Depth is measured inward from the
// original solid line. Share Market's materials, including its closed glass.
function joinery(rooms: MarketRooms, at: Front) {
  const solid =
    (batch: MeshBatch) =>
    (
      tint: number,
      x: number,
      width: number,
      low: number,
      high: number,
      front: number,
      back: number,
    ) =>
      batch.box(
        tint,
        [width, high - low, back - front],
        at(x, (low + high) / 2, -(back + front) / 2),
      );
  const stone = solid(rooms.stone),
    metal = solid(rooms.metal),
    light = solid(rooms.glow);
  function pane(x: number, w: number, lo: number, hi: number, z = 0) {
    const a = x - w / 2,
      b = x + w / 2;
    rooms.glass.quad(0x94adbb, at(a, lo, -z), at(b, lo, -z), at(b, hi, -z), at(a, hi, -z));
  }
  function doors(x: number, w: number, count: number, depth: number) {
    for (const z of [0, depth]) {
      pane(x, w, 0.13, 2.58, z);
      for (let i = 0; i <= count; i++)
        metal(0x776553, x + w * (i / count - 0.5), 0.083, 0.11, 2.6, z, z + 0.095);
      metal(0x342e2b, x, w, 0.02, 0.19, z, z + 0.1);
      metal(0xa89068, x, w, 2.48, 2.59, z, z + 0.1);
      for (let i = 0; i < count; i++) {
        const pull = x + w * ((i + (i % 2 ? 0.15 : 0.85)) / count - 0.5);
        metal(0xcfaa71, pull, 0.055, 0.84, 1.48, z, z + 0.068);
      }
    }
  }
  return { stone, metal, light, pane, doors };
}
type Tools = ReturnType<typeof joinery>;

// Extend the weight of the upper wall to grade. The narrow dark courses
// are recessed and terminate at the actual edges of each opening.
function pier({ stone }: Tools, x: number, w: number, color: number, depth: number) {
  stone(0x433c37, x, w, 0, shopHeight, 0.04, depth);
  stone(0x524d47, x, w, 0, 0.34, 0, 0.04);
  let base = 0.34;
  for (const top of [1.16, 2.03, 2.9, 3.46, shopHeight]) {
    stone(color, x, w, base + 0.024, top, 0, 0.04);
    base = top;
  }
}

function publicBay(t: Tools, b: BlockDesign, bay: ArchBay) {
  const { stone, metal, light, pane, doors } = t;
  const { x, width } = bay;
  const theatre = b.east === 'theatre';
  const wall = theatre ? 0x534f4e : b.east === 'exchange' ? 0xa38f78 : 0x948f83;
  const frame = theatre ? 0x885d3e : 0x39444a;
  if (bay.kind === 'return') {
    pier(t, x, width, wall, 0.65);
    return;
  }
  if (bay.kind === 'office') {
    // A quieter side wall with punched windows. Deep fins screen the
    // work spaces and leave solid shoulders below the upper piers.
    const count = Math.max(2, Math.round(width / 4.7));
    const pitch = width / count;
    for (let i = 0; i < count; i++) {
      const u = x + pitch * (i + 0.5 - count / 2);
      const w = pitch * (theatre ? 0.47 : 0.64);
      const sill = theatre ? 1.73 : 1.12;
      for (const sign of [-1, 1]) pier(t, u + (sign * (pitch + w)) / 4, (pitch - w) / 2, wall, 1.4);
      stone(wall, u, w, 0, sill, 0, 1.4);
      stone(wall, u, w, 3.38, shopHeight, 0, 1.4);
      stone(0x292f31, u, w, sill, 3.38, 1.32, 1.4);
      pane(u, w, sill, 3.38);
      metal(frame, u, w, sill, sill + 0.095, 0, 0.46);
      metal(frame, u, w, 2.84, 2.94, 0, 0.18);
      metal(frame, u, 0.104, sill, 3.38, 0, 0.31);
      for (const f of [-1, 0, 1]) stone(0x887f71, u + f * w * 0.26, 0.17, sill, 3.38, 0.36, 0.98);
    }
    return;
  }
  const entry = bay.kind === 'vestibule';
  const span = entry ? Math.min(10.8, width - 1.9) : width * (theatre ? 0.73 : 0.64);
  const depth = entry ? 4.8 : theatre ? 0.74 : 1.64;
  const sill = entry ? plinth.height : theatre ? 0.57 : 0.88;
  const head = entry ? 3.59 : theatre ? 3.18 : 3.41;
  const jamb = (width - span) / 2;
  for (const sign of [-1, 1]) {
    pier(t, x + (sign * (span + jamb)) / 2, jamb, wall, depth);
    metal(frame, x + sign * (span / 2 - 0.076), 0.152, sill, head, 0, entry ? 1.28 : 0.23);
  }
  stone(wall, x, span, head, shopHeight, 0, depth);
  stone(0x272929, x, span, 0, sill, 0, depth);
  stone(0x262527, x, span, sill, head, depth, depth + 0.09);
  metal(frame, x, span, head - 0.135, head, 0, 0.26);
  light(0xf9ddab, x, span - 0.48, head - 0.11, head - 0.035, 0.29, 0.48);
  if (entry) {
    // Outer doors close on the collision plane. Two rows of stiles and
    // the side lights frame the deeper foyer under the entrance hood.
    const leaves = b.east === 'exchange' ? 2 : 4;
    const opening = leaves * 1.09;
    doors(x, opening, leaves, 1.81);
    pane(x, opening, 2.59, head);
    const wing = (span - opening) / 2;
    for (const sign of [-1, 1]) {
      const u = x + (sign * (opening + wing)) / 2;
      pane(u, wing, 0.21, head);
      metal(frame, u, wing, sill, 0.24, 0, 0.3);
      metal(frame, u, wing, 2.48, 2.59, 0, 0.11);
      metal(frame, u, 0.065, 0.21, head, 0, 0.16);
      stone(0x8a7963, u, wing * 0.74, 0.02, 3.44, 2.76, 3.27);
      light(0xf1cb94, u, wing * 0.53, 1.25, 2.16, 2.7, 2.76);
    }
    metal(frame, x, span + 0.7, 3.36, 3.63, -1.62, 0);
    metal(0xbfa87c, x, span + 0.72, 3.37, 3.43, -1.67, -1.61);
    for (const z of [0.75, 2.18, 3.93]) light(0xffdda3, x, opening, 3.46, 3.56, z, z + 0.25);
    return;
  }
  pane(x, span, sill, head);
  metal(0xa88b66, x, span, sill, sill + 0.084, 0, 0.25);
  // The theatre carries individual poster cases. A deeper exhibition
  // window holds a stepped scale model, separated from the street by glass.
  if (theatre) {
    const count = Math.round(span / 3);
    for (let i = 0; i < count; i++) {
      const u = x + span * ((i + 0.5) / count - 0.5);
      const tone = [0x854939, 0x345459, 0x9d7a48][i % 3]!;
      metal(frame, u, 1.59, 0.73, 3.03, 0.34, 0.48);
      light(0xe3d1af, u, 1.44, 0.8, 2.96, 0.3, 0.34);
      stone(tone, u, 1.35, 1.13, 2.91, 0.27, 0.3);
      stone(0x302f31, u - 0.2, 0.49, 1.13, 1.8 + i * 0.19, 0.23, 0.27);
      metal(0xd6aa70, u + 0.27, 0.22, 1.13, 2.68 - i * 0.18, 0.23, 0.27);
      if (i) metal(frame, u - span / count / 2, 0.105, sill, head, 0, 0.55);
    }
  } else {
    const n = b.east === 'exchange' ? 3 : 4;
    for (let i = 1; i < n; i++) metal(frame, x + span * (i / n - 0.5), 0.101, sill, head, 0, 0.29);
    if (b.east === 'exchange') {
      // The office corner has a long reception desk and a slatted screen.
      stone(0x674634, x, span * 0.83, sill, 1.29, 0.46, 1.17);
      metal(0xb89f76, x, span * 0.86, 1.29, 1.36, 0.39, 1.22);
      for (let i = 0; i < 7; i++)
        stone(0xaf8860, x + span * (i / 14 - 0.41), 0.105, 1.36, head, 1.24, 1.52);
      light(0xe4cc99, x + span * 0.21, span * 0.28, 1.73, 2.56, 1.51, 1.63);
      return;
    }
    stone(0x6a594a, x, span * 0.76, sill, 1.17, 0.46, 1.38);
    for (const [dx, w, h, z] of [
      [-0.28, 0.14, 0.34, 0.74],
      [-0.13, 0.13, 0.91, 0.82],
      [0.035, 0.17, 0.5, 0.56],
      [0.21, 0.12, 1.18, 0.88],
      [0.295, 0.08, 0.61, 0.57],
    ] as const)
      stone(0xd1bd9f, x + span * dx, w * span, 1.17, 1.17 + h, z, z + 0.37);
  }
}

function storefront(
  t: Tools,
  b: BlockDesign,
  bay: Extract<ArchBay, { kind: 'store' }>,
  at: Front,
  labels: Awnings,
  displays: DisplayWindows,
) {
  const { stone, metal, pane, light, doors } = t;
  const { shop, stair, x, width } = bay;
  const { offset, door, width: span } = shop;
  const cafe = b.east === 'cafe';
  const brick = cafe ? 0x935742 : 0x824539;
  const wood = cafe ? 0x355049 : 0x42302b;
  const side = (width - span - Math.abs(stair)) / 2;
  const depth = cafe ? 1.36 : 1.83;
  const head = shop.awning ? 2.78 : 3.09;
  const sill = cafe ? 0.72 : 0.49;
  for (const sign of [-1, 1]) pier(t, x + (sign * (width - side)) / 2, side, brick, depth);
  if (stair) {
    const w = Math.abs(stair),
      dir = Math.sign(stair);
    const u = x - dir * (width / 2 - side - w / 2);
    // A separate closed entrance below the upper tenants, with a
    // transom and a wall between the stair and the shop.
    const mid = u - dir * 0.18;
    pier(t, u + dir * (w / 2 - 0.18), 0.36, brick, depth);
    stone(wood, mid, w - 0.36, 0, shopHeight, 0.16, depth);
    metal(0x25272a, mid, w - 0.36, 2.52, shopHeight, 0.018, 0.16);
    pane(mid, w - 0.36, 0.11, 2.52);
    metal(0x986b48, mid, w - 0.57, 0.19, 0.74, 0.08, 0.15);
    metal(0x282628, mid, w - 0.57, 0.84, 2.33, 0.08, 0.15);
    metal(0xbfa47b, mid + dir * 0.43, 0.045, 1, 1.42, 0, 0.08);
    light(0xb6a27d, mid, w - 0.67, 2.69, 2.98, 0, 0.018);
  }
  labels.add(at, shop);
  displays.add((u, y, z) => at(u, y, z - depth), shop);
  stone(wood, offset, span, head, shopHeight, 0, depth - 0.01);
  stone(0x544738, offset, span, 0, 0.04, 0, depth - 0.01);
  const opening = 1.38;
  const entrance = offset + door;
  doors(entrance, opening, 2, 0.79);
  pane(entrance, opening, 2.59, head);
  for (const sign of [-1, 1]) {
    const w = (span - opening) / 2 - sign * door;
    const u = entrance + (sign * (opening + w)) / 2;
    metal(wood, entrance + (sign * opening) / 2, 0.117, 0.04, head, 0, 0.92);
    if (w < 0.65) {
      stone(wood, u, w, 0.04, head, 0, depth - 0.01);
      continue;
    }
    pane(u, w, sill, head);
    stone(wood, u, w, 0.04, sill, 0, depth - 0.01);
    metal(0xbe9c71, u, w, sill, sill + 0.048, 0, 0.28);
    metal(wood, u, w, 2.38, 2.48, 0, 0.12);
    const n = Math.ceil(w / (cafe ? 1.42 : 1.89));
    for (let j = 1; j < n; j++) metal(wood, u + w * (j / n - 0.5), 0.078, sill, head, 0, 0.112);
    // A counter at the foot of the windows, with a turned end at
    // the corner. The opposing street's wall is left untouched.
    stone(0x76533c, u, w - 0.22, sill, sill + 0.25, 0.43, 1.05);
    if (!stair)
      stone(0x76533c, u + sign * (w / 2 - 0.22), 0.29, sill, sill + 0.25, 1.05, depth - 0.02);
    light(0xefd3a4, u, w - 0.26, head - 0.17, head - 0.105, 0.55, 0.67);
  }
}

export function archFronts(
  b: BlockDesign,
  bays: readonly ArchBay[],
  rooms: MarketRooms,
  at: Front,
  labels: Awnings,
  displays: DisplayWindows,
) {
  const t = joinery(rooms, at);
  for (const bay of bays) {
    if (bay.kind === 'store') storefront(t, b, bay, at, labels, displays);
    else publicBay(t, b, bay);
  }
}
