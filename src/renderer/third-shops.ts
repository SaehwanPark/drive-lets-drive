import * as T from 'three';
import { SeededRng } from '../shared/math';
import { plinth, shopHeight, type BlockDesign, type Shop } from './block-design';
import { section } from './market-east';
import { MeshBatch, type Disposable } from './mesh-batch';
import { stores } from './retail-atlas';
import type { Front } from './shop-glass';

// The only two east-facing street walls between Walnut and Chestnut.
// X runs out of the window, local positive offsets run north (-Z).
export function onThird(b: BlockDesign, side: number) {
  return side === 1 && (b.id === 'b_7_5_1_0' || b.id === 'b_7_5_1_1');
}

function doorway(shop: Shop) {
  const { profile, sign } = shop;
  const counter = stores[sign]![2];
  const cafe = counter === 'coffee' || counter === 'lunch';
  const half = shop.width > 7 ? 0.72 : 0.59;
  const recess = profile === 'arcade' ? 0.85 : cafe ? 0.62 : 0.38;
  const sill = cafe ? 0.64 : counter === 'books' ? 0.31 : 0.49;
  return { half, recess, sill, counter, cafe };
}

// Each shop keeps its own original illuminated display at the back.
// The front panes sit exactly on the collision line. The only inset
// in that line is a pedestrian doorway narrower than the vehicle.
export class ThirdShops {
  private readonly frame = new MeshBatch();
  private readonly panes = new MeshBatch();

