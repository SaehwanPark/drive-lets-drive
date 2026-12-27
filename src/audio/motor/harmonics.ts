import { pairs } from './six-wave';
import { bank } from './bank';
import { pathPhase } from './path-phase';
import { flows } from './flows';
import type { MotorControls, CombustionVoice } from './controls';
import type { MotorSpec } from './spec';

// One fundamental spans two revolutions. Each periodic wave has its own
// harmonic envelope, including the half-orders between exhaust pulses.
function voice(ctx: BaseAudioContext, into: AudioNode, spec: MotorSpec, part: number) {
  const re = new Float32Array(193),
    im = new Float32Array(193);
  const count = spec.cylinders;
  const center = [0.85, 2.4, 6.8, 0.55][part]!;
  const width = [3.1, 3.8, 6, 2.1][part]!;
  if (spec.engine === 'boxer6') pairs(re, im, part, spec.induction === 'twin-turbo');
  else if (spec.engine === 'boxer4') flows(re, im, part);
  else if (spec.engine === 'inline4' && spec.induction === 'turbo') pathPhase(re, im, part);
  else if (spec.engine === 'inline4' && spec.induction === 'natural') bank(re, im, part);
  else
    for (let order = 1; order < re.length; order++) {
      const spread = (order / count - center) / width;
      const magnitude =
        Math.exp(-spread * spread) *
        (order % count === 0 ? 1 : order % (count / 2) === 0 ? 0.32 : 0.09);
      const phase = order * (0.81 + part * 0.47) + Math.sin(order * 3.55);
      im[order] = Math.sin(phase) * magnitude;
      re[order] = Math.cos(phase) * magnitude;
    }
  const source = ctx.createOscillator();
  source.setPeriodicWave(ctx.createPeriodicWave(re, im));
  const filter = ctx.createBiquadFilter();
  filter.type = 'lowpass';
  filter.Q.value = 1.1;
  filter.frequency.value = [790, 2010, 3800, 460][part]!;
  const gate = ctx.createGain();
  gate.gain.value = 0;
  source.connect(filter).connect(gate).connect(into);
  return { source, gain: gate.gain };
}

export class Harmonics implements CombustionVoice {
  private readonly parts;
  constructor(ctx: BaseAudioContext, output: AudioNode, spec: MotorSpec) {
    this.parts = [0, 1, 2, 3].map((i) => voice(ctx, output, spec, i));
    const now = ctx.currentTime;
    for (const p of this.parts) p.source.start(now);
  }
  update(c: MotorControls, now: number) {
    const demand = c.load;
    for (let i = 0; i < 4; i++) {
      const p = this.parts[i]!;
      p.source.frequency.setTargetAtTime(c.rpm / 120, now, 0.008);
      const level =
        i === 0
          ? 0.21 + 0.28 * demand
          : i === 1
            ? demand * 0.26
            : i === 2
              ? 0.082
              : 0.238 * (1 - demand);
      p.gain.setTargetAtTime(level, now, i === 1 ? 0.008 : 0.014);
    }
  }
  dispose() {
    for (const p of this.parts) {
      p.source.stop();
      p.source.disconnect();
    }
  }
}
