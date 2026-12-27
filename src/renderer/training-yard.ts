import * as THREE from 'three';
import { MeshStandardNodeMaterial, MeshBasicNodeMaterial } from 'three/webgpu';
import { color, positionWorld, texture, vec2, mix, vec3 } from 'three/tsl';
import { SeededRng } from '../shared/math';
import type { WorldLayout } from '../shared/world-layout';
import { createCanvas } from './textures';
import { MeshBatch, type Disposable } from './mesh-batch';

// Fine aggregate, joint sealant and repairs have different scales from
// the long tyre paths. Keep the latter in world coordinates at every gate.
function tarmac() {
  const size = 1024,
    rng = new SeededRng(99492);
  const { canvas, ctx } = createCanvas(size);
  const data = ctx.createImageData(size, size);
  for (let k = 0; k < data.data.length; k += 4) {
    const v = 88 + rng.range(-16, 16) + rng.range(-12, 12) + (rng.next() < 0.03 ? 30 : 0);
    data.data[k] = v;
    data.data[k + 1] = v + 3;
    data.data[k + 2] = v + 6;
    data.data[k + 3] = 255;
  }
  ctx.putImageData(data, 0, 0);
  for (let i = 0; i < 630; i++) {
    const x = rng.next() * size,
      y = rng.next() * size,
      r = rng.range(5, 98);
    const grad = ctx.createRadialGradient(x, y, 0, x, y, r);
    const tint = rng.next() < 0.58 ? '21,23,24' : '217,205,184';
    grad.addColorStop(0, 'rgba(' + tint + ',.059)');
    grad.addColorStop(1, 'rgba(' + tint + ',0)');
    ctx.fillStyle = grad;
    ctx.fillRect(x - r, y - r, r * 2, r * 2);
  }
  for (let i = 0; i < 15; i++) {
    let x = rng.range(24, 950),
      y = rng.range(21, 988);
    ctx.beginPath();
    ctx.moveTo(x, y);
    for (let j = 0; j < 17; j++) {
      x += rng.range(-5, 11);
      y += rng.range(-3, 8);
      ctx.lineTo(x, y);
    }
    ctx.lineWidth = rng.range(0.5, 2.1);
    ctx.strokeStyle = 'rgba(28,25,20,.47)';
    ctx.stroke();
  }
  for (let i = 0; i < 4; i++) {
    const pos = (i * size) / 4;
    ctx.fillStyle = 'rgba(23,21,18,.38)';
    ctx.fillRect(pos, 0, 1.5, size);
    ctx.fillRect(0, pos, size, 1.5);
    ctx.fillStyle = 'rgba(233,225,208,.13)';
    ctx.fillRect(pos + 2, 0, 1, size);
    ctx.fillRect(0, pos + 2, size, 1);
  }
  const map = new THREE.CanvasTexture(canvas);
  map.colorSpace = THREE.SRGBColorSpace;
  map.wrapS = map.wrapT = THREE.RepeatWrapping;
  map.anisotropy = 8;
  return map;
}

