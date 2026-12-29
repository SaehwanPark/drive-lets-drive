import { oldAddress, type OldAddress, bankFront } from './old-addresses';
import { marketProfile, type EastFront } from './market-profile';
import { SeededRng } from '../shared/math';
import {
  findNearestEdge,
  type BuildingBlockDef,
  type DistrictTag,
  type RoadGraph,
} from '../shared/road-graph';
import { Color } from 'three';

export const plinth = { depth: 2.8, height: 0.018 };

export interface BlockDesign extends BuildingBlockDef {
  readonly district: DistrictTag;
  readonly east?: EastFront;
  readonly old?: OldAddress;
  readonly seed: number;
  readonly brick: boolean;
  readonly curtain: boolean;
  readonly spacing: number;
  readonly frame: number;
}

// Shared by the visible elevation, the reflection model and the projecting stonework.
export const frontagePalette = {
  brownstone: {
    field: 0x8e5548,
    edge: 0xb88568,
    trim: 0xe1c6a2,
    shadow: 0x4e3736,
    spacing: 2.91,
    stride: 3,
    frame: 0,
  },
  granite: {
    field: 0xa6a7a3,
    edge: 0xb8b6aa,
    trim: 0xe1d9c4,
    shadow: 0x465160,
    spacing: 3.23,
    stride: 2,
    frame: 1,
  },
  arcade: {
    field: 0xb4a18a,
    edge: 0xd0bda0,
    trim: 0xf1e0be,
    shadow: 0x655247,
    spacing: 3.86,
    stride: 3,
    frame: 1,
  },
  bronze: {
    field: 0x565c60,
    edge: 0x785b43,
    trim: 0xc9a67e,
    shadow: 0x302e33,
    spacing: 2.78,
    stride: 4,
    frame: 2,
  },
} as const;

// Keep shop edges on the ground-floor window grid. Assign districts at build
// time, since the city pack labels road segments but not individual buildings.
export function designBlocks(graph: RoadGraph): BlockDesign[] {
  const tint = new Color();
  return graph.buildings.map((b, i) => {
    const near = findNearestEdge(graph, b.centerX, b.centerZ);
    const district = graph.edges[near.edgeIndex]?.district ?? 'center_city';
    const seed = 391 * (i + 1);
    if (b.frontage) {
      const { field, edge, spacing, frame } = frontagePalette[b.frontage];
      return {
        ...b,
        district,
        seed,
        colorHex: field,
        trimColorHex: edge,
        brick: b.frontage === 'brownstone',
        curtain: b.frontage === 'bronze',
        spacing,
        frame,
      };
    }
    const special = marketProfile(b) ?? oldAddress(b);
    if (special) return { ...b, district, seed, ...special };
    tint.setHex(b.colorHex);
    const brick = tint.r > tint.b * 1.42;
    const curtain = !brick && b.heightM > 42 && i % 3 === 0;
    const rng = new SeededRng(seed);
    const base = curtain ? 2.42 : district === 'old_city' ? 2.66 : brick ? 2.85 : 3.48;
    const frame = district === 'old_city' ? 0 : district === 'parkway' ? 1 : 2;
    return {
      ...b,
      district,
      brick,
      curtain,
      seed,
      spacing: base * rng.range(0.94, 1.09),
      frame: rng.next() < 0.56 ? frame : (frame + (i % 2) + 1) % 3,
    };
  });
}

