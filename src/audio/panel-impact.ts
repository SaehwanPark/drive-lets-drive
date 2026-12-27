import type { CollisionEvent } from '../shared/types';
import { clamp01 } from '../shared/math';

// Excite the recorded body shell with a one-sample pulse, leaving the dry
// mechanical cue available during load or if the sound is unavailable.
export class PanelImpact {
  private readonly request = new AbortController();
  private readonly pulse;
  private readonly gate;
  private length = 0;
  readonly ready: Promise<void>;
  constructor(
    private readonly ctx: BaseAudioContext,
    out: AudioNode,
  ) {
    const trigger = ctx.createConstantSource();
    this.pulse = trigger.offset;
    this.pulse.value = 0;
    const level = ctx.createGain();
    level.gain.value = 0;
    this.gate = level.gain;
    const panel = ctx.createConvolver();
    panel.normalize = false;
    trigger.connect(panel).connect(level).connect(out);
    trigger.start();
    this.ready = this.load(panel).catch(() => {});
  }
  private async load(panel: ConvolverNode) {
    const { signal } = this.request;
    const response = await fetch(new URL('audio/circuit-impact.ogg', document.baseURI), { signal });
    if (!response.ok) return;
    const buffer = await this.ctx.decodeAudioData(await response.arrayBuffer());
    if (signal.aborted) return;
    panel.buffer = buffer;
    this.length = buffer.duration;
  }
  get loaded() {
    return this.length > 0;
  }
  strike(e: Readonly<CollisionEvent>, now: number) {
    if (!this.loaded || e.targetKind === 'cone' || e.targetKind === 'ground' || e.impulseNs < 630)
      return;
    const rate = this.ctx.sampleRate;
    const p = Math.round((now + 0.003) * rate) - 0.5;
    const gain = (e.targetKind === 'npc' ? 0.82 : 0.68) * Math.sqrt(clamp01(e.impulseNs / 6800));
    this.gate.setTargetAtTime(1, now, 0.0009);
    this.pulse.setValueAtTime(gain, p / rate);
    this.pulse.setValueAtTime(0, (p + 1) / rate);
  }
  silence(t: number) {
    this.pulse.cancelScheduledValues(t);
    this.pulse.setValueAtTime(0, t);
    this.gate.cancelScheduledValues(t);
    this.gate.setTargetAtTime(0, t, 0.003);
  }
  dispose() {
    this.request.abort();
  }
}
