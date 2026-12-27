import { Resonance } from '../../../src/audio/motor/combustion';
import type { StreetEngine } from '../../../src/shared/street-engines';

// Blowdown impulse and the reflected wave at the upstream end of the cat.
// Secondary gate travel has its own inertia. No feedback into the engine map.
export class Scavenge {
  private dt;
  private six;
  private throat;
  private can;
  private rear;
  private head;
  private shell;
  private seed = 18879;
  private air = 0;
  private fog = 0;
  private rpm = 850;
  private load = 0;
  private mass = 0;
  private gate = 0;
  private impeller = 0;
  private blade = 0;
  private residual = 0;
  private cycle = 0;
  private jitter = 0;
  private burst = 0;
  private release = 0;
  private wall = 0;
  engine = 0;
  exhaust = 0;
  constructor(rate: number, spec: Pick<StreetEngine, 'cylinders'>) {
    const six = (this.six = spec.cylinders === 6);
    this.dt = 1 / rate;
    this.throat = new Resonance(rate, six ? 356 : 491, 0.0032);
    this.can = new Resonance(rate, six ? 135 : 197, 0.0062);
    this.rear = new Resonance(rate, six ? 237 : 326, 0.0037);
    this.head = new Resonance(rate, six ? 728 : 944, 0.0017);
    this.shell = new Resonance(rate, six ? 1430 : 1877, 0.00082);
  }
  sample(target: number, demand: number, charge: number, relief: number) {
    const dt = this.dt;
    this.seed = (Math.imul(this.seed, 1664525) + 1013904223) | 0;
    const noise = this.seed / 2147483648;
    this.rpm += (target - this.rpm) * dt * 170;
    this.load += (demand - this.load) * dt * 138;
    this.mass += (this.load - this.mass) * dt * 18;
    this.release += (relief - this.release) * dt * 82;
    this.air += (noise - this.air) * dt * 12900;
    this.fog += (this.air - this.fog) * dt * 2400;
    const gate = this.six ? Math.max(0, Math.min(1, (this.rpm - 3500) / 870)) * charge : 0;
    this.gate += (gate - this.gate) * dt * (gate > this.gate ? 11 : 5.5);
    const bladeSpeed = 483 + this.rpm * 0.132 + charge * (this.six ? 507 : 825);
    this.blade = (this.blade + dt * (bladeSpeed * 0.912 + this.gate * 73)) % 1;
    this.impeller = (this.impeller + dt * (bladeSpeed - 193 * this.gate)) % 1;
    const count = this.six ? 6 : 4;
    const previous = this.cycle;
    this.cycle = (this.cycle + ((dt * this.rpm * count) / 120) * (1 + 0.009 * this.jitter)) % count;
    const fire = Math.floor(this.cycle) !== Math.floor(previous);
    const phase = this.cycle * Math.PI * 2;
    if (fire) {
      this.jitter = 0.59 * this.jitter + 0.41 * noise;
      this.burst = (0.28 + 0.72 * this.load) * (1 + noise * (this.six ? 0.083 : 0.14));
    }
    const leak = Math.max(0, this.mass - this.load);
    const pop = fire ? this.burst + leak * (1.32 + 0.6 * noise) : 0;
    const vacuum = this.mass * (0.64 + 0.36 * Math.sin(phase - 0.92));
    const rush = this.air - this.fog;
    const bark = this.throat.ring(pop * 0.75 + this.fog * 0.065 * vacuum);
    const valve = this.head.ring(pop + this.air * 0.052 * vacuum);
    const rasp = this.shell.ring(pop * 0.34 + this.release * rush * 0.125);
    const flow =
      Math.sin(this.impeller * 2 * Math.PI) + this.gate * Math.sin(this.blade * 2 * Math.PI);
    const pipe = this.can.ring(pop + this.fog * 0.041);
    const tail = this.rear.ring(pop + this.fog * 0.029);
    this.wall += dt * 2860 * (tail - this.wall);
    this.residual += dt * 360 * (pipe - this.residual);
    const pulse = Math.sin(phase - 0.52) * this.burst;
    this.engine =
      0.232 *
      Math.tanh(
        0.35 * bark +
          0.26 * valve +
          0.29 * rasp +
          0.64 * pulse +
          rush * (0.29 * vacuum + 1.61 * this.release + 0.33 * charge) +
          0.112 * charge * flow,
      );
    this.exhaust =
      0.253 *
      Math.tanh(
        0.49 * pipe +
          0.34 * this.wall -
          0.25 * this.residual +
          this.fog * (0.28 + leak) +
          pulse * 0.96 +
          this.burst * (0.22 * Math.sin(2 * phase + 0.37) + 0.1 * Math.sin(phase * 0.5)),
      );
  }
}
