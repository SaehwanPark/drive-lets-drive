import { shopBays, shopHeight, type BlockDesign, type Shop } from './block-design';
import { section } from './market-east';
import { stores } from './retail-atlas';
import type { MarketRooms } from './market-rooms';
import type { MeshBatch } from './mesh-batch';
import type { Awnings } from './shop-awning';
import type { DisplayWindows, Front } from './shop-glass';

// North-facing brick row immediately west of the gate. Local positive X runs west.
export function onArchSouth(b: BlockDesign, side: number) {
  return b.id === 'b_5_3_0_0' && b.east === 'garment' && side === 2;
}
type Bay = { x: number; width: number; shop: Shop; stair: number };

export function archShops(b: BlockDesign, side: number) {
  if (!onArchSouth(b, side)) return;
  const { columns, pitch, axis } = section(b, side);
  const stride = 4; // Garment parapets in marketEast span four upper windows.
  const shops = shopBays(b, side, stores.length);
  const bays: Bay[] = [];
  const groups = Math.ceil(columns / stride);
  for (let start = 0; start < columns; start += stride) {
    const count = Math.min(stride, columns - start);
    const x = axis(start + count / 2),
      width = count * pitch;
    const index = start / stride;
    const corner = start === 0 || start + count === columns;
    // Keep a separate stair door to the upper floors on wide plots.
    // Give the end shop the corner glass and put its entrance inboard.
    const stair = !corner ? (index % 2 ? 2.15 : -1.9) : 0;
    const opening = width - Math.abs(stair) - (corner ? 1.06 : 1.42);
    const tenant = shops[Math.min(shops.length - 1, Math.ceil((index * shops.length) / groups))]!;
    const offset = x + stair / 2;
    const door = (start === 0 || stair > 0 ? 1 : -1) * (opening / 2 - 1.18);
    bays.push({
      x,
      width,
      stair,
      shop: { ...tenant, width: opening, offset, door },
    });
  }
  return bays;
}

// Positive depth runs inward from the existing collision plane.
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
  function doors(x: number, w: number) {
    const count = 2,
      depth = 0.79;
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

function storefront(t: Tools, bay: Bay, at: Front, labels: Awnings, displays: DisplayWindows) {
  const { stone, metal, pane, light, doors } = t;
  const { shop, stair, x, width } = bay;
  const { offset, door, width: span } = shop;
  const brick = 0x824539;
  const wood = 0x42302b;
  const side = (width - span - Math.abs(stair)) / 2;
  const depth = 1.83;
  const head = shop.awning ? 2.78 : 3.09;
  const sill = 0.49;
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
  doors(entrance, opening);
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
    const n = Math.ceil(w / 1.89);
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
  bays: readonly Bay[],
  rooms: MarketRooms,
  at: Front,
  labels: Awnings,
  displays: DisplayWindows,
) {
  const t = joinery(rooms, at);
  for (const bay of bays) storefront(t, bay, at, labels, displays);
}
