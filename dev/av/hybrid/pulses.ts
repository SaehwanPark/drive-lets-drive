import { clamp01 } from '../../../src/shared/math';
import { air } from '../../../src/audio/motor/electric';
import { Recovery, type Flow, type Axle } from '../../../src/audio/motor/recovery';

// Many staggered pressure fronts, each excited by a short decaying blast.
// The common speed carries both banks through the shift.
function exhaust(ctx: BaseAudioContext) {
  const hz = 48000,
    loop = ctx.createBuffer(1, hz, hz),
    d = loop.getChannelData(0);
  let state = 2105;
  function rand() {
    state = (Math.imul(1664525, state) + 1013904223) >>> 0;
    return state / 2147483648 - 1;
  }
  for (let i = 0; i < 180; i++) {
    const a = (i % 2 ? 0.67 : 1) * (0.93 + 0.12 * rand());
    const rise = Math.round((i * hz) / 180 + rand() * 3);
    for (let j = 0; j < 670; j++) {
      const t = j / hz,
        k = (rise + j + hz) % hz;
      const pulse = Math.sin(2 * Math.PI * 212 * t) * Math.exp(-460 * t);
      const rasp = (0.37 * Math.sin(2 * Math.PI * 916 * t) + 0.24 * rand()) * Math.exp(-920 * t);
      d[k] = d[k]! + a * (pulse + rasp);
    }
  }
  const avg = d.reduce((a, b) => a + b) / hz;
  for (let i = 0; i < hz; i++) d[i] = d[i]! - avg;
  return loop;
}
export class Pulses {
  private readonly note;
  private readonly wall;
  private readonly throat;
  private readonly pressure;
  private readonly rear;
  private readonly axle;
  constructor(
    ctx: BaseAudioContext,
    front: AudioNode,
    bay: AudioNode,
    rear: AudioNode,
    noise: AudioBuffer,
  ) {
    this.note = ctx.createBufferSource();
    this.note.buffer = exhaust(ctx);
    this.note.loop = true;
    this.pressure = ctx.createGain();
    this.pressure.gain.value = 0;
    this.wall = ctx.createBiquadFilter();
    this.wall.type = 'peaking';
    this.wall.frequency.value = 463;
    this.wall.Q.value = 1.2;
    this.wall.gain.value = 5.2;
    this.rear = ctx.createBiquadFilter();
    this.rear.type = 'lowpass';
    this.note.connect(this.pressure).connect(this.wall).connect(this.rear).connect(rear);
    this.note.start();
    this.throat = air(ctx, bay, noise, 1.29, 1.37);
    this.axle = new Recovery(ctx, front, bay, noise);
  }
  update(h: Flow, e: Axle, rpm: number, boost: number, speed: number, ratio: number, t: number) {
    const load = Math.sqrt(clamp01((h.engineKW + h.crankKW) / 542));
    this.note.playbackRate.setTargetAtTime((rpm / 3600) * ratio, t, 0.012);
    this.pressure.gain.setTargetAtTime(0.081 + 0.24 * load, t, 0.009);
    this.rear.frequency.setTargetAtTime((960 + rpm * 0.079 + 2330 * load) * ratio, t, 0.018);
    this.throat.hz.setTargetAtTime((157 + rpm * 0.049) * ratio, t, 0.02);
    this.throat.level.setTargetAtTime(0.042 + 0.24 * load, t, 0.019);
    this.axle.update(h, e, boost, speed, ratio, t);
  }
}
