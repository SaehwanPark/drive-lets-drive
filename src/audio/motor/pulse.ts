import type { MountainSpec } from '../../shared/types';
import type { MotorControls, CombustionVoice } from './controls';

export async function registerMotor(ctx: BaseAudioContext) {
  const { default: url } = await import('./pulse-processor.ts?worker&url');
  await ctx.audioWorklet.addModule(url);
}

export class Pulse implements CombustionVoice {
  private readonly node;
  private readonly rpm;
  private readonly load;
  constructor(ctx: BaseAudioContext, output: AudioNode, spec: MountainSpec, failed: () => void) {
    const node = (this.node = new AudioWorkletNode(ctx, 'drive-pulses', {
      numberOfInputs: 0,
      numberOfOutputs: 1,
      outputChannelCount: [1],
      processorOptions: { cylinders: spec.cylinders },
    }));
    const parameters = new Map<string, AudioParam>();
    node.parameters.forEach((value, key) => parameters.set(key, value));
    this.rpm = parameters.get('rpm')!;
    this.load = parameters.get('load')!;
    node.onprocessorerror = failed;
    node.connect(output);
  }
  update(c: MotorControls, now: number) {
    this.rpm.setValueAtTime(c.rpm, now);
    this.load.setValueAtTime(c.load, now);
  }
  dispose() {
    this.node.onprocessorerror = null;
    this.node.port.postMessage(null);
    this.node.disconnect();
  }
}
