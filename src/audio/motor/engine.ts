import type { MountainSpec } from '../../shared/types';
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
  private backup: Harmonics | undefined;
  private motor: Pulse | undefined;
  private request: Promise<void> | undefined;
  private release = Infinity;
  private closed = false;

  constructor(
    private readonly ctx: BaseAudioContext,
    output: AudioNode,
    spec: MountainSpec,
  ) {
    this.controls = new MotorControls(spec);
    this.dry = ctx.createGain();
    this.wet = ctx.createGain();
    this.wet.gain.value = 0;
    this.trim = ctx.createGain();
    this.dry.connect(this.trim).connect(output);
    this.wet.connect(output);
    this.backup = new Harmonics(ctx, this.dry, spec);
  }

  prepare() {
    if (this.motor || this.closed || !this.ctx.audioWorklet) return;
    return (this.request ??= registerMotor(this.ctx)
      .then(() => {
        if (this.closed) return;
        const { ctx, controls } = this;
        const motor = (this.motor = new Pulse(ctx, this.wet, controls.spec, () => this.recover()));
        const now = ctx.currentTime;
        motor.update(controls, now);
        this.release = overlap(this.dry.gain, this.wet.gain, now);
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
    measured(this.trim.gain, this.controls, now);
    dry.gain.cancelScheduledValues(0);
    wet.gain.cancelScheduledValues(0);
    dry.gain.setValueAtTime(1, now);
    wet.gain.setValueAtTime(0, now);
  }

  update(v: MotorState, now: number) {
    if (this.closed) return;
    this.controls.read(v);
    this.motor?.update(this.controls, now);
    if (this.backup) {
      if (this.ctx.currentTime >= this.release) {
        this.backup.dispose();
        this.backup = undefined;
      } else {
        this.backup.update(this.controls, now);
        measured(this.trim.gain, this.controls, now);
      }
    }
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
  }
}
