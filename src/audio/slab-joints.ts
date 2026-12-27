import { TrackPosition, type Track } from '../shared/circuit/track';
import { slabFrequency } from '../shared/circuit/slabs';
import { clamp01 } from '../shared/math';
import type { VehicleSnapshot } from '../shared/types';

// Follow each contact along the bank. A lap jump, recovery or an airborne
// wheel establishes a fresh origin instead of sounding all the missed cuts.
export class JointCrossings {
  private readonly loc: TrackPosition;
  private readonly rate;
  private readonly previous = new Float64Array(4).fill(NaN);
  private readonly indices: number[] = [];
  readonly pressure = new Float32Array(4);
  private last = -1;
  constructor(track: Track) {
    this.loc = new TrackPosition(track, 0);
    this.rate = slabFrequency(track.length);
    for (const [i, p] of track.points.entries()) if (p.concrete) this.indices.push(i);
  }
  reset() {
    this.last = -1;
    this.previous.fill(NaN);
    this.pressure.fill(0);
  }
  follow(
    v: Pick<VehicleSnapshot, 'simTimeSec' | 'speedMs'> & {
      wheels: ReadonlyArray<
        Pick<VehicleSnapshot['wheels'][number], 'grounded' | 'surface' | 'worldPos' | 'normalLoadN'>
      >;
    },
  ) {
    const dt = v.simTimeSec - this.last;
    this.last = v.simTimeSec;
    this.pressure.fill(0);
    for (let i = 0; i < 4; i++) {
      const w = v.wheels[i]!;
      if (!w.grounded || w.surface !== 'concrete') {
        this.previous[i] = NaN;
        continue;
      }
      let best = Infinity;
      for (let j = 0; j < this.indices.length; j++) {
        const k = this.indices[j]!,
          p = this.loc.track.points[k]!;
        const d = (w.worldPos.x - p.x) ** 2 + (w.worldPos.z - p.z) ** 2;
        if (d < best) {
          best = d;
          this.loc.index = k;
        }
      }
      const s = this.loc.update(w.worldPos).s;
      const prev = this.previous[i]!;
      this.previous[i] = s;
      if (
        dt <= 0 ||
        dt > 0.16 ||
        !Number.isFinite(prev) ||
        Math.abs(s - prev) > v.speedMs * dt * 1.7 + 0.22
      )
        continue;
      if (Math.floor(s * this.rate + 0.5) === Math.floor(prev * this.rate + 0.5)) continue;
      this.pressure[i] = clamp01(w.normalLoadN / 4450) * clamp01(v.speedMs / 11);
    }
  }
}
function voice(ctx: BaseAudioContext, input: AudioNode, out: AudioNode, axle: number) {
  const pan = ctx.createStereoPanner();
  pan.connect(out);
  function filter(hz: number, resonance: number) {
    const band = ctx.createBiquadFilter();
    band.type = 'bandpass';
    band.frequency.value = hz;
    band.Q.value = resonance;
    const volume = ctx.createGain();
    volume.gain.value = 0;
    input.connect(band).connect(volume).connect(pan);
    return volume.gain;
  }
  const seat = filter(axle ? 117 : 164, 2.14),
    lip = filter(axle ? 585 : 787, 1.22);
  function hit(g: AudioParam, t: number, level: number, decay: number) {
    g.setTargetAtTime(level, t, 0.0013);
    g.setTargetAtTime(0, t + 0.0047, decay);
  }
  return {
    cross(t: number, left: number, right: number, reverse: boolean) {
      const w = left + right;
      if (!w) return;
      pan.pan.setTargetAtTime(((right - left) / w) * (reverse ? -0.53 : 0.53), t, 0.003);
      hit(seat, t, w * 0.51, 0.019);
      hit(lip, t, w * (axle ? 0.053 : 0.071), 0.009);
    },
    mute(t: number) {
      for (const gain of [seat, lip]) {
        gain.cancelScheduledValues(t);
        gain.setTargetAtTime(0, t, 0.003);
      }
    },
  };
}

export class SlabJoints {
  readonly pickup: JointCrossings;
  private readonly front;
  private readonly rear;
  constructor(ctx: BaseAudioContext, input: AudioNode, out: AudioNode, track: Track) {
    this.pickup = new JointCrossings(track);
    this.front = voice(ctx, input, out, 0);
    this.rear = voice(ctx, input, out, 1);
  }
  update(v: Readonly<VehicleSnapshot>, time: number, back: boolean) {
    this.pickup.follow(v);
    const w = this.pickup.pressure;
    this.front.cross(time, w[0]!, w[1]!, back);
    this.rear.cross(time, w[2]!, w[3]!, back);
  }
  silence(t: number) {
    this.pickup.reset();
    this.front.mute(t);
    this.rear.mute(t);
  }
}
