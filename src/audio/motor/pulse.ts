import type { MotorSpec } from './spec';
import type { MotorControls, CombustionVoice } from './controls';

// Registration belongs to the context. A retry after an HTTP failure must
// also escape the worklet's cached failed module for that URL.
const pending = new WeakMap<BaseAudioContext, Promise<void>>();
const attempts = new WeakMap<BaseAudioContext, number>();

async function load(ctx: BaseAudioContext) {
  const { default: href } = await import('./pulse-processor.ts?worker&url');
  const url = new URL(href, document.baseURI);
  const retry = attempts.get(ctx) ?? 0;
  if (retry) url.searchParams.set('attempt', String(retry));
  await ctx.audioWorklet.addModule(url.href);
}

export function registerMotor(ctx: BaseAudioContext) {
  const cached = pending.get(ctx);
  if (cached) return cached;
  const task = load(ctx).catch((error: unknown) => {
    pending.delete(ctx);
    attempts.set(ctx, (attempts.get(ctx) ?? 0) + 1);
    throw error;
  });
  pending.set(ctx, task);
  return task;
}

export class Pulse implements CombustionVoice {
  private readonly node;
  private readonly rpm;
  private readonly load;
  private readonly charge;
  private readonly relief;
  private readonly bend;
  constructor(
    ctx: BaseAudioContext,
    output: AudioNode,
    spec: MotorSpec,
    failed: () => void,
    separate = false,
  ) {
    const node = (this.node = new AudioWorkletNode(ctx, 'drive-pulses', {
      numberOfInputs: 0,
      numberOfOutputs: 1,
      outputChannelCount: [separate ? 2 : 1],
      processorOptions: {
        cylinders: spec.cylinders,
        ...(separate
          ? {
              id: spec.id,
              mid: spec.position === 'mid',
              engine: spec.engine,
              induction: spec.induction,
            }
          : {}),
      },
    }));
    const parameters = new Map<string, AudioParam>();
    node.parameters.forEach((value, key) => parameters.set(key, value));
    this.rpm = parameters.get('rpm')!;
    this.load = parameters.get('load')!;
    this.charge = parameters.get('charge')!;
    this.relief = parameters.get('relief')!;
    this.bend = separate && spec.id === 'r32' ? parameters.get('bend') : undefined;
    node.onprocessorerror = failed;
    node.connect(output);
  }
  update(c: MotorControls, now: number, bend = 0) {
    this.rpm.setValueAtTime(c.rpm, now);
    this.load.setValueAtTime(c.load, now);
    this.charge.setValueAtTime(c.charge, now);
    this.relief.setValueAtTime(c.relief, now);
    this.bend?.setValueAtTime(bend, now);
  }
  dispose() {
    this.node.onprocessorerror = null;
    this.node.port.postMessage(null);
    this.node.disconnect();
  }
}
