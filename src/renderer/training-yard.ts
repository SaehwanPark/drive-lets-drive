import * as THREE from 'three';
import { MeshStandardNodeMaterial, MeshBasicNodeMaterial } from 'three/webgpu';
import { color, positionWorld, texture, vec2, mix, vec3 } from 'three/tsl';
import { SeededRng } from '../shared/math';
import type { WorldLayout } from '../shared/world-layout';
import { createCanvas } from './textures';
import { streetLeaves } from './circuit-leaves';
import { exerciseMarks } from './skills-marks';
import { occupied } from './skills-centre';
import { brakeBox } from './braking-range';
import { brakeApron } from './braking-apron';
import { trunk } from './street-fixtures';
import { crown } from './tree-canopy';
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
  const track = layout.laneMarkers.filter((s) => s.trainingMark === 'guide');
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
  for (let i = 0; i < 9; i++) {
    const px = 140 + i * 17;
    ctx.fillStyle = '#777873';
    ctx.fillRect(px - 1, -348, 1.56, 634);
    for (let j = 0; j < 26; j++) {
      const z = -340 + j * 25;
      ctx.fillStyle = '#c3ba98';
      ctx.fillRect(px - 1.31, z, 0.202, 12);
      ctx.fillStyle = '#898881';
      ctx.fillRect(px, z, 8, 0.23);
    }
  }
  stripe(0, 28, '#b6b4b3');
  stripe(0, 18.7, '#858685');
  stripe(0, 14.1, '#505353');
  stripe(0, 12.42, '#939596');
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
  windbreak(layout.halfExtentM, scene, owned);
  const brake = brakeBox(layout);
  if (brake) brakeApron(brake, scene, owned);
  const b = new MeshBatch();
  exerciseMarks(b);
  // Join the painted edges at their intersection, even on the inside of the slalom.
  const spine = layout.laneMarkers.filter((m) => m.trainingMark === 'guide');
  const finish = layout.laneMarkers.at(-1)!;
  spine.push(finish);
  for (let i = 1; i < spine.length; i++) {
    const at = (j: number, d: number): [number, number, number] => {
      const p = spine[j]!,
        a = spine[Math.max(0, j - 1)]!.yawRad;
      const nx = Math.cos(a) + Math.cos(p.yawRad),
        nz = -Math.sin(a) - Math.sin(p.yawRad);
      const shift = (d * 2) / Math.max(0.001, nx * nx + nz * nz);
      return [p.x + nx * shift, 0.015, p.z + nz * shift];
    };
    for (const s of [-1, 1]) {
      const line = (d: number, width: number, c: number) => {
        const lo = s * d - width / 2,
          hi = s * d + width / 2;
        b.quad(c, at(i - 1, lo), at(i - 1, hi), at(i, hi), at(i, lo));
      };
      line(6, 0.22, 0xe9ece6);
      line(7.48, 0.12, 0xffb62d);
      line(7.72, 0.07, 0xffb62d);
      if (i % 5 === 1) line(8.4, 1, 0xefe4c2);
    }
  }
  for (const m of layout.laneMarkers) {
    if (m.trainingMark !== 'gate' && m.trainingMark !== 'stop') continue;
    const box = m.trainingMark === 'stop',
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
        // Repeated 1.2 m additions drift across the modulo boundary halfway down the box.
        const count = Math.ceil((2 * m.halfLengthZ) / 1.2);
        const step = (2 * m.halfLengthZ) / count;
        for (let i = 0; i < count; i++)
          put(
            sign * (half + 0.54),
            (i + 0.5) * step - m.halfLengthZ,
            0.44,
            step - 0.04,
            i % 2 === 0 ? 0xfff7dd : 0x243e4a,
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

function windbreak(edge: number, scene: THREE.Scene, owned: Disposable[]) {
  const map = streetLeaves(),
    leaves = new THREE.MeshLambertMaterial({
      map,
      side: THREE.DoubleSide,
      alphaTest: 0.3,
      vertexColors: true,
    });
  const bark = new THREE.MeshStandardMaterial({ color: 0x5b4945, roughness: 0.88 });
  const rng = new SeededRng(75439);
  const foliage = crown('spreading'),
    stem = trunk();
  const shade = new THREE.InstancedMesh(foliage, leaves, 332);
  const posts = new THREE.InstancedMesh(stem, bark, 332);
  const at = new THREE.Object3D(),
    color = new THREE.Color();
  let count = 0;
  for (let side = 0; side < 4; side++) {
    const angle = (side * Math.PI) / 2,
      c = Math.cos(angle),
      s = Math.sin(angle);
    for (let j = -41; j <= 41; j++) {
      const x = j * 9.2 + rng.range(-2, 2),
        d = edge + rng.range(8.6, 12.9);
      if ((j + side) % 16 < 4 && j > 0) continue;
      const height = rng.range(1.25, 3.75);
      at.position.set(c * x - s * d, 0, -s * x - c * d);
      at.rotation.y = rng.range(0, 6);
      at.scale.set(2.26, height, 2.26);
      at.updateMatrix();

      color.setHex([0x699240, 0x636832, 0x354d2a, 0x9a952c, 0x786024][Math.floor(rng.next() * 5)]!);
      // The entry forecourt crosses this row, directly ahead of the braking lane.
      if ((side === 0 && Math.abs(x - 210) < 42) || occupied(side, x, 5)) continue;
      posts.setMatrixAt(count, at.matrix);
      shade.setMatrixAt(count, at.matrix);
      shade.setColorAt(count++, color);
    }
  }
  posts.count = shade.count = count;
  scene.add(shade, posts);
  owned.push(shade, posts, map, leaves, bark, foliage, stem);
}
