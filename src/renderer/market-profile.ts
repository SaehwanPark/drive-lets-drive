// Compression puts the tower and terminal in adjacent 67 m plots.
// These profiles change the elevations only. They cannot move a wall.
import type { BuildingBlockDef } from '../shared/road-graph';

const profiles = {
  bank: [0x525a63, 0x232b36, 2.57, 2, false, true],
  terminal: [0xaf684f, 0xd8976e, 3.48, 0, true, false],
  exhibition: [0xa1a394, 0x526774, 3.96, 2, false, true],
  exchange: [0xad9f8b, 0x725942, 3.08, 1, false, false],
  garment: [0x915649, 0x4a3931, 2.85, 1, true, false],
  cafe: [0xa56951, 0x61352c, 2.64, 0, true, false],
  theatre: [0x636770, 0x434347, 3.69, 2, false, true],
  ledger: [0xc2b9a3, 0x8b7b66, 3.11, 1, false, false],
} as const;

export type EastFront = keyof typeof profiles;
const addresses: Readonly<Partial<Record<string, EastFront>>> = {
  // Market Street, north and south of the westbound drive.
  b_4_4_1_0: 'bank',
  b_4_3_1_1: 'terminal',
  b_5_4_0_0: 'exchange',
  b_5_3_0_1: 'theatre',
  b_5_4_1_0: 'ledger',
  b_5_3_1_1: 'garment',
  // Arch Street, its side returns on Broad and Eighth and the gate.
  b_3_3_1_0: 'ledger',
  b_4_3_0_0: 'exchange',
  b_4_2_0_1: 'ledger',
  b_4_2_1_1: 'exhibition',
  b_4_3_1_0: 'theatre',
  b_5_3_0_0: 'garment',
  b_5_2_0_1: 'exchange',
  b_5_2_1_1: 'cafe',
  b_5_3_1_0: 'garment',
  b_6_2_0_1: 'garment',
  b_6_3_0_0: 'cafe',
  b_6_3_0_1: 'ledger',
};

export function marketProfile(b: BuildingBlockDef) {
  const east = addresses[b.id];
  if (!east) return;
  const [colorHex, trimColorHex, spacing, frame, brick, curtain] = profiles[east];
  return { east, colorHex, trimColorHex, spacing, frame, brick, curtain };
}

export function terminalArc(floor: number) {
  // Zero-based rows above the shops. Leave one short square-window
  // row above the arcade and another beneath the top cornice.
  return floor === 0 || (floor >= 2 && floor <= 10);
}
