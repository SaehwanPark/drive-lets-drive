import { HeadlessSimulation } from '../../../src/core/simulation';
import { circuitLayout } from '../../../src/shared/circuit/track';
import { legendPreset } from '../../../src/shared/circuit/legends';
import { DriveSound } from '../../../src/audio/drive-sound';
import { straight } from '../../legends/straight';
import { makeInput } from '../../headless/scenarios';
import { pcm } from '../motor/trace';

export type Series = 'one' | 'evo';
export async function record(model: Series) {
  const p = legendPreset(model);
  const sim = await HeadlessSimulation.create({
    presetId: p.id,
    layout: circuitLayout(straight(), 80),
    seed: 731,
    drivingMode: 'Sport',
  });
  try {
    sim.loadPreset(p, true);
    const v = sim.getSnapshot();
    const trace: number[][] = [];
    const input = makeInput(0);
    const length = 1920;
    const ctx = new OfflineAudioContext(2, length * 400, 48000);
    const local = new DriveSound(ctx, ctx.destination, ctx.createGain(), model);
    for (let i = 0; i < length; i++) {
      input.throttle =
        i < 120 ? 0 : i < 360 ? 0.5 : i < 1080 ? 1 : i < 1350 ? 0 : i < 1560 ? 0.87 : 0;
      input.brake = i >= 1120 && i < 1310 ? 0.54 : i >= 1560 && v.speedKmh > 2 ? 0.84 : 0;
      sim.step(input);
      const e = v.track!.electric!,
        h = v.track!.hybrid!;
      trace.push([
        v.tick,
        input.throttle,
        input.brake,
        v.speedKmh,
        v.position.x,
        v.position.y,
        v.position.z,
        v.gear,
        e.motorRpm,
        e.motorKW,
        e.regenKW,
        e.opening,
        e.wingRad,
        e.energyKWh,
        e.deliveredKWh,
        e.recoveredKWh,
        e.lossesKWh,
        e.serviceN,
        e.regenN,
        e.frictionN,
        v.engineRpm,
        h.engineKW,
        h.crankKW,
        h.frontKW,
        h.generatorKW,
        h.compressorKW,
        h.outputKW,
        h.ventRad,
        v.track!.boost,
      ]);
      if (i % 2) local.update(v, (i - 1) / 120, false, 'chase');
    }
    if (v.totalCollisions) throw Error('Unexpected impact');
    return { trace, drive: pcm(await ctx.startRendering()) };
  } finally {
    sim.dispose();
  }
}
