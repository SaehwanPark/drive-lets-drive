const tau = 2 * Math.PI;
export class Fins {
  private rpm = 840;
  private charge = 0;
  private slide = 0;
  private level = 0;
  private air = 0;
  private low = 0;
  private theta = 0;
  private pulse = 0;
  private shaft = 0;
  private seed = 66;
  private pit = 0;
  private wind = 0;
  private speed = 0;
  private gas = 0;
  private choke = 0;
  engine = 0;
  exhaust = 0;
  constructor(private readonly rate: number) {}
  sample(rpm: number, load: number, boost: number, relief: number) {
    const dt = 1 / this.rate;
    this.seed = (Math.imul(this.seed, 214013) + 2531011) | 0;
    const x = this.seed / 2147483648;
    this.rpm += dt * 147 * (rpm - this.rpm);
    this.level += dt * 175 * (load - this.level);
    this.slide += dt * 79 * (relief - this.slide);
    this.charge += dt * 64 * (boost - this.charge);
    this.air += dt * 16197 * (x - this.air);
    this.low += dt * 1503 * (x - this.low);
    this.wind += dt * 163 * (x - this.wind);
    this.speed += dt * 52 * (x - this.speed);
    const v = this.rpm / 8000;
    this.theta += ((tau * this.rpm * dt) / 120) * (1 + this.speed * 0.37);
    if (this.theta > tau) this.theta -= tau;
    this.shaft += dt * (635 + 411 * v + 1317 * this.charge + 113 * this.wind);
    this.shaft -= Math.floor(this.shaft);
    const a = this.theta;
    const flow = this.air - this.low;
    const duty = 0.51 + 0.46 * this.level + 0.118 * this.charge;
    const arc =
      Math.sin(4 * a + 0.18 * Math.sin(2 * a)) +
      0.271 * Math.sin(8 * a + 0.53) +
      0.191 * Math.sin(12 * a + 0.93);
    const front = Math.tanh((1.18 + 1.56 * this.level + 0.917 * this.charge) * arc);
    const resonant =
      Math.sin(2 * a + 0.29) * 0.25 +
      0.124 * Math.sin(6 * a - 0.55) +
      0.067 * Math.sin(10 * a - 0.78) +
      0.044 * Math.sin(3 * a - 0.71);
    const blade =
      0.055 * Math.sin(tau * this.shaft) + 0.013 * Math.sin(2 * tau * this.shaft - 0.11);
    this.choke += dt * 855 * (front - this.choke);
    const wave = arc * 0.78 + 0.314 * front + 0.19 * (front - this.choke) + resonant;
    this.gas +=
      dt * 6514 * ((1 + 0.64 * this.wind) * wave + 0.384 * flow * (0.65 + 0.54 * front) - this.gas);
    this.pit += dt * 96 * (this.gas - this.pit);
    this.exhaust = 0.244 * Math.tanh(duty * (this.gas - this.pit));
    const jet = (0.16 + 0.3 * this.charge + 0.885 * this.slide + v * 0.13) * flow;
    const crown =
      0.53 * wave +
      0.112 * Math.sin(16 * a - 0.24) +
      0.099 * Math.sin(20 * a - 0.63) +
      0.131 * this.low;
    this.pulse +=
      dt * 15140 * ((0.38 + 0.57 * this.level) * crown + blade * this.charge + jet - this.pulse);
    this.engine = 0.216 * Math.tanh(this.pulse);
  }
}
