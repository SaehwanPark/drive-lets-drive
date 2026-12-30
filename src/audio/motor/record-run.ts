import { clamp01 } from '../../shared/math';
import { rotor, air } from './electric';
import { RearShift } from './spur-drive';
import type { Flow, Axle } from './recovery';
import { FrontAndTurbine } from './separate-ers';

// The launch crank was revised. The final intervals have not been
// published. Our assumed four impulses in a 720 degree cycle arrive with
// small runner offsets. The two banks feed ONE turbine before the split.
export const crankEvents = [0, 90, 270, 540] as const;
export function v4Pulse() {
  const sine = new Array<number>(61).fill(0);
  const cosine = new Float32Array(sine.length);
  const gains = [1, 0.908, 0.948, 0.88],
    runner = [0, 4, -6, 3];
  for (let n = 1; n < sine.length; n++) {
    const theta = (n * Math.PI) / 360;
    let a = 0,
      b = 0;
    for (let i = 0; i < crankEvents.length; i++) {
      const front = theta * (crankEvents[i]! + runner[i]!);
      const rare = front + theta * (51 + 3 * (i % 2));
      const echo = front + theta * (117 + runner[i]!);
      a += gains[i]! * (Math.cos(front) - 0.61 * Math.cos(rare) + 0.183 * Math.cos(echo));
      b += gains[i]! * (Math.sin(front) - 0.61 * Math.sin(rare) + 0.183 * Math.sin(echo));
    }
    // Attenuate the high pressure orders through the turbine volute.
    const pass = 0.25 / (1 + (n / 13.1) ** 2);
    sine[n] = b * pass;
    cosine[n] = a * pass;
  }
  return { sine, cosine };
}
const event = v4Pulse();

// Each deck pipe has its own resonance and propagation to its own lip.
// Lengths between the volute and the visible ends are estimates.
function branch(ctx: BaseAudioContext, source: AudioNode, out: AudioNode, run: number, hz: number) {
  const delay = ctx.createDelay(0.01);
  delay.delayTime.value = run / 534;
  const wall = ctx.createBiquadFilter();
  wall.type = 'peaking';
  wall.frequency.value = hz;
  wall.Q.value = 1.39;
  const level = ctx.createGain();
  level.gain.value = 0.5;
  source.connect(delay).connect(wall).connect(level).connect(out);
  return wall;
}

export class RecordRun {
  private readonly shift = new RearShift();
  private readonly pressure;
  private readonly casing;
  private readonly clatter;
  private readonly gate;
  private readonly rasp;
  private readonly flutter;
  private readonly wash;
  private readonly collector;
  private readonly left;
  private readonly right;
  private readonly group;
  private readonly recovery;
  constructor(
    ctx: BaseAudioContext,
    front: AudioNode,
    bay: AudioNode,
    left: AudioNode,
    right: AudioNode,
    noise: AudioBuffer,
  ) {
    this.recovery = new FrontAndTurbine(ctx, front, bay, noise);
    this.collector = ctx.createGain();
    this.left = branch(ctx, this.collector, left, 0.868, 323);
    this.right = branch(ctx, this.collector, right, 0.931, 382);
    this.pressure = rotor(ctx, this.collector, event.sine, event.cosine);
    // Crank, cam and valve train behind the driver. Their low-order
    // rocking persists on the overrun when the turbine loses load.
    this.casing = rotor(
      ctx,
      bay,
      [
        0, 0.16, 1, 0.24, 0.61, 0.19, 0.29, 0.07, 0.668, 0.081, 0.135, 0.164, 0.317, 0.027, 0.082,
        0, 0.235, 0, 0.11, 0.047, 0.178, 0.017, 0.074, 0, 0.103,
      ],
    );
    this.rasp = air(ctx, this.collector, noise, 0.538, 1.68);
    this.clatter = air(ctx, bay, noise, 1.37, 1.67);
    this.gate = ctx.createGain();
    this.gate.gain.value = 0;
    this.pressure.source.connect(this.gate).connect(this.clatter.level);
    this.flutter = air(ctx, this.pressure.hz, noise, 1.97, 0.748);
    this.flutter.hz.value = 37;
    this.wash = air(ctx, this.collector.gain, noise, 0.73, 1.25);
    this.group = [this.pressure, this.casing, this.rasp, this.clatter, this.flutter, this.wash];
  }
  update(
    h: Flow,
    e: Axle,
    rpm: number,
    boost: number,
    speed: number,
    ratio: number,
    t: number,
    gear: number,
  ) {
    this.shift.update(gear, t);
    const { unload, blip } = this.shift;
    const idle = clamp01((3040 - rpm) / 1290);
    const load = Math.sqrt(clamp01(h.engineKW / 529.56));
    const turn = (rpm * ratio) / 120;
    const throttle = 1 - 0.77 * unload;
    this.pressure.hz.setTargetAtTime(turn, t, 0.008);
    this.pressure.level.setTargetAtTime(
      throttle * (0.119 + 0.21 * load + 0.135 * blip),
      t,
      unload ? 0.004 : 0.01,
    );
    this.casing.hz.setTargetAtTime(turn, t, 0.009);
    this.casing.level.setTargetAtTime(0.046 + 0.048 * load + 0.014 * idle + 0.033 * blip, t, 0.013);
    this.left.gain.setTargetAtTime(1.81 + 3.13 * load, t, 0.024);
    this.right.gain.setTargetAtTime(1.23 + 3.41 * load, t, 0.028);
    this.rasp.hz.setTargetAtTime(261 * ratio + 8.53 * turn, t, 0.014);
    this.rasp.level.setTargetAtTime(throttle * (0.049 + 0.164 * load + 0.092 * blip), t, 0.011);
    this.clatter.hz.setTargetAtTime(496 * ratio + 19.13 * turn, t, 0.021);
    this.clatter.level.setTargetAtTime(
      0.054 + 0.054 * load + 0.14 * unload + 0.086 * blip,
      t,
      0.013,
    );
    this.gate.gain.setTargetAtTime(0.21 + 0.239 * idle + 0.093 * load, t, 0.012);
    this.flutter.level.setTargetAtTime(11 + 12 * idle + 8 * load, t, 0.029);
    this.wash.hz.setTargetAtTime(91 * ratio + 2.26 * turn, t, 0.036);
    this.wash.level.setTargetAtTime(1.91 + 0.81 * idle - 0.39 * load, t, 0.033);
    // The front reduction never changes ratio with the rear transaxle.
    this.recovery.update(h, e, boost, speed, ratio, t);
  }
  get voices() {
    return this.group.length + this.recovery.voices;
  }
  dispose() {
    for (const { source } of this.group) {
      source.stop();
      source.disconnect();
    }
    this.gate.disconnect();
    this.collector.disconnect();
    this.recovery.dispose();
  }
}
