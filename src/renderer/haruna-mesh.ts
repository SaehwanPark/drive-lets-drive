import * as THREE from 'three';
import { SeededRng } from '../shared/math';
import type { Point, Disposable } from './mesh-batch';
import type { Component } from './haruna-kit';

type Job<K extends string> = {
  part: K;
  draw: (x: number, y: number, z: number) => Point;
  tint: THREE.Color;
  course: number;
};

// Bake the module into its two surveyed ends at scene creation. The same
// transformation is used by the contact audit on both arms of the road.
export class RoadLayer<K extends string = Component> {
  private readonly jobs: Job<K>[] = [];
  add(part: K, draw: Job<K>['draw'], tint = 0xffffff, scale = 1, course = 0) {
    this.jobs.push({ part, draw, course, tint: new THREE.Color(tint).multiplyScalar(scale) });
  }
  build(kit: Record<K, THREE.BufferGeometry>) {
    let n = 0,
      m = 0;
    for (const { part } of this.jobs) {
      n += kit[part].getAttribute('position').count;
      m += kit[part].index!.count;
    }
    const p = new Float32Array(n * 3),
      c = new Float32Array(n * 3),
      uv = new Float32Array(n * 2);
    const ids = new Uint32Array(m);
    let start = 0,
      cursor = 0;
    for (const { part, draw, tint, course } of this.jobs) {
      const piece = kit[part],
        index = piece.index!;
      const coords = piece.getAttribute('position'),
        palette = piece.getAttribute('color'),
        map = piece.getAttribute('uv');
      for (let j = 0; j < coords.count; j++) {
        const k = start + j;
        p.set(draw(coords.getX(j), coords.getY(j), coords.getZ(j)), k * 3);
        c[3 * k] = palette.getX(j) * tint.r;
        c[3 * k + 1] = palette.getY(j) * tint.g;
        c[3 * k + 2] = palette.getZ(j) * tint.b;
        if (part === 'Beam' || part === 'Splice') {
          // Paint runs down the folds. The oblique UVs of the generic
          // alloy would put sawtooth stripes on a corrugated panel.
          uv[2 * k] = (course * 3 + coords.getZ(j)) / 12;
          uv[2 * k + 1] = (coords.getY(j) - 0.401) * 2.36;
          continue;
        }
        if (part === 'Sump' || part === 'Grate' || part === 'Cover') {
          uv[2 * k] = (course * 3 + coords.getZ(j)) / 1.77;
          uv[2 * k + 1] = (coords.getX(j) + 0.43 * coords.getY(j)) / 1.67;
          continue;
        }
        const leaf =
          part === 'Crown0' ||
          part === 'Crown1' ||
          part === 'AhrBloom' ||
          part === 'AhrHedge' ||
          part === 'HoheLeaf' ||
          part === 'HoheBud';
        uv[2 * k] = leaf ? map.getX(j) : map.getX(j) / 3;
        uv[2 * k + 1] = leaf
          ? 0.131 + map.getY(j) * 0.866
          : (1 - map.getY(j)) / (part === 'Rail' ? 1.18 : 3.17);
      }
      for (let j = 0; j < index.count; j++) ids[cursor++] = start + index.getX(j);
      start += coords.count;
    }
    const geometry = new THREE.BufferGeometry();
    geometry.setAttribute('position', new THREE.BufferAttribute(p, 3));
    geometry.setAttribute('color', new THREE.BufferAttribute(c, 3));
    geometry.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
    geometry.setIndex(new THREE.BufferAttribute(ids, 1));
    geometry.computeVertexNormals();
    return geometry;
  }
}
export function attach(
  scene: THREE.Scene,
  resources: Disposable[],
  name: string,
  geometry: THREE.BufferGeometry,
  material: THREE.Material,
  shadow = true,
) {
  const mesh = new THREE.Mesh(geometry, material);
  mesh.name = 'Haruna bend ' + name;
  mesh.castShadow = shadow;
  mesh.receiveShadow = true;
  scene.add(mesh);
  resources.push(geometry, material);
  return mesh;
}

// Vertical seepage collects near seams. Fine scratches follow traffic.
export function weather(enamel: boolean, staining = 1) {
  const rng = new SeededRng(enamel ? 811 : 812);
  const canvas = document.createElement('canvas');
  const w = (canvas.width = 1024),
    h = (canvas.height = enamel ? 512 : 1024);
  const g = canvas.getContext('2d')!;
  g.fillStyle = enamel ? '#f9faf8' : '#eeeeeb';
  g.fillRect(0, 0, w, h);
  if (enamel) {
    for (const x of [35, 60])
      for (const y of [104, 171, 290, 387]) {
        g.fillStyle = '#76614880';
        g.fillRect(x - 4, y, 8, 16 + rng.next() * 43);
        for (const [r, dy, color] of [
          [9, 3, '#32332c'],
          [7, 0, '#7a817e'],
          [5, -2, '#fcfaf0'],
        ] as const) {
          g.beginPath();
          g.arc(x, y + dy, r, 0, 2 * Math.PI);
          g.fillStyle = color;
          g.fill();
        }
      }
    for (let k = 0; k < 1850; k++) {
      g.fillStyle = k % 4 ? '#5a4e3d22' : '#776e672f';
      g.fillRect(rng.next() * w, rng.next() * h, 56 * rng.next() ** 4, 0.5 + rng.next());
    }
  } else {
    // Sheltered plaster sees much less runoff than a bare retaining wall.
    g.globalAlpha = staining;
    for (let k = 0; k < 65; k++) {
      const u = rng.next() * w,
        t = rng.range(3, 79),
        s = rng.range(6, 51);
      const grad = g.createLinearGradient(u, 0, u + t, 0);
      grad.addColorStop(0, '#39352700');
      grad.addColorStop(0.38, '#46463231');
      grad.addColorStop(1, '#39352700');
      g.fillStyle = grad;
      g.fillRect(u, 0, t, h);
      for (let j = 0; j < 25; j++) {
        g.fillStyle = '#4646321b';
        g.fillRect(
          u + rng.range(0, t),
          rng.next() * h,
          0.8 + rng.next() * 4,
          s * rng.range(0.6, 4),
        );
      }
    }
  }
  const frame = g.getImageData(0, 0, w, h);
  for (let k = 0; k < frame.data.length; k += 4) {
    const noise = (rng.next() + rng.next() - 1) * (enamel ? 23 : 78);
    for (let j = 0; j < 3; j++) frame.data[k + j] = frame.data[k + j]! + noise;
  }
  g.putImageData(frame, 0, 0);
  const tex = new THREE.CanvasTexture(canvas);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
  tex.anisotropy = 8;
  return tex;
}
