// Two approaches to the masking of recovery at speed.
import { Winding, type Shaft } from '../../../src/audio/motor/electric';
import { clamp01 } from '../../../src/shared/math';

export class Slots extends Winding {
  private readonly housing;
  private readonly strength;
  constructor(ctx: BaseAudioContext, front: AudioNode, rear: AudioNode, noise: AudioBuffer) {
    super(ctx, front, rear, noise);
    const tone = ctx.createOscillator();
    tone.setPeriodicWave(
      ctx.createPeriodicWave(
        new Float32Array(14),
        Float32Array.from([
          0, 0.1, 0.43, 0.06, 0.2, 0.24, 1, 0.22, 0.26, 0, 0.18, 0.1, 0.41, 0.028,
        ]),
      ),
    );
    const amp = ctx.createGain();
    amp.gain.value = 0;
    tone.connect(amp).connect(rear);
    this.strength = amp.gain;
    this.housing = tone;
    tone.start();
  }
  override update(e: Shaft, speed: number, ratio: number, t: number) {
    super.update(e, speed, ratio, t);
    this.housing.frequency.setTargetAtTime((Math.max(0, e.motorRpm) / 60) * ratio, t, 0.019);
    this.strength.setTargetAtTime(
      0.048 * Math.sqrt(clamp01(e.regenKW / 320)) * clamp01((speed - 0.3) / 4),
      t,
      0.014,
    );
  }
  override dispose() {
    this.housing.stop();
    this.housing.disconnect();
    super.dispose();
  }
}