  add(at: Front, shop: Shop, press: boolean): Front {
    const { offset, width, door, sign } = shop;
    const { half, recess, sill, counter, cafe } = doorway(shop);
    const rng = new SeededRng(1831 + sign * 73 + Math.round(offset * 10));
    const back = recess + (press ? 1.15 : 0.85);
    const paint = new T.Color(stores[sign]![1]).multiplyScalar(0.68).getHex();
    const wood = press ? 0x414640 : paint;
    const stone = press ? 0xb6a991 : sign % 2 ? 0xae7858 : 0x94735d;
    const brass = 0xbb9759;
    const head = shop.awning ? 2.69 : 2.97;
    const foot = plinth.height;
    const point = (u: number, h: number, d: number) => at(offset + u, h, d);
    const bar = (
      color: number,
      x: number,
      y: number,
      z: number,
      w: number,
      h: number,
      d: number,
    ) => {
      this.frame.box(color, [d, h, w], point(x, y, z));
    };
    const pane = (a: number, b: number, y: number, top: number, d: number) => {
      this.panes.quad(0xabc4d0, point(a, y, d), point(b, y, d), point(b, top, d), point(a, top, d));
    };

    // Continuous soffit, stone threshold and darker interior floor.
    bar(wood, 0, (shopHeight + head) / 2, -back / 2, width, shopHeight - head, back);
    bar(0x665242, 0, foot, -back / 2, width, 0.026, back);
    bar(0xb2a28b, door, 0.061, -recess / 2, half * 2 + 0.14, 0.087, recess);
    bar(0x534333, door, 0.11, -recess + 0.04, half * 2, 0.023, 0.08);
    bar(wood, door, 0.265, -recess, half * 2, 0.34, 0.07);
    bar(brass, door, 0.388, -recess + 0.04, half * 1.88, 0.038, 0.015);
    bar(wood, door, 2.27, -recess, half * 2, 0.095, 0.089);
    pane(door - half, door + half, 0.42, head, -recess);
    bar(brass, door + half - 0.145, 1.13, -recess + 0.067, 0.041, 0.47, 0.048);
    for (const y of [0.93, 1.33])
      bar(brass, door + half - 0.145, y, -recess + 0.035, 0.047, 0.053, 0.083);

    for (const side of [-1, 1]) {
      const stile = door + side * half;
      const pier = width / 2 - 0.17;
      const span = pier - side * stile;
      const mid = stile + (side * span) / 2;
      // Party wall and flush stone pilaster with a dressed base.
      bar(stone, side * (pier + 0.085), head / 2, -back / 2, 0.17, head, back);
      bar(0x554e46, side * (pier + 0.085), 0.185, -0.092, 0.19, 0.36, 0.199);
      for (let y = 0.43; y < head; y += 0.47)
        bar(0x604f44, side * (pier + 0.085), y, -0.005, 0.17, 0.02, 0.017);
      bar(wood, stile, head / 2, -recess / 2, 0.096, head, recess);
      bar(0x392d26, stile, head / 2, -recess, 0.137, head, 0.112);
      bar(brass, stile, head / 2, -0.009, 0.033, head, 0.023);
      // A narrow remainder beside an offset door is solid, not glass.
      if (span < 0.42) {
        bar(wood, mid, head / 2, -0.074, span, head, 0.148);
        continue;
      }
      pane(mid - span / 2, mid + span / 2, sill, head, 0);
      bar(wood, mid, sill / 2, -0.101, span, sill, 0.202);
      bar(0x312e2a, mid, 0.115, -0.095, span, 0.15, 0.202);
      bar(stone, mid, sill, -0.083, span, 0.061, 0.188);
      bar(wood, mid, 2.28, -0.046, span, 0.082, 0.102);
      const lights = Math.max(1, Math.round(span / (press ? 1.19 : 1.71)));
      for (let i = 0; i <= lights; i++) {
        const u = mid + span * (i / lights - 0.5);
        bar(wood, u, (sill + head) / 2, -0.031, 0.072, head - sill, 0.071);
        bar(brass, u, head - 0.17, -0.015, 0.081, 0.071, 0.053);
      }
      // The display rests on the return behind the painted kick plate.
      // Leave the glass above it clear to see past the merchandise.
      const shelf = sill + 0.17;
      bar(wood, mid, shelf / 2, -0.384, span - 0.12, shelf, 0.4);
      bar(0x835234, mid, shelf, -0.34, span - 0.07, 0.082, 0.52);
      if (cafe) {
        for (let i = 0; i < lights; i++) {
          const u = mid + span * ((i + 0.5) / lights - 0.5);
          bar(0x362a22, u, (head + 2) / 2, -0.64, 0.018, head - 2, 0.018);
          this.frame.add(
            new T.CylinderGeometry(0.057, 0.178, 0.16, 12).translate(...point(u, 1.96, -0.64)),
            0xab663a,
          );
          bar(0xffdc98, u, 1.88, -0.64, 0.21, 0.027, 0.21);
          if (i % 2 === sign % 2 || lights === 1) continue;
          const pot = 0.078 + rng.next() * 0.027;
          this.frame.add(
            new T.CylinderGeometry(pot, pot * 0.82, 0.18, 10).translate(
              ...point(u, shelf + 0.13, -0.29),
            ),
            0xe1c69b,
          );
        }
        if (span > 1.38 && side * door <= 0) {
          const menu = mid + (lights % 2 && lights > 1 ? span / (2 * lights) : 0);
          bar(0xbd9361, menu, shelf + 0.37, -0.27, 0.49, 0.67, 0.061);
          bar(0x283935, menu, shelf + 0.37, -0.231, 0.427, 0.59, 0.021);
          for (let i = 0; i < 6; i++)
            bar(
              0xddd2b4,
              menu,
              shelf + 0.57 - 0.066 * i,
              -0.218,
              rng.range(0.16, 0.35),
              i ? 0.012 : 0.034,
              0.009,
            );
        }
      } else {
        for (let i = 0; i < lights; i++) {
          const u = mid + span * ((i + 0.5) / lights - 0.5);
          if (counter === 'books' || counter === 'market') {
            const ink = [0x77553a, 0x43645d, 0xb38448, 0x73403a, 0xb09c75];
            for (let j = 0; j < 6; j++) {
              const h = rng.range(0.21, 0.37);
              bar(
                ink[(i + j) % ink.length]!,
                u + (j - 2.5) * 0.069,
                shelf + 0.04 + h / 2,
                -0.31,
                0.064,
                h,
                0.236,
              );
            }
            continue;
          }
          const h = rng.range(0.49, 0.89);
          bar(0x483b31, u, shelf + h / 2 + 0.04, -0.33, 0.36, h, 0.11);
          bar(i % 2 ? 0xb27649 : 0xc1ac80, u, shelf + h / 2 + 0.04, -0.27, 0.302, h - 0.06, 0.023);
          bar(paint, u, shelf + h * 0.59, -0.251, 0.25, h * 0.52, 0.019);
        }
      }
    }
    return (x, y, z) => at(x, y, z - back);
  }

