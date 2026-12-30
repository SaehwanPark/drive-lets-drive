import * as T from 'three';
import type { BuildingBlockDef } from '../shared/road-graph';
import { SeededRng } from '../shared/math';
import { MeshBatch, type Disposable, type Point } from './mesh-batch';
import { createCanvas } from './textures';

const bronze = 0x413d35,
  copper = 0x53726b,
  brass = 0xc19452,
  granite = 0x968878;

// Horizontal coordinates follow the elevation from left to right as seen
// from outside. All depths are measured IN from the fixed contact plane.
export function galleryGeometry(b: BuildingBlockDef) {
  const stone = new MeshBatch(),
    brick = new MeshBatch(),
    panes = new MeshBatch();
  const {
    centerX: x,
    centerZ: z,
    halfWidthX: w,
    halfLengthZ: l,
    colorHex: clay,
    trimColorHex: lime,
  } = b;
  const spring = 8.3;
  const cornice = b.heightM - 3;
  function elevation(dx: number, dz: number, bays: number) {
    const west = dz === 1;
    const length = 2 * (dx ? w : l);
    const radius = dx ? l : w;
    const pitch = length / bays;
    const point = (u: number, y: number, d: number): Point => [
      x + dx * u - dz * (radius - d),
      y,
      z + dz * u + dx * (radius - d),
    ];
    const block = (
      color: number,
      u: number,
      bottom: number,
      depth: number,
      span: number,
      high: number,
      thick: number,
      batch = stone,
    ) => {
      batch.box(
        color,
        dx ? [span, high, thick] : [thick, high, span],
        point(u, bottom + high / 2, depth + thick / 2),
      );
    };
    // Continuous cut-stone plinth and two shadow lines under the roof.
    block(granite, 0, 0, 0, length, 0.16, 0.48);
    block(lime, 0, 4.42, 0.015, length, 0.36, 0.68);
    block(bronze, 0, 4.78, 0.08, length, 0.13, 0.62);
    block(lime, 0, cornice - 0.68, 0.08, length, 0.32, 0.68);
    block(bronze, 0, cornice - 0.36, 0.13, length, 0.16, 0.59);
    block(copper, 0, cornice - 0.2, 0, length, 0.2, 0.8);

    for (let i = 0; i < bays; i++) {
      const u = (i + 0.5) * pitch - length / 2;
      const entry = west && (i === 3 || i === 6);
      const cafe = west && i >= 5;
      const end = !west && (i === 0 || i === bays - 1);
      const jamb = entry ? 0.65 : end ? 1.66 : 1.04;
      const clear = pitch - 2 * jamb;
      const sill = entry ? 0.16 : cafe ? 0.49 : 0.85;
      const bar = (
        color: number,
        du: number,
        y: number,
        depth: number,
        span: number,
        h: number,
        thick: number,
      ) => block(color, u + du, y, depth, span, h, thick);
      // Returns, dressed bases and horizontal joints on the public floor.
      for (const s of [-1, 1]) {
        const post = (s * (pitch - jamb)) / 2;
        bar(granite, post, 0.16, 0, jamb, 0.52, 0.9);
        bar(0x746957, post, 0.68, 0.04, jamb, 3.6, 0.77);
        for (let j = 0; j < 6; j++)
          bar(j % 3 === 1 ? 0xcbb89b : lime, post, 0.68 + j * 0.6, 0, jamb, 0.589, 0.9);
        bar(0xa2937a, post, 4.28, 0, jamb, 0.14, 0.9);
      }
      if (!entry) bar(0xc5b599, 0, 0.16, 0, clear, sill - 0.16, 0.66);
      // A flush glass skin closes the whole opening. The public rooms
      // beyond it have their own soffit, floor, lights and display backs.
      panes.quad(
        0x689098,
        point(u - clear / 2, sill, 0),
        point(u + clear / 2, sill, 0),
        point(u + clear / 2, 4.42, 0),
        point(u - clear / 2, 4.42, 0),
      );
      bar(cafe ? 0x52392d : 0x293b42, 0, 0.16, 2.18, clear, 4.26, 0.1);
      for (const s of [-1, 1])
        bar(0x473d34, s * (clear / 2 - 0.045), sill, 0, 0.09, 4.42 - sill, 2.2);
      bar(0x564637, 0, sill, 0, clear, 0.08, 2.2);
      bar(0x594936, 0, 4.26, 0, clear, 0.16, 2.2);
      const divisions = entry ? 6 : 4;
      for (let j = 1; j < divisions; j++)
        bar(bronze, (j / divisions - 0.5) * clear, sill, 0, 0.09, 4.42 - sill, 0.12);
      bar(bronze, 0, 3.21, 0, clear, 0.115, 0.17);
      for (const s of [-1, 1]) {
        bar(0xf0c37c, (s * clear) / 4, 4.185, 0.84, 1.15, 0.08, 0.36);
        if (entry) {
          bar(brass, s * 0.134, 1.02, 0, 0.052, 0.92, 0.055);
          bar(brass, (s * clear) / 6, 0.23, 0, 0.057, 2.95, 0.08);
        } else if (cafe) {
          bar(0xb0764c, (s * clear) / 4, 1.14, 0.75, 1.58, 0.11, 0.72);
          bar(bronze, (s * clear) / 4, sill, 1.03, 0.11, 1.14 - sill, 0.14);
        } else {
          bar(lime, (s * clear) / 4, 1.21, 1.26, clear * 0.32, 1.68, 0.94);
          bar(
            (i + (s > 0 ? 1 : 0)) % 2 ? 0x8d4631 : 0x2f5356,
            (s * clear) / 4,
            1.36,
            1.24,
            clear * 0.27,
            1.38,
            0.04,
          );
        }
      }
      if (entry) {
        bar(copper, 0, 3.53, 0, clear, 0.64, 0.39);
        for (const s of [-1, 1]) bar(brass, 0, 3.82 + s * 0.26, 0, clear, 0.036, 0.04);
      }

      // A double-height arched light marks each entrance. Solid brick
      // panels alternate with paired, deeply set reading room windows.
      const base = 4.91,
        top = cornice - 0.68;
      const pier = (du: number, span: number, bottom = base, high = top - bottom) =>
        block(clay, u + du, bottom, 0.13, span, high, 0.88, brick);
      const light = (du: number, span: number, head: number) => {
        bar(0x283b43, du, 5.73, 0.58, span, head - 5.73, 0.32);
        bar(lime, du, 5.49, 0.06, span + 0.34, 0.24, 0.82);
        for (let k = 0; k < 4; k++)
          bar(
            k % 2 ? 0x567078 : 0x455c66,
            du + (span * (k - 1.5)) / 4,
            5.84,
            0.55,
            span / 4 - 0.086,
            head - 5.93,
            0.038,
          );
        for (const y of [6.76, 8.02, 9.28])
          if (y < head) bar(bronze, du, y, 0.45, span, 0.085, 0.17);
      };
      if (entry) {
        const r = 2.49;
        for (const s of [-1, 1]) pier((s * (pitch / 2 + r)) / 2, pitch / 2 - r);
        pier(0, r * 2, base, 5.73 - base);
        light(0, 2 * r, spring);
        const arch = (a: number, rad: number, d: number) =>
          point(u + Math.cos(a) * rad, spring + Math.sin(a) * rad, d);
        const cap = (a: number) => point(u + Math.cos(a) * r, top, 0.13);
        for (let j = 0; j < 19; j++) {
          const a = (j * Math.PI) / 19,
            c = ((j + 1) * Math.PI) / 19;
          brick.quad(clay, arch(c, r, 0.13), arch(a, r, 0.13), cap(a), cap(c));
          stone.quad(
            0x78412d,
            arch(a, r, 0.13),
            arch(c, r, 0.13),
            arch(c, r, 0.6),
            arch(a, r, 0.6),
          );
          stone.quad(
            j === 9 ? lime : 0xbb8763,
            arch(a, r, 0.1),
            arch(a, r + (j === 9 ? 0.55 : 0.32), 0.1),
            arch(c - 0.009, r + (j === 9 ? 0.55 : 0.32), 0.1),
            arch(c - 0.009, r, 0.1),
          );
          stone.quad(
            0x435860,
            arch(a, 0, 0.58),
            arch(a, r, 0.58),
            arch(c, r, 0.58),
            arch(c, 0, 0.58),
          );
          if (j % 2)
            stone.quad(
              brass,
              arch(a, 0.16, 0.51),
              arch(a, r, 0.51),
              arch(a + 0.022, r, 0.51),
              arch(a + 0.022, 0.16, 0.51),
            );
        }
        bar(bronze, 0, spring - 0.06, 0.42, r * 2, 0.12, 0.18);
        for (const s of [-1, 1]) bar(lime, s * (r + 0.16), 5.49, 0.088, 0.32, spring - 5.49, 0.45);
      } else if (end || (west && i === 4)) {
        pier(0, pitch);
        if (west || (dx === 1 && i === 0)) {
          for (const y of [5.55, 10.95]) bar(bronze, 0, y, 0.012, 3.04, 0.086, 0.18);
        } else {
          for (let k = -2; k <= 2; k++)
            bar(
              k === 0 ? copper : 0x713829,
              k * 0.41,
              7.18,
              0.06,
              0.19,
              2.35 - Math.abs(k) * 0.34,
              0.1,
            );
        }
      } else {
        const span = cafe ? 2.46 : 1.95;
        const gap = 0.68;
        const side = (pitch - gap) / 2 - span;
        pier(0, gap);
        for (const s of [-1, 1]) {
          const du = (s * (span + gap)) / 2;
          pier((s * (pitch - side)) / 2, side);
          pier(du, span, base, 5.73 - base);
          pier(du, span, 10.08);
          light(du, span, 10.08);
          bar(lime, du, 10.08, 0.09, span + 0.19, 0.22, 0.46);
        }
      }
    }
  }
  elevation(0, 1, 9);
  elevation(1, 0, 4);
  elevation(0, -1, 9);
  elevation(-1, 0, 4);

  // The long roof light is set back on all four sides. Its ridge,
  // not an invisible cap, defines the height used by the city layout.
  stone.box(0x494741, [2 * w - 0.36, 0.25, 2 * l - 0.36], [x, cornice - 0.18, z]);
  stone.box(0x475f64, [10, 1.58, 2 * l - 15], [x, cornice + 0.66, z]);
  for (let i = -9; i <= 9; i++)
    stone.box(bronze, [10.16, 1.56, 0.14], [x, cornice + 0.69, z + 3 * i]);
  const roof = (s: number, y: number, v: number): Point => [x + s, y, z + v];
  const e = l - 7,
    h = b.heightM;
  for (const s of [-1, 1]) {
    stone.quad(
      copper,
      roof(5.4 * s, h - 1.62, -e),
      roof(5.4 * s, h - 1.62, e),
      roof(0, h, e),
      roof(0, h, -e),
    );
    stone.quad(
      0x405553,
      roof(-5.4, h - 1.62, e * s),
      roof(5.4, h - 1.62, e * s),
      roof(0, h, e * s),
      roof(0, h, e * s),
    );
  }
  return { stone: stone.build(), brick: brick.build(), panes: panes.build() };
}