// One room layout feeds both the facade mesh and its image in the car.
export function elevation(b: BlockDesign, i: number, retail: boolean) {
  // Retain the brick / stone family and variation from the city pack.
  const tint = new Color(b.colorHex);
  const { brick, curtain } = b;
  if (!b.frontage && !b.east && !b.old)
    tint.lerp(
      new Color(brick ? 0xc98862 : curtain ? 0x435d78 : 0xbfb6a1),
      brick ? 0.14 : curtain ? 0.35 : 0.38 + (i % 4) * 0.067,
    );
  const historic = b.old ? b.brick : !b.east && b.district === 'old_city' && b.heightM < 43;
  const lightStone =
    b.district === 'parkway' || b.frontage === 'arcade' || b.frontage === 'granite';
  if (historic && !b.old) tint.lerp(new Color(0xa04a33), 0.47);
  if (b.district === 'parkway') tint.lerp(new Color(0xc9bca5), 0.63);
  const bottom = retail ? shopHeight : 0;
  const floors = storeys(b, bottom);
  return { tint, historic, lightStone, bottom, floors };
}
export function storeys(b: BlockDesign, bottom: number) {
  if (b.east === 'terminal') return 12;
  if (b.old?.kind === 'bank') return bankFront.floors + Number(!bottom);
  if (b.old?.kind === 'press') return b.heightM >= 19 ? 4 : 3;
  if (b.old) return b.heightM >= 17 ? 3 : 2;
  const pitch = b.frontage === 'arcade' ? 4.39 : b.brick ? 3.39 : 3.89;
  return Math.max(2, Math.round((b.heightM - bottom) / pitch));
}
export function windowCount(b: BlockDesign, length: number) {
  if (b.east === 'terminal') return Math.max(2, Math.round(length / (2 * b.spacing)) * 2);
  return Math.max(1, Math.round(length / b.spacing));
}

// The storefront is solid up to the outer glass plane. Only the canopy
// and high fascia may cross it. Profiles describe shape, independently of paint.
export const shopHeight = 4.32;
export const styles = ['canvas', 'barrel', 'marquee', 'transom', 'arcade', 'framed'] as const;
export type Profile = (typeof styles)[number];

const preferredStyle: Record<DistrictTag, readonly [number, number]> = {
  old_city: [1, 0],
  center_city: [0, 2],
  highway: [2, 2],
  parkway: [2, 1],
};

function profileFor(b: BlockDesign, side: number, index: number, shade: boolean, last?: Shop) {
  const rng = new SeededRng(b.seed * 181 + side * 3049 + index * 3323);
  const preferred = preferredStyle[b.district][shade ? 1 : 0];
  const start = shade ? 0 : 3;
  let k = rng.next() < 0.58 ? preferred : (preferred + (rng.next() < 0.5 ? 1 : 2)) % 3;
  if (styles[start + k] === last?.profile) k = (k + (rng.next() < 0.5 ? 1 : 2)) % 3;
  return styles[start + k]!;
}

export interface Shop {
  readonly profile: Profile;
  readonly offset: number;
  readonly width: number;
  readonly awning: boolean;
  readonly door: number;
  readonly sign: number;
}

export function shopBays(b: BlockDesign, side: number, signCount: number) {
  const half = side % 2 === 0 ? b.halfWidthX : b.halfLengthZ;
  const length = 2 * half;
  const columns = windowCount(b, length);
  const step = length / columns;
  const rng = new SeededRng(b.seed + side * 89);
  const shops: Shop[] = [];
  const compact = !!b.old || b.district === 'old_city';
  const shade = compact ? 0.72 : b.district === 'parkway' ? 0.38 : 0.54;
  const min = Math.max(2, Math.ceil(4.9 / step));
  for (let start = 0; start < columns;) {
    const remaining = columns - start;
    const slots = min + Math.floor(rng.next() * (compact ? 2 : 3));
    let count = remaining - slots < min ? remaining : slots;
    if (b.old?.kind === 'bank' && b.old.faces.includes(side)) {
      if (start < bankFront.start) count = 4;
      else if (start === bankFront.start) count = bankFront.stop - bankFront.start;
    }
    const prev = shops.at(-1);
    const repeat = prev && shops.at(-2)?.awning === prev.awning;
    const bank = b.old?.kind === 'bank' && b.old.faces.includes(side) && start === bankFront.start;
    const awning = !bank && (repeat ? !prev.awning : rng.next() < shade);
    const sign = Math.floor(rng.next() * signCount);
    const door = count <= 2 ? 0 : (Math.floor(rng.next() * 3) - 1) * (count - 1) * 0.5 * step;
    shops.push({
      profile: bank ? 'arcade' : profileFor(b, side, shops.length, awning, prev),
      width: count * step,
      offset: (start + count / 2) * step - half,
      sign: sign === prev?.sign ? (sign + 1) % signCount : sign,
      door: bank ? 0 : door,
      awning,
    });
    start += count;
  }
  return shops;
}
