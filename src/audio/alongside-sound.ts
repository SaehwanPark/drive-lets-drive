import type { Alongside } from '../shared/circuit/race';

type Side = NonNullable<Alongside>;

// A short downward sweep, distinct from the rising, centred rolling start.
// The far ear hears a quieter, slightly later copy. For a simultaneous
// entry, spread the two sweeps so they don't fuse into one central tone.
function pulse(ctx: BaseAudioContext, side: Side) {
  const rate = ctx.sampleRate;
  const buffer = ctx.createBuffer(2, Math.round(0.12 * rate), rate);
  for (let ear = 0; ear < 2; ear++) {
    const out = buffer.getChannelData(ear);
    const both = side === 'both';
    const far = !both && side !== (ear ? 'right' : 'left');
    const delay = far ? 0.00032 : 0;
    const gain = both ? 0.22 : far ? 0.07 : 0.31;
    const pitch = both ? (ear ? 1.04 : 0.96) : 1;
    for (let i = 0; i < out.length; i++) {
      const t = i / rate - delay;
      if (t <= 0) continue;
      const phase = 2 * Math.PI * pitch * (1080 * t + 32 * (1 - Math.exp(-32 * t)));
      const edge = Math.min(1, t / 0.004, (0.12 - t) / 0.018);
      out[i] = gain * edge * Math.exp(-18 * t) * Math.sin(phase);
    }
  }
  return buffer;
}

export class AlongsideSound {
  private readonly pulses: Partial<Record<Side, AudioBuffer>> = {};
  private readonly active = new Set<AudioBufferSourceNode>();

  constructor(private readonly output: AudioNode) {}

  play(side: Side) {
    const ctx = this.output.context;
    const source = ctx.createBufferSource();
    source.buffer = this.pulses[side] ??= pulse(ctx, side);
    source.connect(this.output);
    this.active.add(source);
    source.onended = () => this.active.delete(source);
    source.start();
  }

  clear() {
    for (const source of this.active) source.stop();
    this.active.clear();
  }
}