function paths(layout: WorldLayout) {
  const size = 3072;
  const { canvas, ctx } = createCanvas(size);
  ctx.fillStyle = '#ffffff';
  ctx.fillRect(0, 0, size, size);
  ctx.translate(size * 0.5, size * 0.5);
  ctx.scale(size / (2 * layout.halfExtentM), size / (2 * layout.halfExtentM));
  const rng = new SeededRng(6021);
  ctx.fillStyle = '#dde1e4';
  for (let x = -336; x < 380; x += 84)
    for (let z = -331; z < 380; z += 104) {
      if (rng.next() > 0.51) ctx.fillRect(x, z, 83.5, 103);
    }
  const track = layout.laneMarkers.filter((s) => s.halfWidthX === 0.17);
  const stripe = (d: number, w: number, paint: string, drift = 0) => {
    ctx.beginPath();
    const u = rng.range(0, 6);
    for (const [j, m] of track.entries()) {
      const delta = d + drift * Math.sin(u + j * 0.39);
      ctx.lineTo(m.x + Math.cos(m.yawRad) * delta, m.z - Math.sin(m.yawRad) * delta);
    }
    ctx.lineCap = 'round';
    ctx.lineJoin = 'round';
    ctx.lineWidth = w;
    ctx.strokeStyle = paint;
    ctx.stroke();
  };
  stripe(0, 14.1, '#84898d');
  stripe(0, 12.42, '#c4c6c6');
  for (let i = 0; i < 20; i++) {
    const delta = rng.range(-0.62, 0.62);
    for (const s of [-1, 1])
      stripe(s * 0.767 + delta, rng.range(0.13, 0.42), 'rgba(44,42,40,.067)', rng.next() * 0.7);
  }
  for (let i = 0; i < 36; i++) {
    const x = rng.range(162, 251),
      z = rng.range(22, 236);
    if (Math.abs(x - 210) < 24) continue;
    const a = rng.range(0, 6);
    ctx.strokeStyle = 'rgba(34,32,29,.28)';
    ctx.lineWidth = 0.246;
    const rad = rng.range(4, 14);
    for (const d of [0, 1.52]) {
      ctx.beginPath();
      ctx.arc(x, z, rad + d, a, a + rng.range(1.4, 5));
      ctx.stroke();
    }
  }
  const map = new THREE.CanvasTexture(canvas);
  map.anisotropy = 8;
  return map;
}

export function yardSurface(layout: WorldLayout, owned: Disposable[]) {
  const grit = tarmac(),
    wear = paths(layout);
  owned.push(grit, wear);
  const mat = new MeshStandardNodeMaterial({ roughness: 0.872 });
  const grain = texture(grit, positionWorld.xz.div(20)).rgb;
  const drive = texture(
    wear,
    positionWorld.xz.div(vec2(layout.halfExtentM * 2, -layout.halfExtentM * 2)).add(0.5),
  );
  mat.colorNode = grain.mul(drive.rgb).mul(1.073);
  mat.roughnessNode = grain.r.mul(0.49).add(drive.r.mul(0.18)).add(0.6);
  return mat;
}

export function yardPaint(owned: Disposable[]) {
  const grain = tarmac();
  owned.push(grain);
  const mat = new MeshBasicNodeMaterial({ color: 0xffffff });
  const mask = texture(grain, positionWorld.xz.mul(0.49)).r;
  mat.colorNode = mix(vec3(0.49, 0.52, 0.55), vec3(1, 1, 1), mask.mul(6).clamp()).mul(
    color(0xecebe8),
  );
  return mat;
}

export function shoulder(layout: WorldLayout, scene: THREE.Scene, owned: Disposable[]) {
  const b = new MeshBatch();
  for (const m of layout.laneMarkers) {
    if (m.halfWidthX < 1) continue;
    const box = m.halfLengthZ > 1,
      half = m.halfWidthX;
    const put = (x: number, z: number, w: number, h: number, tint: number) => {
      b.add(
        new THREE.PlaneGeometry(w, h)
          .rotateX(-Math.PI * 0.5)
          .translate(x, 0.021, z)
          .rotateY(m.yawRad)
          .translate(m.x, 0, m.z),
        tint,
      );
    };
    for (const sign of [-1, 1]) {
      if (box) {
        put(sign * (half + 0.18), 0, 0.27, 2 * m.halfLengthZ, 0x242b31);
        for (let i = 0; i < 2 * m.halfLengthZ; i += 1.2)
          put(
            sign * (half + 0.54),
            i - m.halfLengthZ + 0.6,
            0.44,
            1.16,
            i % 2.4 < 1.19 ? 0xfff7dd : 0x243e4a,
          );
      } else {
        put(sign * (half + 0.65), 0, 1.1, 1.24, 0x2d393d);
        for (let j = 0; j < 3; j++)
          put(sign * (half + 0.64), 1.23 + j * 1.75, 0.82 - j * 0.13, 0.399, 0xffb648);
      }
    }
  }
  const geo = b.build();
  const mat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.74 });
  const mesh = new THREE.Mesh(geo, mat);
  mesh.receiveShadow = true;
  scene.add(mesh);
  owned.push(geo, mat);
}
