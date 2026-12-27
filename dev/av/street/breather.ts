import { Crossflow } from '../../../src/audio/motor/crossflow';
import { Impeller } from '../../../src/audio/motor/impeller';

// A turbulent column travels up the intake and rebounds at the throttle
// plate, which closes faster than the air in the pipe can slow down.
class Breather {
  private readonly pipe;
  private seed = 71;
  private current = 0;
  private velocity = 0;
  private mass = 0;
  private opening = 0;
  private last = 0;
  private pulse = 0;
  private index = 0;
  private flow = 0;
  engine = 0;
  exhaust = 0;
  constructor(
    private rate: number,
    private source: Crossflow | Impeller,
    private rear: boolean,
  ) {
    this.pipe = new Float32Array(Math.round(rate * (rear ? 0.00298 : 0.00185)));
  }
  sample(rpm: number, demand: number) {
    this.seed = (Math.imul(16807, this.seed) + 12345) | 0;
    const r = this.seed / 2147483648;
    const dt = 1 / this.rate;
    this.opening += dt * 164 * (demand - this.opening);
    this.mass += dt * 19 * (this.opening - this.mass);
    this.velocity += dt * 14980 * (r - this.velocity);
    this.flow += dt * 4107 * (this.velocity - this.flow);
    this.current += (dt * rpm) / (this.rear ? 20 : 30);
    if (this.current >= 1) {
      this.current -= 1;
      this.pulse = r * 0.56 + 0.44 * this.pulse;
    }
    const bore = this.pipe[this.index]!;
    const valve = 0.5 - 0.42 * Math.sin(2 * Math.PI * this.current + 0.17);
    const flow = (this.velocity - this.flow) * valve;
    const rush =
      flow * (0.35 + 0.71 * this.opening) + Math.abs(this.mass - this.opening) * this.flow;
    this.pipe[this.index] = rush - (0.71 - 0.37 * this.opening) * bore;
    this.index = (this.index + 1) % this.pipe.length;
    this.last += dt * 456 * (this.pulse - this.last);
    this.source.sample(rpm * (1 + 0.015 * this.last), demand);
    this.engine =
      0.36 *
      Math.tanh(
        (this.source.engine * (0.97 + 0.24 * this.last) + 0.135 * bore + 0.132 * rush) / 0.36,
      );
    this.exhaust = this.source.exhaust * (0.97 + 0.32 * this.last) + 0.08 * this.flow * this.mass;
  }
}
export class Ram extends Breather {
  constructor(rate: number) {
    super(rate, new Crossflow(rate), false);
  }
}
export class Stack extends Breather {
  constructor(rate: number) {
    super(rate, new Impeller(rate), true);
  }
}
