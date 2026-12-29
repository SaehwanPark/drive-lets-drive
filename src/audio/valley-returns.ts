import { passages, gridBay, covered } from '../shared/circuit/south-fields';
import { crossings, noiseScreens } from '../shared/circuit/north-sectors';
import { edge } from '../shared/circuit/ribbon';
import type { Track } from '../shared/circuit/track';
import { shoulderAt } from '../shared/circuit/fox-valley';
import type { DriveView } from '../shared/drive-view';
import type { VehicleSnapshot } from '../shared/types';
import { clamp, clamp01, yawFromQuat } from '../shared/math';

// Sample the same sides that carry the rising forest. Estimate a diffuse
// path in the foliage, not a hard parallel wall and never a feedback loop.
export class ValleySide {
  private readonly faces;
  level = 0;
  pan = 0;
  range = 20;
  constructor({ points, id }: Track, side: number) {
    this.faces = points
      .filter((p, i) => id !== 'south' && p.s >= 3830 && p.s < 4935 && i % 4 === 0)
      .map((p) => {
        const { height, needles } = shoulderAt(p.s, side);
        const r = edge(p, 4 * side) + side * (10.3 - 0.29 * height + 3.1 * needles);
        return {
          x: p.x + p.rx * r,
          z: p.z + p.rz * r,
          rx: p.rx,
          rz: p.rz,
          side,
          gain: 0.21 + 0.79 * clamp01((height + 4) / 14),
        };
      });
    // Shorter, harder returns when passing under the two spans and in
    // the narrow gaps between the real sound screens either side of Adenau.
    const wall = (i: number, r: number, gain: number) => {
      const p = points[i];
      if (!p) return;
      this.faces.push({ x: p.x + p.rx * r, z: p.z + p.rz * r, rx: p.rx, rz: p.rz, side, gain });
    };
    if (id === 'south') {
      // Stone returns arrive from the abutment faces. The last span is
      // a narrower footbridge. Keep the open forest free of artificial walls.
      for (const i of passages)
        for (const j of [-1, 0, 1]) wall(i + j, side * 7.12, i === 1961 ? 0.51 : 0.84);
      for (let j = gridBay.start; j < gridBay.end; j += 2) {
        if (side > 0 && !covered(j)) continue;
        wall(
          (2 * j + points.length) % points.length,
          side > 0 ? gridBay.right : gridBay.left,
          side > 0 ? 0.52 : 0.68,
        );
      }
      return;
    }
    for (const [i, , half] of crossings) {
      for (const j of [-1, 0, 1]) wall(i + j, side * 11.8, half > 4 ? 0.91 : 0.69);
    }
    for (const [a, b, s] of noiseScreens) {
      if (s !== side) continue;
      for (let i = a; i < b; i += 3) {
        const p = points[i];
        if (p) wall(i, edge(p, 4 * s) + s * 0.74, 0.75);
      }
    }
  }
  follow(v: Pick<VehicleSnapshot, 'position' | 'rotation' | 'freelookYaw'>, back: boolean) {
    const yaw = yawFromQuat(v.rotation) + (back ? Math.PI : v.freelookYaw);
    let weight = 0,
      balance = 0,
      distance = 0;
    const sx = Math.cos(yaw),
      sz = -Math.sin(yaw);
    for (const p of this.faces) {
      const x = p.x - v.position.x,
        z = p.z - v.position.z;
      const r = (x * p.rx + z * p.rz) * p.side;
      if (r < 3 || r > 45) continue;
      const along = x * p.rz - z * p.rx;
      if (Math.abs(along) > 38) continue;
      const d = Math.sqrt(r * r + 12 + along * along);
      const w = (1 - Math.abs(along) / 38) ** 2 * clamp01((43 - d) / 23) * p.gain;
      weight += w;
      balance += (w * (x * sx + z * sz)) / d;
      distance += w * d;
    }
    this.level = clamp01(weight * 0.58);
    if (weight < 0.001) return;
    this.pan = clamp(balance / weight, -1, 1);
    this.range = clamp(distance / weight, 6, 40);
  }
}

export class ValleyReturns {
  private readonly channels;
  private readonly filter;
  constructor(
    ctx: BaseAudioContext,
    track: Track,
    private readonly source: AudioNode,
    out: AudioNode,
  ) {
    const high = (this.filter = ctx.createBiquadFilter());
    high.type = 'highpass';
    high.frequency.value = 170;
    high.Q.value = -3;
    source.connect(high);
    this.channels = [-1, 1].map((side) => {
      const low = ctx.createBiquadFilter();
      low.type = 'lowpass';
      low.frequency.value = side < 0 ? 1680 : 1940;
      low.Q.value = -4;
      high.connect(low);
      const bank = new ValleySide(track, side);
      const taps = [0, side < 0 ? 9.23 : 11.46].map((extra) => {
        const delay = ctx.createDelay(0.36);
        delay.channelCount = 1;
        delay.channelCountMode = 'explicit';
        delay.delayTime.value = (40 + extra) / 343;
        const pan = ctx.createStereoPanner(),
          amp = ctx.createGain();
        amp.gain.value = 0;
        low.connect(delay).connect(pan).connect(amp).connect(out);
        return { extra, delay, pan, amp };
      });
      return { bank, taps };
    });
  }
  update(v: Readonly<VehicleSnapshot>, t: number, view: DriveView, back: boolean) {
    for (const { bank, taps } of this.channels) {
      bank.follow(v, back);
      for (const { extra, delay, pan, amp } of taps) {
        const gain = bank.level * (extra ? 0.048 : 0.098) * (view === 'cockpit' ? 0.43 : 1);
        amp.gain.setTargetAtTime(gain, t, 0.096);
        pan.pan.setTargetAtTime(bank.pan * (extra ? 0.46 : 0.79), t, 0.054);
        delay.delayTime.setTargetAtTime((bank.range * 2 + extra) / 343, t, 0.25);
      }
    }
  }
  silence(t: number) {
    for (const { taps } of this.channels)
      for (const tap of taps) tap.amp.gain.setTargetAtTime(0, t, 0.014);
  }
  dispose() {
    this.source.disconnect(this.filter);
    this.filter.disconnect();
    for (const { taps } of this.channels) for (const tap of taps) tap.amp.disconnect();
  }
}
