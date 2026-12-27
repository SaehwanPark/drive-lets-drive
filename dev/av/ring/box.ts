import { JointCrossings } from '../../../src/audio/slab-joints';
import type { VehicleSnapshot } from '../../../src/shared/types';
import type { Track } from '../../../src/shared/circuit/track';

// A single resonance in the cabin rather than individual suspension taps.
export class Chamber {
  readonly pickup: JointCrossings;
  private readonly bed;
  private readonly chime;
  constructor(ctx: BaseAudioContext, rolling: AudioNode, out: AudioNode, track: Track) {
    this.pickup = new JointCrossings(track);
    const band = (frequency: number, q: number) => {
      const filter = ctx.createBiquadFilter(),
        gain = ctx.createGain();
      filter.type = 'bandpass';
      filter.frequency.value = frequency;
      filter.Q.value = q;
      gain.gain.value = 0;
      rolling.connect(filter).connect(gain).connect(out);
      return gain.gain;
    };
    this.bed = band(93, 1.32);
    this.chime = band(372, 3.24);
  }
  silence(t: number) {
    this.bed.setTargetAtTime(0, t, 0.003);
    this.chime.setTargetAtTime(0, t, 0.003);
    this.pickup.reset();
  }
  update(v: Readonly<VehicleSnapshot>, t: number) {
    this.pickup.follow(v);
    const top = Math.max(...this.pickup.pressure);
    if (top === 0) return;
    this.bed.setTargetAtTime(top * 0.92, t, 0.006);
    this.bed.setTargetAtTime(0, t + 0.016, 0.043);
    this.chime.setTargetAtTime(top * 0.24, t, 0.004);
    this.chime.setTargetAtTime(0, t + 0.011, 0.032);
  }
}
