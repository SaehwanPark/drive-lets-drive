import { Resonance } from './combustion';

const turn = 2 * Math.PI;

// Longitudinal SR20DET. One turbine, a common pipe and a single rear
// silencer with two tips. Phase is measured over a four-stroke cycle.
// Acoustic estimates here have no return path into MotorControls.
export class SR20 {
  private readonly dt;
  private readonly plenum;
  private readonly guide;
  private readonly cover;
  private readonly shroud;
  private readonly tunnel;
  private readonly box;
  private readonly outlet;
  private readonly path;
  private index = 0;
  private seed = 15792;
  private phase = 0;
  private rpm = 900;
  private pedal = 0;
  private flow = 0;
  private wheel = 0;
  private rotor = 0;
  private bypass = 0;
  private pressure = 0;
  private speed = 0;
  private jet = 0;
  private wind = 0;
  private turbulence = 0;
  private body = 0;
  private pulse = 0;
  private variance = 0;
  private stream = 0;
  private mean = 0;
  private bias = 0;
  private readonly cylinder = [1.011, 0.932, 1.085, 0.972];
  engine = 0;
  exhaust = 0;
  constructor(sampleRate: number) {
    this.dt = 1 / sampleRate;
    this.plenum = new Resonance(sampleRate, 475, 0.00273);
    this.guide = new Resonance(sampleRate, 1728, 0.00087);
    this.cover = new Resonance(sampleRate, 859, 0.00174);
    this.shroud = new Resonance(sampleRate, 2440, 0.00068);
    this.tunnel = new Resonance(sampleRate, 319, 0.0033);
    this.box = new Resonance(sampleRate, 151, 0.00523);
    this.outlet = new Resonance(sampleRate, 553, 0.00217);
    // Common hot-gas return from the front exhaust housing, about 3.3 m.
    this.path = new Float32Array(Math.round(sampleRate * 0.00742));
  }
  sample(rpm: number, load: number, charge: number, relief: number) {
    const dt = this.dt;
    this.rpm += (rpm - this.rpm) * dt * 144;
    this.pedal += (load - this.pedal) * dt * 93;
    this.flow += (this.pedal - this.flow) * dt * 21;
    this.pressure += (charge - this.pressure) * dt * 43;
    this.wheel += (this.pressure - this.wheel) * dt * (this.pressure > this.wheel ? 22 : 8.6);
    this.bypass += (relief - this.bypass) * dt * 111;
    this.seed = (Math.imul(this.seed, 1664525) + 1013904223) | 0;
    const noise = this.seed / 2147483648;
    this.jet += (noise - this.jet) * dt * 23440;
    this.wind += (this.jet - this.wind) * dt * 9962;
    this.turbulence += (this.wind - this.turbulence) * dt * 3170;
    this.body += (this.turbulence - this.body) * dt * 1120;
    const air = this.jet - this.turbulence;
    const previous = this.phase * 4;
    this.phase = (this.phase + (dt * this.rpm * (1 + 0.009 * this.variance)) / 120) % 1;
    const angle = 4 * this.phase;
    const index = Math.floor(angle);
    const fired = index !== Math.floor(previous);
    const overrun = Math.max(0, this.flow - this.pedal);
    if (fired) {
      this.variance = 0.61 * this.variance + 0.39 * noise;
      this.pulse = this.cylinder[index]! * (1 + (0.163 - 0.041 * this.flow) * noise);
    }
    const gain = (0.23 + 0.641 * this.pedal + 0.193 * this.pressure) * this.pulse;
    this.speed += (gain - this.speed) * dt * 852;
    const push = fired ? gain + (0.63 + 0.36 * noise) * overrun : 0;
    const high = this.rpm / 7800;
    const phase = angle * turn;
    const p = Math.sin(phase + 0.117 * Math.sin(phase + 0.87));
    const rush = (this.wind - this.body) * (0.71 + 0.26 * p);
    const inlet = this.plenum.ring(0.78 * push + (0.033 + 0.113 * this.flow) * rush);
    const crank = this.cover.ring(0.69 * push + 0.034 * this.turbulence);
    // Valve closure trails the pressure peak. Recirculated air decays
    // separately from the whir of the wheel on shifts and throttle lift.
    const seat = Math.floor(angle + 0.32) !== Math.floor(previous + 0.32);
    const cams = this.guide.ring(
      seat ? (0.185 + 0.308 * high) * (0.83 + noise * 0.34) : 0.019 * air,
    );
    const vent = this.shroud.ring(air * (0.051 * this.wheel + 0.137 * this.bypass));
    const hz = 582 + 618 * high + 937 * this.wheel + 113 * this.wind;
    this.rotor = (this.rotor + hz * dt) % 1;
    const whistle = Math.sin(this.rotor * turn) * (0.047 + 0.083 * rush) * this.wheel;
    const breath =
      air * (0.139 * this.flow + 0.139 * this.pressure + 0.791 * this.bypass) + 0.288 * vent;
    const block =
      0.328 * crank +
      0.283 * cams +
      0.449 * inlet +
      this.speed * (0.504 * p + 0.122 * Math.cos(phase * 2));
    const signal = block + breath + whistle + (0.011 + 0.124 * high) * rush;
    this.bias += dt * 101 * (signal - this.bias);
    this.engine = 0.233 * Math.tanh(signal - this.bias);
    // Turbine smooths the sharp front before it reaches the silencer.
    // The low-order pressure remains through the whole six-speed sweep.
    const level = 0.71 - 0.16 * this.pressure;
    this.stream += dt * 11694 * (push * level - this.stream);
    const drive = 0.921 * this.stream + 0.055 * this.turbulence * (0.5 + this.flow);
    const delayed = this.path[this.index]!;
    this.path[this.index] = drive;
    this.index = (this.index + 1) % this.path.length;
    const line = this.tunnel.ring(delayed);
    const rear = this.box.ring(delayed);
    const mouth = this.outlet.ring(delayed + 0.038 * rush * this.speed);
    const order =
      0.734 * p +
      0.203 * Math.sin(2 * phase + 0.862) +
      (0.213 - 0.085 * high) * Math.sin(3 * phase - 0.69) +
      0.088 * Math.sin(phase * 0.5 + 0.31);
    const tail =
      this.speed * order +
      0.621 * rear +
      0.589 * line +
      0.292 * mouth +
      (this.body * 0.622 + this.turbulence * 0.284 + this.wind * 0.114) *
        (0.41 + this.flow + 0.84 * overrun);
    this.mean += dt * 111 * (tail - this.mean);
    this.exhaust = 0.258 * Math.tanh(tail - this.mean);
  }
}
