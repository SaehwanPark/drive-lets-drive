import { Resonance } from './combustion';
const tau = 2 * Math.PI;

// Air-cooled rear six. Fan drive ratio and vane count affect the blade
// passage order even when the driver closes the throttle.
export class Impeller {
  private readonly step;
  private readonly tin;
  private readonly inlet;
  private readonly fins;
  private readonly shell;
  private readonly left;
  private readonly right;
  private readonly port;
  private readonly spread = [1.05, 0.94, 1.08, 1.02, 0.92, 1.03];
  private crank = 0;
  private fan = 0;
  private speed = 900;
  private gas = 0;
  private charge = 0;
  private seed = 3625;
  private low = 0;
  private mid = 0;
  private high = 0;
  private wander = 0;
  private stroke = 0;
  private mean = 0;
  engine = 0;
  exhaust = 0;
  constructor(rate: number) {
    this.step = 1 / rate;
    this.tin = new Resonance(rate, 2270, 0.00089);
    this.inlet = new Resonance(rate, 647, 0.0023);
    this.fins = new Resonance(rate, 3570, 0.00051);
    this.shell = new Resonance(rate, 196, 0.0056);
    this.left = new Resonance(rate, 415, 0.0037);
    this.right = new Resonance(rate, 488, 0.0031);
    this.port = new Resonance(rate, 1077, 0.00154);
  }
  sample(rpm: number, pressure: number) {
    const dt = this.step;
    this.seed = (Math.imul(22695477, this.seed) + 1) | 0;
    const x = this.seed / 2147483648;
    this.low += dt * 385 * (x - this.low);
    this.mid += dt * 6240 * (x - this.mid);
    this.high += dt * 17800 * (x - this.high);
    this.speed += dt * 174 * (rpm - this.speed);
    this.gas += dt * 106 * (pressure - this.gas);
    this.charge += dt * 12 * (this.gas - this.charge);
    this.wander += dt * 109 * (this.stroke - this.wander);
    const increment = (dt * this.speed) / 60;
    this.fan = (this.fan + increment * 1.6) % 1;
    const old = this.crank;
    const next = old + 3 * increment * (1 + 0.019 * this.wander);
    this.crank = next >= 6 ? next - 6 : next;
    const number = Math.floor(this.crank);
    const burn = number !== Math.floor(old);
    const intake = Math.floor(old + 0.31) !== Math.floor(next + 0.31);
    const tap = Math.floor(old + 0.77) !== Math.floor(next + 0.77);
    if (burn) this.stroke = 0.53 * this.stroke + 0.47 * x;
    const velocity = this.speed / 6800;
    const side = number % 2;
    const strength = 0.285 + 0.715 * this.gas;
    const torque = this.spread[number]! * (1 + 0.21 * this.stroke);
    const gas = burn ? strength * torque : 0;
    const hiss = this.high - this.mid;
    const rush = this.mid - this.low;
    const blade = tau * this.fan;
    const impeller =
      velocity *
      ((0.13 + 0.045 * Math.sin(blade)) * Math.sin(12 * blade + 0.21 * this.low) +
        0.08 * Math.sin(blade) +
        0.87 * hiss +
        0.63 * rush);
    const cast = this.tin.ring(tap ? 0.69 + 0.51 * x : 0);
    const noise = this.fins.ring((burn ? 0.39 + x * 0.29 : 0) + 0.14 * hiss * velocity);
    const port = this.inlet.ring(intake ? torque * this.gas : 0.035 * rush);
    const a = tau * this.crank;
    const fundamental = Math.sin(a);
    const pair = 0.29 * Math.sin(0.5 * a + 0.33) + 0.207 * Math.sin(1.5 * a - 0.39);
    const block = 0.62 * fundamental + 0.37 * Math.sin(2 * a + 0.58) + pair;
    this.engine =
      0.174 *
      Math.tanh(
        strength * block +
          impeller +
          0.33 * cast +
          0.51 * noise +
          0.41 * port +
          0.63 * rush * this.gas,
      );
    const after = Math.max(0, this.charge - this.gas);
    const spit = burn && x > 0.28 ? x * after : 0.0;
    const left = this.left.ring(side ? 0 : gas + spit);
    const right = this.right.ring(side ? gas + spit : 0);
    const box = this.shell.ring(gas + 0.21 * spit);
    const jet = this.port.ring(gas + spit + 0.055 * rush);
    const tone = fundamental + 0.57 * Math.sin(2 * a - 0.91) + 0.21 * Math.sin(3 * a - 0.24) + pair;
    const tail = Math.tanh(
      tone * strength * (1 + 0.18 * this.wander) +
        0.22 * box +
        0.27 * left +
        0.19 * right +
        0.21 * jet +
        (0.2 + 0.31 * this.gas) * rush,
    );
    this.mean += (tail - this.mean) * dt * 127;
    this.exhaust = 0.176 * (tail - this.mean);
  }
}
