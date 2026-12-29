import { SR20 } from './sr20';
import { JZ } from './jz';
import { Collector } from './collector';
import { EJ257 } from './ej257';
import { EA888 } from './ea888';
import { HatchFour } from './tailpipe';
import { VariableTurbines } from './vtg';
import { SixThrottle } from './six-throttle';
import { M64 } from './m64';
import { PressureRipples } from './pressure-ripples';
import { Plenum } from './plenum';
import { TwinScroll } from './twin-scroll';
import { MA103 } from './ma103';
import { Boxer } from './boxer';
import { RB26 } from './rb26';
import { CrossChamber } from './cross-chamber';
import { Modes } from './six';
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
      { name: 'charge', defaultValue: 0, automationRate: 'k-rate' },
      { name: 'relief', defaultValue: 0, automationRate: 'k-rate' },
      { name: 'bend', defaultValue: 0, minValue: 0, maxValue: 1, automationRate: 'k-rate' },
    ];
  }
  private readonly motor;
  private readonly pair;
  private readonly rb26;
  private mix = -1;
  private active = true;
  constructor(options: {
    processorOptions: {
      id?: string;
      cylinders: number;
      mid?: boolean;
      engine?: string;
      induction?: string;
    };
  }) {
    super();
    const { id, mid, cylinders, engine, induction } = options.processorOptions;
    if (mid === undefined) this.motor = new Combustion(sampleRate, cylinders);
    else if (id === 'fr_coupe') this.pair = new SR20(sampleRate);
    else if (id === 'fr_grand') this.pair = new JZ(sampleRate);
    else if (id === 'nsx') this.pair = new CrossChamber(sampleRate);
    else if (id === 'ff_compact') this.pair = new HatchFour(sampleRate);
    else if (id === 'ff_exec') this.pair = new Collector(sampleRate);
    else if (id === 'awd_hatch') this.pair = new EA888(sampleRate);
    else if (id === 'rr_classic') this.pair = new M64(sampleRate);
    else if (id === 'awd_rally') this.pair = new EJ257(sampleRate);
    else if (id === 'rr_targa') this.pair = new MA103(sampleRate);
    else if (id === 'gt2') this.pair = new VariableTurbines(sampleRate);
    else if (id === 'gt3') this.pair = new SixThrottle(sampleRate);
    else if (engine === 'boxer6')
      this.pair = new PressureRipples(sampleRate, induction === 'twin-turbo');
    else if (engine === 'boxer4') this.pair = new Boxer(sampleRate);
    else if (engine === 'inline4' && induction === 'turbo') this.pair = new TwinScroll(sampleRate);
    else if (engine === 'inline4' && induction === 'natural') this.pair = new Plenum(sampleRate);
    else this.pair = new Modes(sampleRate, mid);
    if (mid !== undefined && id === 'r32') this.rb26 = new RB26(sampleRate);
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
    if (this.pair) {
      const tail = outputs[0]![1]!;
      const charge = params.charge![0]!,
        relief = params.relief![0]!;
      const amount = params.bend![0]!;
      if (this.mix < 0) this.mix = amount;
      for (let i = 0; i < dst.length; i++) {
        this.pair.sample(rpm, load, charge, relief);
        const second = this.rb26;
        if (second && (amount > 0 || this.mix > 0)) {
          second.sample(rpm, load, charge, relief);
          const delta = Math.max(-58 / sampleRate, Math.min(58 / sampleRate, amount - this.mix));
          this.mix += delta;
          dst[i] = (1 - this.mix) * this.pair.engine + this.mix * second.engine;
          tail[i] = (1 - this.mix) * this.pair.exhaust + this.mix * second.exhaust;
        } else {
          dst[i] = this.pair.engine;
          tail[i] = this.pair.exhaust;
        }
      }
    } else for (let i = 0; i < dst.length; i++) dst[i] = this.motor!.sample(rpm, load);
    return true;
  }
}
registerProcessor('drive-pulses', PulseProcessor);