  install(group: T.Group, owned: Disposable[]) {
    if (!this.frame.vertexCount) return;
    const shell = new T.Mesh(
      this.frame.build(),
      new T.MeshStandardMaterial({ vertexColors: true, roughness: 0.69 }),
    );
    const glass = new T.Mesh(
      this.panes.build(),
      new T.MeshStandardMaterial({
        vertexColors: true,
        transparent: true,
        depthWrite: false,
        roughness: 0.19,
        opacity: 0.19,
      }),
    );
    shell.castShadow = shell.receiveShadow = glass.receiveShadow = true;
    group.add(shell, glass);
    owned.push(shell.geometry, shell.material, glass.geometry, glass.material);
  }
}

// Follow the narrow, ordinary and paired windows in the historic wall
// shader. The arch curves up from the joints between its two reveals.
export function thirdReveals(b: BlockDesign, at: Front, trim: MeshBatch) {
  const { pitch, level, axis, rise, columns, floors } = section(b, 1);
  const iron = b.old?.kind === 'press';
  // The print works reads as a cast-iron structure supporting three-bay
  // groups. The adjoining merchants keep their masonry and narrower
  // independent window bays. Break the warehouse-like rhythmic equality.
  if (iron) {
    for (let i = 0; i <= columns; i += 3) {
      const x = axis(i);
      const width = pitch * 0.12;
      const height = level(floors) - level(0) - 0.56;
      trim.box(0x444b45, [0.18, height, width], at(x, level(0) + 0.22 + height / 2, 0.09));
      trim.box(0x98917b, [0.24, 0.23, width + 0.16], at(x, level(0) + 0.26, 0.12));
      trim.box(0x7d7c6d, [0.24, 0.29, width + 0.13], at(x, level(floors) - 0.5, 0.12));
    }
    for (let j = 1; j < floors; j++) {
      trim.box(0x414b49, [0.12, 0.15, pitch * columns - 0.1], at(0, level(j), 0.06));
      trim.box(0x8b846e, [0.19, 0.05, pitch * columns - 0.1], at(0, level(j) + 0.08, 0.09));
    }
  }
  for (let i = 0; i < columns; i++) {
    const pattern = Math.floor(i / 2) % 3;
    const w = pitch * ([0.248, 0.287, 0.348] as const)[pattern]!;
    const h = rise * (pattern === 0 ? 0.36 : 0.316);
    const x = axis(i + 0.5);
    for (let j = 0; j < floors; j++) {
      const centre = level(j + 0.501);
      const spring = centre + h * 0.686;
      if (!iron) {
        // A masonry sill and the shadow below it make the upper storeys
        // readable independently of glass/specular reflections.
        trim.box(0x9e735c, [0.17, 0.105, 2 * w + 0.26], at(x, centre - h - 0.046, 0.085));
        trim.box(0x593a2d, [0.1, 0.045, 2 * w + 0.19], at(x, centre - h - 0.12, 0.051));
      }
      for (const s of [-1, 1]) {
        const edge = x + s * (w + 0.07);
        trim.box(
          iron ? 0x434441 : 0x6e392d,
          [0.125, spring - centre + h, 0.119],
          at(edge, (spring + centre - h) / 2, 0.054),
        );
        trim.box(
          iron ? 0x8b856e : 0xb47758,
          [0.132, spring - centre + h, 0.037],
          at(edge + s * 0.045, (spring + centre - h) / 2, 0.068),
        );
      }
      const arc = (t: number, dy: number, d: number) =>
        at(x + (w + 0.125) * t, centre + h * (1 - 0.314 * t * t) + dy, d);
      for (let k = 0; k < 9; k++) {
        const a = (2 * k) / 9 - 1,
          c = a + 0.214;
        const shade = iron ? 0x5c655d : k === 4 ? 0xd5b78b : k % 2 ? 0x9d5e40 : 0x844733;
        trim.quad(
          shade,
          arc(a, 0, 0.124),
          arc(c, 0, 0.124),
          arc(c, 0.145, 0.124),
          arc(a, 0.145, 0.124),
        );
        trim.quad(0x58382e, arc(a, 0, 0), arc(c, 0, 0), arc(c, 0, 0.124), arc(a, 0, 0.124));
      }
    }
  }
}
