import type { VehicleSnapshot, CollisionEvent } from '../../../src/shared/types';
import { clamp01 } from '../../../src/shared/math';

// Impact history excites a single resonator that darkens as the impulse falls.
export class ContactSound {
  readonly tyres;
  private readonly filter;
  private readonly level;
  private readonly side;
  private mass = 0;
  private time = 0;
  priority = false;
  constructor(ctx: BaseAudioContext, source: AudioNode, out: AudioNode) {
    this.tyres = ctx.createStereoPanner();
    this.tyres.connect(out);
    const layer = ctx.createBiquadFilter();
    layer.type = 'bandpass';
    layer.Q.value = 2.2;
    const level = ctx.createGain();
    level.gain.value = 0;
    const pan = ctx.createStereoPanner();
    source.connect(layer).connect(level).connect(pan).connect(out);
    this.level = level.gain;
    this.filter = layer.frequency;
    this.side = pan.pan;
  }
  strike(e: Readonly<CollisionEvent>) {
    this.mass = Math.max(this.mass, clamp01(e.impulseNs / 4200));
  }
  update(v: Readonly<VehicleSnapshot>, at: number, back: boolean) {
    let load = 0,
      left = 0,
      right = 0;
    for (const w of v.wheels)
      if (w.grounded) {
        const pressure = clamp01(w.normalLoadN / 4500);
        if (w.surface === 'kerb' || w.surface === 'cobblestone') {
          if (w.index % 2) right += pressure;
          else left += pressure;
        }
        load += pressure * w.gripUtilization;
      }
    const dt = at - this.time;
    this.time = at;
    this.mass = Math.max(Math.min(v.impact.wall / 170, 1), this.mass * Math.exp(-dt * 12));
    const loose = Math.min(1, (right + left) * 0.6);
    const decel = v.brakingLightsOn ? clamp01(-v.weightTransfer.longG) : 0;
    const slide = clamp01((load - 2.12) * 0.37);
    const play = clamp01(v.speedMs / 13);
    this.side.setTargetAtTime((back ? -1 : 1) * Math.tanh(right - left), at, 0.01);
    this.filter.setTargetAtTime(184 + this.mass * 1600 + loose * 300 + slide * 550, at, 0.035);
    this.level.setTargetAtTime(
      this.mass * 0.62 + play * (loose * 0.44 + decel * 0.24 + slide * 0.14),
      at,
      0.009,
    );
    this.priority = this.mass > 0.23 || loose > 0.19;
  }
  silence(now: number) {
    this.level.setTargetAtTime(0, now, 0.006);
    this.mass = 0;
    this.priority = false;
  }
}
