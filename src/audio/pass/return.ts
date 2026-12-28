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

// The local engine and road reach the same glass and rock face. No
// connection from this return to the radio, guidance, or its own input.
export class NearReturns {
  private readonly input;
  private readonly pane;
  private readonly bank;
  private readonly scatter;
  private readonly direct;
  private readonly terrain;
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
    this.direct.connect(soft).connect(this.scatter).connect(this.tail).connect(dest);
  }
  update(p: PassTerrain, t: number, blend: number, turn: number) {
    const inside = p.view === 'cockpit';
    this.input.gain.setTargetAtTime(blend, t, 0.019);
    this.pane.pan.setTargetAtTime(0.19 * Math.sin(turn), t, 0.017);
    this.room.gain.setTargetAtTime(inside ? 1.2 : 0, t, 0.013);
    const distance = p.stone;
    const reach = Math.min(1.31, 5.27 / distance);
    this.direct.delayTime.setTargetAtTime((2 * distance) / 343, t, 0.061);
    this.bank.pan.setTargetAtTime(0.87 * p.side, t, 0.027);
    const reflection = p.wall * reach;
    this.terrain.gain.setTargetAtTime((inside ? 0.173 : 0.46) * reflection, t, 0.032);
    this.scatter.delayTime.setTargetAtTime((14.8 + 2 * p.range) / 343, t, 0.078);
    this.tail.gain.setTargetAtTime(
      (inside ? 0.061 : 0.155) * (0.17 * p.valley + 0.48 * p.trees + reflection),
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
