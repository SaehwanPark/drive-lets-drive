import type { MotorSpec } from './spec';
import { MotorControls, type MotorState } from './controls';
import { overlap } from './crossfade';
import { Harmonics } from './harmonics';
import { measured } from './trim';
import { Pulse, registerMotor } from './pulse';

// No request stands between the player and a running engine. Only successful
// attachment moves the gain. A retry during a load shares the same promise.
export class StrokeEngine {
  private readonly controls;
  private readonly dry;
  private readonly trim;
  private readonly wet;
  private readonly split;
  private backup: Harmonics | undefined;
  private motor: Pulse | undefined;
  private request: Promise<void> | undefined;
  private release = Infinity;
  private closed = false;
  private bend = 0;

  constructor(
    private readonly ctx: BaseAudioContext,
    output: AudioNode,
    spec: MotorSpec,
    tail?: AudioNode,
  ) {
    this.controls = new MotorControls(spec);
    this.dry = ctx.createGain();
    this.wet = ctx.createGain();
    this.wet.gain.value = 0;
    this.trim = ctx.createGain();
    this.dry.connect(this.trim);
    if (tail) {
      // First channel is the block, second is the outlet. A missing worklet
      // retains a quieter copy of the native wave at each physical source.
      this.split = ctx.createChannelSplitter(2);
      this.wet.connect(this.split);
      this.split.connect(output, 0);
      this.split.connect(tail, 1);
      const shared = ctx.createGain();
      shared.gain.value = 0.56;
      this.trim.connect(shared);
      shared.connect(tail);
      shared.connect(output);
    } else {
      this.trim.connect(output);
      this.wet.connect(output);
    }
    this.backup = new Harmonics(ctx, this.dry, spec);
  }

  prepare() {
    if (this.motor || this.closed || !this.ctx.audioWorklet) return;
    return (this.request ??= registerMotor(this.ctx)
      .then(() => {
        if (this.closed) return;
        const { ctx, controls } = this;
        const motor = (this.motor = new Pulse(
          ctx,
          this.wet,
          controls.spec,
          () => this.recover(),
          !!this.split,
        ));
        const now = ctx.currentTime;
        motor.update(controls, now, this.bend);
        this.release = overlap(this.dry.gain, this.wet.gain, now, 0.086 + this.bend * 0.127);
      })
      .catch(() => this.recover())
      .finally(() => {
        this.request = undefined;
      }));
  }

  private recover() {
    if (this.closed) return;
    this.motor?.dispose();
    this.motor = undefined;
    this.release = Infinity;
    const { ctx, dry, wet } = this;
    this.backup ??= new Harmonics(ctx, dry, this.controls.spec);
    const now = ctx.currentTime;
    this.backup.update(this.controls, now);
    measured(this.trim.gain, this.controls, now, this.bend);
    dry.gain.cancelScheduledValues(0);
    wet.gain.cancelScheduledValues(0);
    dry.gain.setValueAtTime(1, now);
    wet.gain.setValueAtTime(0, now);
  }

  update(v: MotorState, now: number, pitch = 1, bend = 0) {
    if (this.closed) return;
    this.controls.read(v);
    // Only the listener hears relative motion. Never spool the turbo from Doppler.
    this.controls.rpm *= pitch;
    this.bend = bend;
    this.motor?.update(this.controls, now, bend);
    if (this.backup) {
      if (this.ctx.currentTime >= this.release) {
        this.backup.dispose();
        this.backup = undefined;
      } else {
        this.backup.update(this.controls, now);
        measured(this.trim.gain, this.controls, now, this.bend);
      }
    }
  }
  get voices() {
    return (this.motor ? 1 : 0) + (this.backup ? 4 : 0);
  }
  dispose() {
    this.closed = true;
    this.motor?.dispose();
    this.backup?.dispose();
    this.motor = undefined;
    this.backup = undefined;
    this.dry.disconnect();
    this.trim.disconnect();
    this.wet.disconnect();
    this.split?.disconnect();
  }
}