function runningBond(geo: T.BufferGeometry) {
  const p = geo.getAttribute('position');
  const uv = new Float32Array(p.count * 2);
  for (let i = 0; i < p.count; i++) {
    uv[i * 2] = (p.getX(i) + p.getZ(i)) / 3.52;
    uv[i * 2 + 1] = p.getY(i) / 2.56;
  }
  geo.setAttribute('uv', new T.BufferAttribute(uv, 2));
  const { canvas, ctx } = createCanvas(512);
  const rng = new SeededRng(276);
  ctx.fillStyle = '#ffe4c8';
  ctx.fillRect(0, 0, 512, 512);
  for (let j = 0; j < 32; j++)
    for (let i = -1; i < 16; i++) {
      const light = Math.floor(rng.range(185, 251));
      ctx.fillStyle = 'rgb(' + light + ',' + (light - 5) + ',' + (light - 12) + ')';
      ctx.fillRect(i * 32 + (j % 2) * 16, j * 16, 30.8, 14.4);
    }
  const map = new T.CanvasTexture(canvas);
  map.wrapS = map.wrapT = T.RepeatWrapping;
  map.colorSpace = T.SRGBColorSpace;
  map.anisotropy = 4;
  return map;
}

// Original exhibition print on the two blind panels facing the approach.
function exhibitionPrint() {
  const { canvas, ctx } = createCanvas(512);
  canvas.width = 256;
  ctx.fillStyle = '#7d2929';
  ctx.fillRect(0, 0, 256, 512);
  ctx.fillStyle = '#f5dbab';
  ctx.textAlign = 'center';
  ctx.font = 'bold 46px Georgia, serif';
  ctx.fillText('CITY', 128, 80);
  ctx.fillText('IN PRINT', 128, 127, 218);
  ctx.fillRect(23, 150, 210, 2);
  ctx.fillStyle = '#20373d';
  ctx.fillRect(23, 174, 210, 259);
  for (let i = 0; i < 5; i++) {
    ctx.fillStyle = i % 2 ? '#20373d' : '#ecd3a5';
    const r = 91 - 15 * i;
    ctx.beginPath();
    ctx.arc(128, 295, r, Math.PI, 2 * Math.PI);
    ctx.lineTo(128 + r, 433);
    ctx.lineTo(128 - r, 433);
    ctx.fill();
  }
  ctx.font = '21px Georgia, serif';
  ctx.fillText('THIRD  STREET', 128, 479);
  const map = new T.CanvasTexture(canvas);
  map.colorSpace = T.SRGBColorSpace;
  return map;
}

