import type { MotorState } from './controls';
import { Resonance } from './combustion';

// Estimated snap of the magnetic latch and the lighter return to its stop.
// Synthesize the two magnesium paddles once and keep the image near centre.
function stroke(ctx: BaseAudioContext, side: number) {
  const rate = ctx.sampleRate;
  const buffer = ctx.createBuffer(2, Math.ceil(0.139 * rate), rate);
  const left = buffer.getChannelData(0);
  const right = buffer.getChannelData(1);
  const ring = new Resonance(rate, 3186 + 46 * side, 0.00253);
  const wheel = new Resonance(rate, 617, 0.00421);
  const tip = new Resonance(rate, 4965 - 107 * side, 0.0013);
  let seed = 14 + side;
  let friction = 0;
  const bounce = Math.round(rate * 0.0021);
  const back = Math.round(rate * 0.093);
  for (let i = 0; i < left.length; i++) {
    const j = i >= back ? i - back : i;
    const hit = (i >= back ? -0.54 : 1) * (j === 0 ? 1 : j === bounce ? -0.325 : 0);
    seed = (Math.imul(seed, 1664525) + 1013904223) | 0;
    friction = friction * 0.68 + 0.32 * (seed / 2147483648);
    const pressure = 0.058 * wheel.ring(hit) + 0.095 * ring.ring(hit) + 0.052 * tip.ring(hit);
    const contact = friction * Math.exp(-j / (0.00192 * rate)) * (i >= back ? 0.071 : 0.126);
    left[i] = (pressure + contact) * (1 - side * 0.19);
    right[i] = (pressure + contact) * (1 + side * 0.19);
  }
  return buffer;
}

export class MagneticPaddle {
  private time = -Infinity;
  private previous = 0;
  private readonly clips = new Map<number, AudioBuffer>();
  private readonly playing = new Set<AudioBufferSourceNode>();
  constructor(
    private readonly ctx: BaseAudioContext,
    private readonly output: AudioNode,
  ) {}

  update(v: Pick<MotorState, 'simTimeSec' | 'gear'>, cabin: boolean, now: number) {
    const dt = v.simTimeSec - this.time;
    const previous = this.previous;
    const side = v.gear - previous;
    this.previous = v.gear;
    this.time = v.simTimeSec;
    // Keep history in chase too, so entering the cockpit never replays a shift.
    if (!cabin || dt < 0 || dt > 0.29 || v.gear <= 0) {
      if (this.playing.size) this.dispose();
      return;
    }
    if (dt === 0 || previous <= 0 || Math.abs(side) !== 1) return;
    let buffer = this.clips.get(side);
    if (!buffer) {
      buffer = stroke(this.ctx, side);
      this.clips.set(side, buffer);
    }
    const player = this.ctx.createBufferSource();
    player.buffer = buffer;
    player.connect(this.output);
    this.playing.add(player);
    player.onended = () => {
      this.playing.delete(player);
      player.disconnect();
    };
    player.start(now + 0.029);
  }
  dispose() {
    for (const node of this.playing) {
      node.onended = null;
      node.stop();
      node.disconnect();
    }
    this.playing.clear();
  }
}
