import * as THREE from 'three';
import { texture, uv, vec2, vec3, mix } from 'three/tsl';
import { slabFrequency } from '../shared/circuit/slabs';
import type { Track } from '../shared/circuit/track';
import type { Disposable } from './mesh-batch';
import { SeededRng } from '../shared/math';

// Centred on the expansion cuts. Colours within each pour come from three
// masks for age, sealant and areas scoured by tyres. No change in elevation.
export function concreteMix(track: Track, owned: Disposable[]) {
  const rng = new SeededRng(6564),
    rate = slabFrequency(track.length);
  const at = track.points.find((p) => p.concrete);
  if (!at) return vec3(0.365, 0.333, 0.272);
  const first = Math.floor(at.s * rate) - 2.5;
  const board = document.createElement('canvas');
  board.width = 1024;
  board.height = 4096;
  const g = board.getContext('2d')!;
  g.setTransform(80, 0, 0, -4096 / 80, 512, 4096);
  for (let i = 0; i < 80; i++) {
    const tone = Math.round(rng.range(72, 201));
    g.fillStyle = 'rgb(' + tone + ',0,0)';
    g.fillRect(-6.4, i, 12.8, 1.03);
    for (let j = 0; j < 52; j++) {
      g.strokeStyle = 'rgba(255,0,0,.081)';
      g.lineWidth = rng.range(0.007, 0.021);
      const x = rng.range(-6, 4),
        y = i + rng.range(0.02, 0.94);
      g.beginPath();
      g.moveTo(x, y);
      g.bezierCurveTo(x + 1, y + 0.021, x + 3, y - 0.073, x + 5.9, y + 0.024);
      g.stroke();
    }
    for (let j = 0; j < 22; j++) {
      const u = rng.range(-5.07, 4.96);
      g.fillStyle = 'rgba(0,218,22,.63)';
      g.beginPath();
      g.ellipse(u, i, rng.range(0.04, 0.32), rng.range(0.005, 0.04), 0.023, 0, 6.29);
      g.fill();
    }
    if (rng.next() < 0.62) {
      let x = rng.range(-4.87, 4.25),
        y = i;
      const d = rng.range(-0.104, 0.136);
      g.beginPath();
      g.moveTo(x, y);
      for (let j = 0; j < 15; j++) {
        x += d + rng.range(-0.144, 0.144);
        y = Math.min(i + 1, y + rng.range(0.013, 0.079));
        g.lineTo(x, y);
      }
      g.strokeStyle = 'rgba(0,143,0,.56)';
      g.lineWidth = 0.036;
      g.stroke();
      g.strokeStyle = 'rgba(0,248,0,.79)';
      g.lineWidth = 0.017;
      g.stroke();
    }
    for (const lane of [-1.35, 0.78]) {
      const x = lane + Math.sin((i - 9) * 0.11) * 0.36;
      for (let j = 0; j < 29; j++) {
        g.fillStyle = 'rgba(40,0,219,.18)';
        g.fillRect(
          x + rng.range(-0.64, 0.64),
          i + rng.range(0.04, 0.8),
          rng.range(0.025, 0.103),
          rng.range(0.048, 0.27),
        );
      }
    }
  }
  const atlas = new THREE.CanvasTexture(board);
  atlas.anisotropy = 8;
  owned.push(atlas);
  const coat = texture(atlas, vec2(uv().x.div(12.8).add(0.5), uv().y.mul(rate).sub(first).div(80)));
  const wash = mix(vec3(0.207, 0.205, 0.187), vec3(0.488, 0.45, 0.375), coat.r);
  return wash.mul(coat.g.mul(0.79).add(coat.b.mul(0.2)).oneMinus());
}
