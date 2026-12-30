import { clamp01 } from '../../shared/math';
import { air, rotor } from './electric';
import type { Flow, Axle } from './recovery';

// The V4 drives the rear only. A front machine also returns energy
// under braking. The other generator has its own exhaust turbine,
// unlike an electrically assisted compressor on the main turbo shaft.
export class ExhaustHarvest {
  private last = -Infinity;
  private pressure = 0;
  release = 0;
  spindle = 0;
  turbine = 0;
  assist = 0;
  brake = 0;
  intake = 0;
  harvest = 0;
  read(h: Flow, e: Axle, boost: number, t: number) {
    this.assist = Math.sqrt(clamp01(h.frontKW / 323.62));
    this.brake = Math.sqrt(clamp01(e.regenKW / 360));
    this.harvest = Math.sqrt(clamp01(h.generatorKW / 50));
    this.spindle = Math.abs(e.motorRpm) / 60;
    // No tachometer for either turbine. Load implies a speed, with
    // a separate coast and whistle envelope on each gas path.
    const pressure = clamp01(boost);
    if (t < this.last || t - this.last > 0.29) {
      this.pressure = pressure;
      this.release = 0;
    }
    this.release = clamp01(
      this.release * Math.exp(-Math.max(0, t - this.last) / 0.096) +
        Math.max(0, this.pressure - pressure),
    );
    this.last = t;
    this.pressure = pressure;
    this.intake = 461 + 1062 * pressure;
    this.turbine = (34700 + 91200 * this.harvest) / 60;
  }
}
export class FrontAndTurbine {
  private readonly clock = new ExhaustHarvest();
  private readonly field;
  private readonly braking;
  private readonly casing;
  private readonly impeller;
  private readonly recovery;
  private readonly rub;
  private readonly screen;
  private readonly group;
  constructor(ctx: BaseAudioContext, front: AudioNode, bay: AudioNode, noise: AudioBuffer) {
    const cover = ctx.createBiquadFilter();
    cover.type = 'lowpass';
    cover.Q.value = -2.7;
    cover.connect(front);
    this.screen = cover;
    this.field = rotor(
      ctx,
      cover,
      [0, 0.159, 0.364, 0.065, 1, 0.112, 0.134, 0.073, 0.311, 0.049, 0.098, 0, 0.076],
    );
    this.braking = rotor(ctx, cover, [0, 0.31, 1, 0.088, 0.34, 0.089, 0.438, 0, 0.182]);
    this.casing = air(ctx, front, noise, 0.121, 2.29);
    this.impeller = air(ctx, bay, noise, 0.912, 2.13);
    this.recovery = air(ctx, bay, noise, 1.813, 8.37);
    this.rub = air(ctx, front, noise, 1.57, 0.86);
    this.group = [this.field, this.braking, this.casing, this.impeller, this.recovery, this.rub];
  }
  update(h: Flow, e: Axle, boost: number, speed: number, ratio: number, t: number) {
    this.clock.read(h, e, boost, t);
    const { spindle, assist, brake, turbine, intake, release, harvest } = this.clock;
    const roll = clamp01((speed - 0.13) / 2.98);
    const hz = spindle * ratio;
    this.field.hz.setTargetAtTime(hz, t, 0.011);
    this.field.level.setTargetAtTime(roll * (0.006 + 0.064 * assist), t, 0.015);
    this.braking.hz.setTargetAtTime(hz, t, 0.013);
    this.braking.level.setTargetAtTime(roll * 0.039 * brake, t, 0.012);
    this.screen.frequency.setTargetAtTime(4330 - 2510 * brake, t, 0.024);
    this.casing.hz.setTargetAtTime(198 * ratio + 1.48 * hz, t, 0.029);
    const flap = clamp01(h.ventRad / 0.105) * clamp01(speed / 82) ** 2;
    this.casing.level.setTargetAtTime(
      roll * (0.039 + 0.053 * assist + 0.085 * brake + 0.074 * flap),
      t,
      0.023,
    );
    this.impeller.hz.setTargetAtTime(intake * ratio, t, 0.049);
    this.impeller.level.setTargetAtTime(0.106 * boost + 0.191 * release, t, 0.022);
    this.recovery.hz.setTargetAtTime(turbine * ratio, t, harvest > 0 ? 0.069 : 0.124);
    this.recovery.level.setTargetAtTime(0.191 * harvest, t, harvest > 0 ? 0.047 : 0.117);
    this.rub.hz.setTargetAtTime((368 + 4.63 * speed) * ratio, t, 0.019);
    this.rub.level.setTargetAtTime(0.199 * roll * brake, t, 0.018);
  }
  get voices() {
    return this.group.length;
  }
  dispose() {
    this.screen.disconnect();
    for (const { source } of this.group) {
      source.stop();
      source.disconnect();
    }
  }
}
