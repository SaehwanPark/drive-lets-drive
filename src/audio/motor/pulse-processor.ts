import { Combustion } from './combustion';

// The DOM library types the main-thread node only.
declare const sampleRate: number;
declare class AudioWorkletProcessor {
  readonly port: MessagePort;
}
declare function registerProcessor(name: string, processor: typeof PulseProcessor): void;

class PulseProcessor extends AudioWorkletProcessor {
  static get parameterDescriptors() {
    return [
      { name: 'rpm', defaultValue: 850, automationRate: 'k-rate' },
      { name: 'load', defaultValue: 0, automationRate: 'k-rate' },
    ];
  }
  private readonly motor;
  private active = true;
  constructor(options: { processorOptions: { cylinders: number } }) {
    super();
    this.motor = new Combustion(sampleRate, options.processorOptions.cylinders);
    this.port.onmessage = () => {
      this.active = false;
    };
  }
  process(
    _inputs: Float32Array[][],
    outputs: Float32Array[][],
    params: Record<string, Float32Array>,
  ) {
    if (!this.active) return false;
    const dst = outputs[0]![0]!;
    const rpm = params.rpm![0]!,
      load = params.load![0]!;
    for (let i = 0; i < dst.length; i++) dst[i] = this.motor.sample(rpm, load);
    return true;
  }
}
registerProcessor('drive-pulses', PulseProcessor);
