import type { ElectricTelemetry, HybridTelemetry } from '../../shared/types';
import { clamp01 } from '../../shared/math';
import { rotor, air } from './electric';

export type Flow = Readonly<
  Pick<
    HybridTelemetry,
    'frontKW' | 'crankKW' | 'generatorKW' | 'compressorKW' | 'engineKW' | 'ventRad'
  >
>;
export type Axle = Readonly<Pick<ElectricTelemetry, 'motorRpm' | 'regenKW'>>;

// Electrical order and inverter ripple stay in continuous phase when the
// rear transaxle unloads. The energy recovery system whistles through air,
// not a second oscillator locked to the crank.
export class Recovery {
  private readonly shaft;
  private readonly charge;
  private readonly spool;
  private readonly relief;
  private readonly casing;
  private readonly sources;
  private pressure = 0;
  private cut = 0;

  constructor(ctx: BaseAudioContext, front: AudioNode, bay: AudioNode, noise: AudioBuffer) {
    this.shaft = rotor(ctx, front, [0, 0.24, 1, 0.17, 0.31, 0.045, 0.13, 0, 0.045]);
    this.charge = rotor(ctx, front, [0, 0.064, 0.22, 0, 0.31, 0.025, 1, 0.11, 0.13]);
    this.spool = air(ctx, bay, noise, 0.216, 5.7);
    this.relief = air(ctx, bay, noise, 0.87, 1.24);
    this.casing = air(ctx, front, noise, 2.11, 1.58);
    this.sources = [this.shaft, this.charge, this.spool, this.relief, this.casing];
  }
  get voices() {
    return this.sources.length;
  }
  update(h: Flow, e: Axle, boost: number, speed: number, ratio: number, t: number) {
    const shaft = (Math.abs(e.motorRpm) / 60) * ratio;
    const powered = Math.sqrt(clamp01(h.frontKW / 240));
    const roll = clamp01((speed - 0.16) / 2.4);
    const brake = Math.sqrt(clamp01(e.regenKW / 240));
    const vents = clamp01(h.ventRad / 0.49);
    const stream = vents * clamp01(speed / 76) ** 2;
    const pump = clamp01(h.compressorKW / 32),
      harvest = clamp01(h.generatorKW / 90);
    // No turbine tachometer in the snapshot. Estimate the split shaft
    // from compressor draw and recovery within the 100,000 rpm limit.
    const spool = clamp01(boost * 0.91 + 0.09 * harvest + 0.32 * pump);
    const turbo = (100000 / 60) * (0.186 + 0.814 * spool);
    if (t < this.pressureTime || t - this.pressureTime > 0.29) {
      this.cut = 0;
      this.pressure = spool;
    }
    this.cut = Math.min(
      1,
      this.cut * Math.exp(-Math.max(0, t - this.pressureTime) / 0.12) +
        Math.max(0, this.pressure - spool),
    );
    this.pressure = spool;
    this.pressureTime = t;
    this.shaft.hz.setTargetAtTime(shaft, t, 0.012);
    this.charge.hz.setTargetAtTime(shaft, t, 0.012);
    this.shaft.level.setTargetAtTime(roll * (0.005 + 0.034 * powered + 0.021 * brake), t, 0.019);
    this.charge.level.setTargetAtTime(roll * (0.005 * powered + 0.029 * brake), t, 0.021);
    this.casing.hz.setTargetAtTime((194 + 125 * stream) * ratio + 1.47 * shaft, t, 0.03);
    this.casing.level.setTargetAtTime(
      roll * (0.037 + 0.105 * brake + 0.041 * powered + 0.096 * stream),
      t,
      0.022,
    );
    this.spool.hz.setTargetAtTime(turbo * ratio, t, pump > 0 ? 0.026 : 0.083);
    this.spool.level.setTargetAtTime(0.109 * spool + 0.074 * harvest + 0.138 * pump, t, 0.047);
    this.relief.hz.setTargetAtTime((732 + 1.14 * turbo) * ratio, t, 0.055);
    this.relief.level.setTargetAtTime(0.033 * spool + 0.153 * this.cut, t, 0.021);
  }
  private pressureTime = 0;
  dispose() {
    for (const { source } of this.sources) {
      source.stop();
      source.disconnect();
    }
  }
}
