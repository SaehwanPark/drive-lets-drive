import { clamp01 } from '../../shared/math';
import type { ElectricTelemetry } from '../../shared/types';

export type Shaft = Readonly<
  Pick<ElectricTelemetry, 'motorRpm' | 'motorKW' | 'regenKW' | 'opening'>
>;

// Angular orders, not cylinder samples. The low mesh tone comes through
// the housing. The inverter carries a fixed clock with rotating sidebands.
export function rotor(
  ctx: BaseAudioContext,
  out: AudioNode,
  spectrum: number[],
  inPhase?: Float32Array<ArrayBuffer>,
) {
  const source = ctx.createOscillator();
  const gain = ctx.createGain();
  source.setPeriodicWave(
    ctx.createPeriodicWave(
      inPhase ?? new Float32Array(spectrum.length),
      Float32Array.from(spectrum),
    ),
  );
  source.connect(gain).connect(out);
  gain.gain.value = 0;
  source.start();
  return { source, hz: source.frequency, level: gain.gain };
}
export function air(
  ctx: BaseAudioContext,
  out: AudioNode | AudioParam,
  noise: AudioBuffer,
  phase: number,
  q: number,
) {
  const source = ctx.createBufferSource(),
    band = ctx.createBiquadFilter(),
    gain = ctx.createGain();
  source.buffer = noise;
  source.loop = true;
  band.type = 'bandpass';
  band.Q.value = q;
  gain.gain.value = 0;
  source.connect(band).connect(gain);
  if ('setValueAtTime' in out) gain.connect(out);
  else gain.connect(out);
  source.start(0, phase);
  return { source, hz: band.frequency, level: gain.gain };
}

export class Winding {
  private readonly rotor;
  private readonly stator;
  private readonly rectifier;
  private readonly inverter;
  private readonly tyre;
  private readonly breeze;
  private readonly wake;
  private readonly sources;
  get voices() {
    return this.sources.length;
  }
  constructor(ctx: BaseAudioContext, front: AudioNode, rear: AudioNode, noise: AudioBuffer) {
    this.rotor = rotor(
      ctx,
      front,
      [0, 0.16, 0.23, 0.085, 1, 0.094, 0.03, 0.036, 0.43, 0, 0, 0, 0.106],
    );
    this.stator = rotor(
      ctx,
      rear,
      [0, 0.07, 0.13, 0.04, 0.55, 0.34, 0.13, 0.08, 1, 0.061, 0, 0.043, 0.34, 0, 0, 0, 0.092],
    );
    this.rectifier = rotor(
      ctx,
      front,
      [0, 0.081, 0.166, 0, 0.143, 0.263, 1, 0.094, 0, 0.057, 0, 0, 0.48],
    );
    this.inverter = rotor(ctx, rear, [0, 1, 0.155]);
    const depth = ctx.createGain();
    depth.gain.value = 169;
    this.stator.source.connect(depth).connect(this.inverter.hz);
    this.tyre = air(ctx, front, noise, 0.13, 1.06);
    this.breeze = air(ctx, front, noise, 1.163, 0.72);
    this.wake = air(ctx, rear, noise, 2.349, 0.91);
    this.sources = [
      this.rotor,
      this.stator,
      this.rectifier,
      this.inverter,
      this.tyre,
      this.breeze,
      this.wake,
    ];
  }
  update(e: Shaft, speed: number, ratio: number, t: number) {
    const shaft = (Math.max(0, e.motorRpm) / 60) * ratio;
    const drive = Math.sqrt(clamp01(e.motorKW / 500));
    const brake = clamp01(e.regenKW / 320);
    const roll = clamp01((speed - 0.35) / 3.2);
    const velocity = clamp01(speed / 77);
    const stream = velocity * velocity * (1 - e.opening * 0.21);
    this.rotor.hz.setTargetAtTime(shaft, t, 0.014);
    this.stator.hz.setTargetAtTime(shaft, t, 0.017);
    this.rectifier.hz.setTargetAtTime(shaft, t, 0.011);
    this.inverter.hz.setTargetAtTime(3170 * ratio + 1.14 * shaft, t, 0.024);
    this.rotor.level.setTargetAtTime(roll * (0.009 + drive * 0.048), t, 0.026);
    this.stator.level.setTargetAtTime(roll * (0.005 + drive * 0.022), t, 0.018);
    this.rectifier.level.setTargetAtTime(roll * 0.054 * brake, t, 0.023);
    this.inverter.level.setTargetAtTime(roll * (0.0015 + 0.0037 * drive + 0.005 * brake), t, 0.021);
    this.tyre.hz.setTargetAtTime((118 + speed * 3.3) * ratio, t, 0.032);
    this.breeze.hz.setTargetAtTime((790 + speed * 16) * ratio, t, 0.05);
    this.wake.hz.setTargetAtTime((256 + speed * 6.2) * ratio, t, 0.048);
    this.tyre.level.setTargetAtTime(
      roll * (0.091 + 0.276 * Math.sqrt(velocity) + 0.054 * brake),
      t,
      0.025,
    );
    this.breeze.level.setTargetAtTime(roll * (0.024 + stream * 0.142), t, 0.053);
    this.wake.level.setTargetAtTime(roll * (0.04 + 0.36 * stream + 0.08 * brake), t, 0.043);
  }
  dispose() {
    for (const { source } of this.sources) {
      source.stop();
      source.disconnect();
    }
  }
}

// Open space around the descending recovery order as the inlet roar falls away.
export class Aperture extends Winding {
  private readonly shell;
  private readonly intake;
  constructor(ctx: BaseAudioContext, front: AudioNode, rear: AudioNode, noise: AudioBuffer) {
    const edge = ctx.createBiquadFilter(),
      duct = ctx.createBiquadFilter();
    edge.type = duct.type = 'peaking';
    edge.Q.value = 1.12;
    duct.Q.value = 0.92;
    edge.connect(front);
    duct.connect(rear);
    super(ctx, edge, duct, noise);
    this.shell = edge;
    this.intake = duct;
  }
  override update(e: Shaft, speed: number, ratio: number, t: number) {
    super.update(e, speed, ratio, t);
    const regen = Math.sqrt(clamp01(e.regenKW / 320));
    this.shell.frequency.setTargetAtTime(Math.max(90, (e.motorRpm / 10) * ratio), t, 0.016);
    this.shell.gain.setTargetAtTime(7 * regen, t, 0.016);
    this.intake.frequency.setTargetAtTime(530 + 6 * speed, t, 0.032);
    this.intake.gain.setTargetAtTime(-5 * regen, t, 0.03);
  }
}
