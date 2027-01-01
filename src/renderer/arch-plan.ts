import { shopBays, type BlockDesign, type Shop } from './block-design';
import { pierStride, section } from './market-east';
import { stores } from './retail-atlas';

// Only the faces on Arch itself. Keep the cross streets, including their
// perpendicular corner windows, and the dedicated Market rooms intact.
const faces: Readonly<Partial<Record<string, number>>> = {
  b_4_2_1_1: 0,
  b_4_3_1_0: 2,
  b_5_2_0_1: 0,
  b_5_3_0_0: 2,
  b_5_2_1_1: 0,
  b_5_3_1_0: 2,
};

export function onArch(
  b: BlockDesign,
  side: number,
): b is BlockDesign & { east: keyof typeof pierStride } {
  return faces[b.id] === side && b.east !== undefined && b.east in pierStride;
}

export type ArchBay = { x: number; width: number } & (
  | { kind: 'vestibule' | 'gallery' | 'return' | 'office' }
  | { kind: 'store'; shop: Shop; stair: number }
);

export function archPlan(b: BlockDesign, side: number) {
  if (!onArch(b, side)) return;
  const use = b.east;
  const { columns, pitch, axis } = section(b, side);
  const stride = pierStride[use];
  const shops = use === 'garment' || use === 'cafe' ? shopBays(b, side, stores.length) : [];
  const groups = Math.ceil(columns / stride);
  const bays: ArchBay[] = [];
  // Put the public doors one full span back from the intersection.
  // The far end can then accommodate a vitrine and a solid corner return.
  const entry = side === 0 ? Math.floor(columns / stride) - 2 : 1;
  for (let start = 0; start < columns; start += stride) {
    const count = Math.min(stride, columns - start);
    const x = axis(start + count / 2),
      width = count * pitch;
    const index = start / stride;
    const corner = start === 0 || start + count === columns;
    if (use === 'cafe' || use === 'garment') {
      // Keep a separate stair door to the upper floors on wide plots.
      // Give the end shop the corner glass and put its entrance inboard.
      const stair = !corner && width > 7 ? (index % 2 ? 2.15 : -1.9) : 0;
      const opening = width - Math.abs(stair) - (corner ? 1.06 : 1.42);
      const tenant = shops[Math.min(shops.length - 1, Math.ceil((index * shops.length) / groups))]!;
      const offset = x + stair / 2;
      const door = (start === 0 || stair > 0 ? 1 : -1) * (opening / 2 - 1.18);
      bays.push({
        kind: 'store',
        x,
        width,
        stair,
        shop: { ...tenant, width: opening, offset, door },
      });
    } else {
      const atCorner = side === 0 ? index > entry : index < entry;
      const kind =
        count < 2 ? 'return' : index === entry ? 'vestibule' : atCorner ? 'gallery' : 'office';
      bays.push({ kind, x, width });
    }
  }
  return bays;
}
