import { SeededRng } from '../../shared/math';
import type { PassTerrain } from './terrain';

// First arrivals at the right-hand seat. Distances from the eye to the
// inner roof, door glass and screens in the assembled model, in metres.
// The decay and losses are estimates. Generate only the wet signal.
function cabin(ctx: BaseAudioContext) {
  const rate = ctx.sampleRate;
  const impulse = ctx.createBuffer(2, Math.round(0.069 * rate), rate);
  const rng = new SeededRng(83243);
  const planes = [
    [0.122, 0.061, 0],
    [0.261, 0.178, 1],
    [0.373, 0.111, 0.23],
    [0.697, 0.072, 0.19],
    [0.947, 0.089, -1],
  ] as const;
  for (let ear = 0; ear < 2; ear++) {
    const side = ear ? 1 : -1;
    const data = impulse.getChannelData(ear);
    for (const [distance, strength, arrival] of planes) {
      const index = Math.round(((distance * 2 - 0.079 * arrival * side) * rate) / 343);
      data[index] = strength * (1 + 0.41 * arrival * side);
    }
    // Short later paths through the fabric and seats, progressively duller.
    let diffuse = 0;
    for (let i = Math.round(0.004 * rate); i < data.length; i++) {
      const t = i / rate;
      diffuse += (rng.next() - 0.5 - diffuse) * (0.057 + 0.47 * Math.exp(-85 * t));
      data[i] = data[i]! + 0.143 * diffuse * Math.exp(-78 * t);
    }
  }
  return impulse;
}

// Scattered returns arrive after the direct wall path. Nearby facets
// reflect into both ears at slightly different times. The forest sends
// a softer, less directional tail. No impulse is taken from a recording.
function brush(ctx: BaseAudioContext) {
  const rate = ctx.sampleRate;
  const ir = ctx.createBuffer(2, Math.round(0.186 * rate), rate);
  const rng = new SeededRng(332019);
  for (let i = 0; i < 164; i++) {
    const t = i * 0.0011 + rng.next() * 0.0009;
    const side = rng.next() * 2 - 1;
    const amplitude = (rng.next() - 0.5) * Math.exp(-t * 22) * 0.63;
    for (const ear of [-1, 1]) {
      const data = ir.getChannelData(ear > 0 ? 1 : 0);
      const at = Math.round((t + 0.0003 * (1 - ear * side)) * rate);
      data[at] = data[at]! + amplitude * (1 + 0.51 * side * ear);
    }
  }
  return ir;
}

// The local engine and road reach the same glass and rock face. No
// connection from this return to the radio, guidance, or its own input.
export class NearReturns {
  private readonly input;
  private readonly pane;
  private readonly bank;
  private readonly scatter;
  private readonly direct;
  private readonly terrain;
  private readonly trail;
  private readonly room;
  private readonly tail;
  constructor(ctx: BaseAudioContext, source: AudioNode, road: AudioNode, dest: AudioNode) {
    const input = (this.input = ctx.createGain());
    input.channelCountMode = 'explicit';
    input.channelCount = 1;
    input.gain.value = 0;
    source.connect(input);
    road.connect(input);
    const impulse = ctx.createConvolver();
    impulse.normalize = false;
    impulse.buffer = cabin(ctx);
    const roof = ctx.createBiquadFilter();
    roof.type = 'lowpass';
    roof.Q.value = -2;
    roof.frequency.value = 2090;
    this.pane = ctx.createStereoPanner();
    this.room = ctx.createGain();
    this.room.gain.value = 0;
    input.connect(roof).connect(impulse).connect(this.pane).connect(this.room).connect(dest);

    const wall = ctx.createBiquadFilter();
    wall.type = 'bandpass';
    wall.frequency.value = 562;
    wall.Q.value = 0.69;
    this.direct = ctx.createDelay(0.1);
    this.bank = ctx.createStereoPanner();
    this.terrain = ctx.createGain();
    this.terrain.gain.value = 0;
    input.connect(wall).connect(this.direct).connect(this.bank).connect(this.terrain).connect(dest);
    const soft = ctx.createBiquadFilter();
    soft.type = 'lowpass';
    soft.frequency.value = 1420;
    this.scatter = ctx.createDelay(0.2);
    this.tail = ctx.createGain();
    this.tail.gain.value = 0;
    const diffuse = ctx.createConvolver();
    diffuse.normalize = false;
    diffuse.buffer = brush(ctx);
    this.trail = ctx.createStereoPanner();
    this.direct.connect(soft).connect(this.scatter).connect(diffuse).connect(this.trail);
    this.trail.connect(this.tail).connect(dest);
  }
  update(p: PassTerrain, t: number, blend: number, turn: number) {
    const inside = p.view === 'cockpit';
    this.input.gain.setTargetAtTime(blend, t, 0.019);
    this.pane.pan.setTargetAtTime(0.19 * Math.sin(turn), t, 0.017);
    this.room.gain.setTargetAtTime(inside ? 1.2 : 0, t, 0.047);
    const distance = p.stone;
    const reach = Math.min(1.31, 5.27 / distance);
    this.direct.delayTime.setTargetAtTime((2 * distance) / 343, t, 0.061);
    this.bank.pan.setTargetAtTime(0.87 * p.side, t, 0.027);
    const reflection = p.wall * reach;
    this.terrain.gain.setTargetAtTime((inside ? 0.18 : 0.53) * reflection, t, 0.039);
    this.scatter.delayTime.setTargetAtTime((14.8 + 2 * p.range) / 343, t, 0.078);
    this.trail.pan.setTargetAtTime(0.59 * p.wall * p.side, t, 0.072);
    this.tail.gain.setTargetAtTime(
      (inside ? 0.083 : 0.274) * (0.17 * p.valley + 0.48 * p.trees + reflection),
      t,
      0.064,
    );
  }
  silence(t: number) {
    this.input.gain.setTargetAtTime(0, t, 0.008);
    this.room.gain.setTargetAtTime(0, t, 0.01);
    this.tail.gain.setTargetAtTime(0, t, 0.012);
    this.terrain.gain.setTargetAtTime(0, t, 0.01);
  }
  dispose() {
    this.input.disconnect();
    this.room.disconnect();
    this.tail.disconnect();
    this.terrain.disconnect();
  }
}
