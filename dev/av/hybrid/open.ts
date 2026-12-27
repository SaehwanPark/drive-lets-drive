import { clamp01 } from '../../../src/shared/math';
import { air, rotor } from '../../../src/audio/motor/electric';
import type { Flow, Axle } from '../../../src/audio/motor/recovery';
import { FrontGenerator } from '../../../src/audio/motor/sprint';

// A common collector driven into soft saturation with a short reflected pulse.
export class Open {
  private readonly note;
  private readonly spray;
  private readonly depth;
  private readonly block;
  private readonly axle;
  constructor(
    ctx: BaseAudioContext,
    front: AudioNode,
    bay: AudioNode,
    rear: AudioNode,
    noise: AudioBuffer,
  ) {
    const reflected = ctx.createDelay(0.01);
    reflected.delayTime.value = 0.0029;
    const branch = ctx.createGain();
    branch.gain.value = -0.37;
    const horn = ctx.createGain();
    horn.gain.value = 0.25;
    const pipe = ctx.createWaveShaper();
    pipe.curve = Float32Array.from({ length: 2049 }, (_, k) => Math.tanh(2 * (k / 1024 - 1)));
    pipe.connect(horn);
    horn.connect(rear);
    horn.connect(reflected).connect(branch).connect(rear);
    this.note = rotor(ctx, pipe, [0, 0.36, 1, 0.13, 0.317, 0.122, 0.38, 0.056, 0.31, 0, 0.045]);
    this.spray = air(ctx, pipe, noise, 1.38, 0.88);
    this.depth = air(ctx, this.note.hz, noise, 0.09, 1.53);
    this.depth.hz.value = 49;
    this.block = rotor(ctx, bay, [0, 0.47, 1, 0.19, 0.168, 0, 0.13, 0.08, 0.165]);
    this.axle = new FrontGenerator(ctx, front, bay, noise);
  }
  update(h: Flow, e: Axle, rpm: number, boost: number, speed: number, ratio: number, t: number) {
    const load = Math.sqrt(clamp01(h.engineKW / 529.56));
    const turn = (rpm / 60) * ratio;
    this.note.hz.setTargetAtTime(turn, t, 0.012);
    this.note.level.setTargetAtTime(0.147 + 0.48 * load, t, 0.01);
    this.block.hz.setTargetAtTime(turn, t, 0.014);
    this.block.level.setTargetAtTime(0.021 + 0.025 * load, t, 0.016);
    this.depth.level.setTargetAtTime(41 + load * 22, t, 0.022);
    this.spray.hz.setTargetAtTime(386 * ratio + 3 * turn, t, 0.017);
    this.spray.level.setTargetAtTime(0.181 + 0.421 * load, t, 0.019);
    this.axle.update(h, e, boost, speed, ratio, t);
  }
}
