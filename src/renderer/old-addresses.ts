// The compressed plan has lots only west of Third Street. Face
// their existing walls toward the drive, without filling in a new block.
import type { BuildingBlockDef } from '../shared/road-graph';

const designs = {
  press: [0x985a49, 0x484f49, 2.55, 0],
  bank: [0x935441, 0xc9b595, (34 * 0.3048) / 5, 1],
  merchant: [0xa75544, 0xf0d9b2, 2.74, 0],
  plaster: [0xcca178, 0xcebb97, 2.83, 1],
} as const;
export type OldAddress = { kind: keyof typeof designs; faces: readonly number[] };
const fronts: Readonly<Partial<Record<string, OldAddress>>> = {
  // South side, west side, north side and east side are 0,3,2,1, respectively.
  b_6_3_1_1: { kind: 'press', faces: [0, 1] },
  b_7_3_0_1: { kind: 'plaster', faces: [0, 3] },
  b_7_3_1_1: { kind: 'merchant', faces: [0, 1] },
  b_7_4_0_0: { kind: 'press', faces: [3, 2] },
  b_7_4_0_1: { kind: 'merchant', faces: [3, 0] },
  b_7_5_0_0: { kind: 'plaster', faces: [3, 2] },
  b_7_5_0_1: { kind: 'press', faces: [3, 0] },
  b_6_5_1_1: { kind: 'merchant', faces: [1, 0] },
  b_7_6_0_0: { kind: 'merchant', faces: [2] },
  b_7_6_1_0: { kind: 'plaster', faces: [2, 1] },
  b_7_5_1_1: { kind: 'merchant', faces: [0, 1] },
  b_7_5_1_0: { kind: 'press', faces: [1, 2] },
  b_7_4_1_1: { kind: 'bank', faces: [1] },
  b_7_4_1_0: { kind: 'plaster', faces: [1, 2] },
};

export function oldAddress(b: BuildingBlockDef) {
  const old = fronts[b.id];
  if (!old) return;
  const [colorHex, trimColorHex, spacing, frame] = designs[old.kind];
  return {
    old,
    colorHex,
    trimColorHex,
    spacing,
    frame,
    brick: old.kind !== 'plaster',
    curtain: false,
  };
}

// Four upper floors on the same grid as the adjoining cast iron storefront.
export const bankFront = { start: 8, stop: 13, floors: 4 };
