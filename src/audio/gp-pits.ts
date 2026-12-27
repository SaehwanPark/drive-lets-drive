import type { Track } from '../shared/circuit/track';
import type { VehicleSnapshot } from '../shared/types';
import type { DriveView } from '../shared/drive-view';
import { clamp, clamp01, yawFromQuat } from '../shared/math';

// Listener-side image of the garage wall. Sections follow the straight in
// world space. A car behind the building cannot excite its track-facing side.
export class PitFront {
  private readonly sections;
  pan = 0;
  gain = 0;
  range = 30;
  constructor({ points }: Track) {
    this.sections = [];
    for (let i = -20; i <= 46; i += 2)
      this.sections.push(points[(points.length + 2 * i) % points.length]!);
  }
  follow(
    v: Readonly<Pick<VehicleSnapshot, 'position' | 'rotation' | 'freelookYaw'>>,
    back: boolean,
  ) {
    const yaw = yawFromQuat(v.rotation) + (back ? Math.PI : v.freelookYaw);
    const x = Math.cos(yaw),
      z = -Math.sin(yaw);
    let total = 0,
      side = 0,
      range = 0;
    for (let i = 0; i < this.sections.length; i++) {
      const q = this.sections[i]!;
      const dx = q.x - v.position.x,
        dz = q.z - v.position.z;
      const cross = 29.2 - dx * q.rx - dz * q.rz;
      const along = dx * q.rz - dz * q.rx;
      if (cross < 4 || cross > 72 || Math.abs(along) > 69) continue;
      const w = clamp01(1 - Math.abs(along) / 69) ** 2;
      const distance = Math.hypot(
        q.x - v.position.x - 29.2 * q.rx,
        q.z - v.position.z - 29.2 * q.rz,
        4.3,
      );
      const strength = w * clamp01((72 - cross) / 43) ** 2;
      const direction = ((dx - 29.2 * q.rx) * x + (dz - 29.2 * q.rz) * z) / distance;
      side += strength * direction;
      range += strength * cross;
      total += strength;
    }
    this.pan = clamp(side / Math.max(0.0001, total), -1, 1);
    this.gain = clamp01(total / 3.51);
    if (total > 0.001) this.range = clamp(range / total, 9, 55);
  }
}

// Split the open pit counter from the glass gallery above it. Keep the dry
// signal in stereo and let only the reflection return from the facade.
export class PitSend {
  readonly input;
  readonly wet;
  private readonly taps;
  constructor(
    ctx: BaseAudioContext,
    out: AudioNode,
    private readonly strength: number,
  ) {
    this.input = ctx.createGain();
    this.input.connect(out);
    this.wet = ctx.createGain();
    this.wet.connect(out);
    const body = ctx.createBiquadFilter();
    body.type = 'highpass';
    body.frequency.value = 197;
    body.Q.value = -1;
    this.input.connect(body);
    this.taps = [-7.97, 1.1, 5.85].map((offset, i) => {
      const filter = ctx.createBiquadFilter();
      filter.type = 'lowpass';
      filter.frequency.value = [2380, 4590, 1550][i]!;
      filter.Q.value = -3;
      const delay = ctx.createDelay(0.44);
      delay.channelCount = 1;
      delay.channelCountMode = 'explicit';
      delay.delayTime.value = (2 * (30 + offset)) / 343;
      const pan = ctx.createStereoPanner();
      const amp = ctx.createGain();
      amp.gain.value = 0;
      body.connect(filter).connect(delay).connect(pan).connect(amp).connect(this.wet);
      return {
        offset,
        delay,
        amp,
        pan,
        level: [0.145, 0.181, 0.074][i]!,
        width: [0.86, 0.72, 0.44][i]!,
      };
    });
  }
  update(front: PitFront, t: number, view: DriveView) {
    const level = this.strength * front.gain * (view === 'cockpit' ? 0.55 : 1);
    for (let i = 0; i < this.taps.length; i++) {
      const tap = this.taps[i]!;
      const d = Math.max(2.1, front.range + tap.offset);
      tap.pan.pan.setTargetAtTime(front.pan * tap.width, t, 0.033);
      tap.delay.delayTime.setTargetAtTime((2 * d) / 343, t, 0.087);
      tap.amp.gain.setTargetAtTime(level * tap.level, t, 0.061);
    }
  }
  silence(t: number) {
    for (const tap of this.taps) tap.amp.gain.setTargetAtTime(0, t, 0.015);
  }
  dispose() {
    this.input.disconnect();
    this.wet.disconnect();
  }
}

export class PitReturns {
  readonly front;
  readonly driver;
  readonly rivals;
  constructor(ctx: BaseAudioContext, course: Track, engine: AudioNode, others: AudioNode) {
    this.front = new PitFront(course);
    this.driver = new PitSend(ctx, engine, 1);
    this.rivals = new PitSend(ctx, others, 0.68);
  }
  update(v: Readonly<VehicleSnapshot>, t: number, view: DriveView, back: boolean) {
    this.front.follow(v, back);
    this.driver.update(this.front, t, view);
    this.rivals.update(this.front, t, view);
  }
  silence(t: number) {
    this.driver.silence(t);
    this.rivals.silence(t);
  }
  dispose() {
    this.driver.dispose();
    this.rivals.dispose();
  }
}
