import * as T from 'three';
import { MeshStandardNodeMaterial } from 'three/webgpu';
import { attribute } from 'three/tsl';
import { plinth, shopHeight, type BlockDesign } from './block-design';
import { section } from './market-east';
import { MeshBatch, type Disposable } from './mesh-batch';
import type { Awnings } from './shop-awning';
import type { DisplayWindows, Front, Night } from './shop-glass';

export function marketFace(b: BlockDesign, side: number) {
  return (b.east === 'bank' && side === 2) || (b.east === 'terminal' && side === 0);
}

// Both Market Street walls run east-west. The closed outer doors and
// glazing stay on the original wall. All room depth is behind that line.
export class MarketRooms {
  readonly stone = new MeshBatch();
  readonly metal = new MeshBatch();
  readonly glass = new MeshBatch();
  readonly glow = new MeshBatch();

  add(b: BlockDesign, side: number, at: Front, labels: Awnings, displays: DisplayWindows) {
    const { columns, axis, pitch, width } = section(b, side);
    const lobby = b.east === 'bank';
    const back = lobby ? 5.6 : 2.45;
    const foot = plinth.height;
    const box = (
      batch: MeshBatch,
      color: number,
      x: number,
      y: number,
      z: number,
      w: number,
      h: number,
      d: number,
    ) => batch.box(color, [w, h, d], at(x, y, z));
    const { stone, metal, glass, glow } = this;
    const bronze = lobby ? 0xb7a17b : 0x89623b;
    const base = lobby ? 0x202931 : 0x572c24;
    const pane = (x: number, w: number, h: number, d: number) =>
      glass.quad(
        0x7398ac,
        at(x - w / 2, foot, d),
        at(x + w / 2, foot, d),
        at(x + w / 2, h, d),
        at(x - w / 2, h, d),
      );
    // Flat mats, cut paving and the shadow below the lintel are confined
    // to the existing apron. The outermost strip meets the sidewalk.
    const paving = (x: number, w: number, inner: number, outer: number, tint: number) => {
      const y = foot + 0.009;
      stone.quad(
        tint,
        at(x - w / 2, y, outer),
        at(x + w / 2, y, outer),
        at(x + w / 2, y, inner),
        at(x - w / 2, y, inner),
      );
    };
    const entry = (x: number, w: number, recess: number) => {
      // Shade the recessed edges of the existing paving beside the doors.
      for (const side of [-1, 1]) {
        const u = x + side * (w / 2 + 0.54);
        paving(u, 1.07, 0, 0.34, 0x302d2c);
        paving(u, 1.07, 0.34, 0.83, lobby ? 0x595957 : 0x655047);
      }
      paving(x, w, 0, 0.24, 0x29282a);
      paving(x, w, 0.24, 0.37, bronze);
      paving(x, w, 0.37, 1.39, lobby ? 0x43505a : 0x574239);
      paving(x, w, 1.39, 1.53, lobby ? 0xc4bdb2 : 0xc69d76);
      paving(x, w, 1.53, 2.42, lobby ? 0x938f89 : 0x997460);
      for (const z of [0, -recess]) {
        pane(x, w, 3.24, z - 0.014);
        for (const u of lobby ? [-0.5, -0.2, 0, 0.2, 0.5] : [-0.5, 0, 0.5])
          box(metal, bronze, x + u * w, 1.62, z - 0.048, 0.084, 3.24, 0.096);
        box(metal, bronze, x, 2.73, z - 0.05, w, 0.12, 0.1);
        box(metal, base, x, 0.13, z - 0.055, w, 0.26, 0.11);
      }
      for (const s of [-1, 1]) {
        box(metal, bronze, x + s * 0.16, 1.23, -0.029, 0.056, 0.84, 0.058);
        box(stone, base, x + s * (w / 2 + 0.12), 1.7, -recess / 2, 0.24, 3.4, recess - 0.06);
      }
      box(glow, 0xffd8a0, x, 3.14, -recess / 2, w, 0.052, 0.37);
    };

    box(stone, base, 0, shopHeight / 2, -back, width, shopHeight, 0.12);
    box(stone, lobby ? 0x77716b : 0x524039, 0, foot, -back / 2, width, 0.012, back);
    box(stone, 0x302b29, 0, 4.1, -back / 2, width, 0.44, back);
    for (const s of [-1, 1])
      box(stone, base, s * (width / 2 - 0.07), 2.1, -back / 2, 0.14, 4.2, back);
    if (lobby) {
      // Continue the four-bay mullion rhythm of the two mezzanines.
      // A single vestibule opens visually into the wider lift hall.
      const door = axis(16);
      const span = pitch * 2;
      for (let i = 0; i < columns; i++) {
        if (i === 15 || i === 16) continue;
        const x = axis(i + 0.5);
        pane(x, pitch, 3.91, -0.014);
        box(metal, 0x747b7f, x, 2.92, -0.064, pitch, 0.063, 0.127);
        box(stone, base, x, 0.25, -0.19, pitch, 0.5, 0.38);
        if (i % 4 === 1 && i + 1 < columns) {
          box(stone, 0x69635a, x, 1.93, -3.62, 0.86, 3.86, 0.9);
          box(glow, 0xecd8b6, x, 3.73, -2.49, 3.88, 0.1, 0.37);
        }
      }
      for (let i = 1; i < columns; i++) {
        if (i === 16) continue;
        const heavy = i % 4 === 0;
        box(
          heavy ? stone : metal,
          heavy ? 0x363e43 : 0x9fa59f,
          axis(i),
          2,
          -0.26,
          heavy ? 0.68 : 0.079,
          4,
          0.52,
        );
        if (heavy) box(metal, bronze, axis(i) + 0.27, 2, -0.02, 0.05, 4, 0.04);
      }
      for (const i of [2, 6, 10, 14, 18, 22, 24]) {
        const x = axis(i);
        box(glow, i < 12 ? 0x73654c : 0xe6b77a, x, 1.88, -5.48, 3.8, 3.68, 0.08);
        box(metal, 0x424446, x, 1.3, -5.38, 2.37, 2.6, 0.12);
        box(metal, 0x15191e, x, 1.3, -5.3, 0.063, 2.6, 0.05);
      }
      box(stone, 0x483d33, door - 6, 0.55, -2.6, 6.8, 1.1, 1.1);
      box(glow, 0xc59859, door - 6, 1.04, -2.02, 6.8, 0.065, 0.08);
      entry(door, span, 2.1);
      box(metal, 0x292e33, door, 3.68, -0.9, span + 2.6, 0.88, 1.72);
      for (const y of [3.31, 3.97]) box(glow, 0xf4d8a3, door, y, -0.036, span + 2.6, 0.063, 0.072);
      for (const s of [-1, 1]) {
        const x = door + s * (span / 2 + 0.58);
        box(stone, 0x181e25, x, 1.68, -0.56, 1.1, 3.36, 1.08);
        box(glow, 0xffdc9a, x, 1.82, -0.021, 0.17, 2.36, 0.042);
      }
      return;
    }
    // One shop beneath each pair of arches. A recessed bakery and a
    // bookseller retain display lighting after the other stalls close.
    for (let i = 0; i < columns; i += 2) {
      const x = axis(i + 1),
        w = 2 * pitch - 0.72;
      const display = i === 2 || i === 8 || i === 14;
      const sign = i === 2 ? 9 : i === 8 ? 2 : 10;
      box(stone, 0x743a2c, x, 3.77, -0.48, 2 * pitch, 0.99, 0.96);
      box(metal, bronze, x, 3.22, -0.18, w, 0.12, 0.36);
      for (const s of [-1, 1]) {
        const pier = x + s * (pitch - 0.18);
        box(stone, 0x995037, pier, 2.08, -0.53, 0.36, 4.16, 1.01);
        box(stone, 0xd6ad83, pier, 0.3, -0.55, 0.36, 0.6, 1.08);
        box(stone, 0xc39163, pier, 3.11, -0.45, 0.36, 0.27, 0.9);
      }
      if (display) {
        const shop = {
          width: w,
          offset: x,
          door: 0,
          sign,
          profile: 'transom',
          awning: false,
        } as const;
        labels.add(at, shop);
        displays.add((u, y, d) => at(u, y, d - 1.82), shop);
        entry(x, 1.68, 1.1);
        for (const s of [-1, 1]) {
          const span = (w - 1.68) / 2,
            mid = x + s * (0.84 + span / 2);
          pane(mid, span, 3.2, -0.014);
          box(stone, base, mid, 0.33, -0.48, span, 0.66, 0.92);
          box(metal, bronze, mid, 0.69, -0.5, span, 0.063, 1);
          box(metal, bronze, mid, 1.93, -0.06, 0.06, 2.44, 0.12);
          box(glow, 0xffcb86, mid, 2.89, -0.66, span * 0.83, 0.08, 0.32);
        }
      } else {
        const grille = i % 6 === 0 ? 0x444441 : 0x293234;
        pane(x, w, 3.2, -0.014);
        box(metal, grille, x, 1.24, -0.59, w, 2.48, 0.13);
        for (let k = 1; k < 15; k++) box(metal, 0x181e23, x, k * 0.16, -0.51, w, 0.031, 0.044);
        box(glow, i % 6 === 0 ? 0xa98254 : 0x524639, x, 2.78, -0.63, w, 0.56, 0.13);
        for (let k = -2; k <= 2; k++)
          box(metal, bronze, x + (k * w) / 6, 2.78, -0.1, 0.055, 0.72, 0.2);
        box(metal, base, x, 2.46, -0.27, w, 0.11, 0.54);
        paving(x, w, 0, 0.54, 0x403732);
      }
    }
  }

  install(group: T.Group, owned: Disposable[], night: Night) {
    if (!this.stone.vertexCount) return;
    const lamp = night
      ? new MeshStandardNodeMaterial({ vertexColors: true })
      : new T.MeshStandardMaterial({ vertexColors: true });
    if (night && lamp instanceof MeshStandardNodeMaterial)
      lamp.emissiveNode = attribute('color', 'vec3').mul(night.mul(1.22).add(0.08));
    for (const [batch, mat] of [
      [this.stone, new T.MeshStandardMaterial({ vertexColors: true, roughness: 0.65 })],
      [
        this.metal,
        new T.MeshStandardMaterial({ vertexColors: true, metalness: 0.54, roughness: 0.3 }),
      ],
      [
        this.glass,
        new T.MeshStandardMaterial({
          vertexColors: true,
          transparent: true,
          opacity: 0.18,
          depthWrite: false,
          roughness: 0.17,
        }),
      ],
      [this.glow, lamp],
    ] as const) {
      const mesh = new T.Mesh(batch.build(), mat);
      mesh.receiveShadow = true;
      mesh.castShadow = batch === this.stone || batch === this.metal;
      group.add(mesh);
      owned.push(mesh.geometry, mat);
    }
  }
}