export function buildGallery(b: BuildingBlockDef, group: T.Group, owned: Disposable[]) {
  const { stone, brick, panes } = galleryGeometry(b);
  const map = runningBond(brick);
  const print = exhibitionPrint();
  const poster = new T.PlaneGeometry(2.7, 5.4);
  const cloth = new T.MeshStandardMaterial({ map: print, roughness: 0.9 });
  const front = new T.Mesh(poster, cloth),
    end = new T.Mesh(poster, cloth);
  front.rotation.y = -Math.PI / 2;
  front.position.set(b.centerX - b.halfWidthX + 0.054, 8.29, b.centerZ);
  end.position.set(b.centerX - b.halfWidthX * 0.75, 8.29, b.centerZ + b.halfLengthZ - 0.054);
  front.receiveShadow = end.receiveShadow = true;
  group.add(front, end);
  owned.push(map, print, poster, cloth);
  const add = (geometry: T.BufferGeometry, options: T.MeshStandardMaterialParameters) => {
    const material = new T.MeshStandardMaterial({
      vertexColors: true,
      side: T.DoubleSide,
      ...options,
    });
    const mesh = new T.Mesh(geometry, material);
    mesh.receiveShadow = true;
    mesh.castShadow = !material.transparent;
    group.add(mesh);
    owned.push(geometry, material);
  };
  add(stone, { roughness: 0.64 });
  add(brick, { map, roughness: 0.92 });
  add(panes, { transparent: true, opacity: 0.28, depthWrite: false, roughness: 0.16 });
}
