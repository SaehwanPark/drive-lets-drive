import type { PassTerrain } from '../../../src/audio/pass/terrain';

function path(ctx: BaseAudioContext, source: AudioNode, out: AudioNode, high: boolean) {
  const tap = ctx.createDelay(0.1);
  tap.delayTime.value = high ? 0.033 : 0.024;
  const edge = ctx.createBiquadFilter();
  edge.type = high ? 'highpass' : 'lowpass';
  edge.Q.value = -2;
  edge.frequency.value = high ? 660 : 590;
  const level = ctx.createGain();
  level.gain.value = 0;
  const side = ctx.createStereoPanner();
  source.connect(tap).connect(edge).connect(level).connect(side).connect(out);
  return { level: level.gain, delay: tap.delayTime, pan: side.pan, output: side };
}

export class Courses {
  readonly input;
  private readonly wall;
  private readonly steel;
  private readonly shell;
  private readonly duct;
  constructor(ctx: BaseAudioContext, out: AudioNode) {
    this.input = ctx.createGain();
    this.duct = ctx.createBiquadFilter();
    this.duct.type = 'peaking';
    this.duct.Q.value = 0.98;
    this.shell = ctx.createBiquadFilter();
    this.shell.type = 'lowpass';
    this.shell.Q.value = -3;
    this.input.connect(this.duct).connect(this.shell).connect(out);
    this.wall = path(ctx, this.shell, out, true);
    this.steel = path(ctx, this.shell, out, false);
  }
  update(p: PassTerrain, t: number) {
    const hood = p.view === 'hood',
      cabin = p.view === 'cockpit';
    this.duct.frequency.setTargetAtTime(cabin ? 245 : hood ? 1800 : 410, t, 0.021);
    this.duct.gain.setTargetAtTime(cabin ? 2.7 : hood ? 4.5 : 2.2, t, 0.021);
    this.shell.frequency.setTargetAtTime(cabin ? 2370 : hood ? 14100 : 7400, t, 0.025);
    const loss = cabin ? 0.67 : 1;
    const high = Math.hypot(2 * p.range, 4.1);
    this.wall.delay.setTargetAtTime(high / 343, t, 0.044);
    this.steel.delay.setTargetAtTime(Math.hypot(2 * p.range - 2.49, 0.92) / 343, t, 0.027);
    this.wall.pan.setTargetAtTime(0.79 * p.side, t, 0.018);
    this.steel.pan.setTargetAtTime(0.95 * p.side, t, 0.018);
    this.wall.level.setTargetAtTime(loss * (0.72 * p.wall + 0.13 * p.trees), t, 0.033);
    this.steel.level.setTargetAtTime(loss * (0.48 * p.wall + 0.046 * p.valley), t, 0.027);
  }
  dispose() {
    this.input.disconnect();
    this.shell.disconnect();
    this.wall.output.disconnect();
    this.steel.output.disconnect();
  }
}
