import { StrokeEngine } from '../../../src/audio/motor/engine';
import { mountainPreset } from '../../../src/shared/mountain-cars';
import type { Example } from './trace';

export async function exercise(id: Example) {
  const spec = mountainPreset(id).mountain!;
  const ctx = new OfflineAudioContext(2, 48000 * 2, 48000);
  const motor = new StrokeEngine(ctx, ctx.destination, spec);
  const snapshot = { simTimeSec: 0, gear: 2, engineRpm: 4000, engineLoad: 0.82 };
  motor.update(snapshot, 0);
  await motor.prepare();
  const loaded = () => !!motor['motor'];
  if (loaded()) throw Error('Unexpected download');
  const early = ctx.suspend(0.4),
    middle = ctx.suspend(0.8),
    restart = ctx.suspend(1.2),
    end = ctx.suspend(1.6);
  const data = ctx.startRendering();
  await early;
  return {
    async resume() {
      const discarded = new StrokeEngine(ctx, ctx.destination, spec);
      const pending = discarded.prepare();
      discarded.dispose();
      await Promise.all([pending, motor.prepare()]);
      if (!loaded() || discarded['motor']) throw Error('Wrong owner');
      await ctx.resume();
      await middle;
      snapshot.simTimeSec = 0.8;
      motor.update(snapshot, ctx.currentTime);
      if (motor['backup']) throw Error('Unreleased native graph');
      motor['motor']!['node'].dispatchEvent(new Event('processorerror'));
      if (!motor['backup'] || loaded()) throw Error('No native recovery');
      await ctx.resume();
      await restart;
      await motor.prepare();
      if (!loaded()) throw Error('Did not reacquire');
      await ctx.resume();
      await end;
      motor.update(snapshot, ctx.currentTime);
      if (motor['backup']) throw Error('Duplicate');
      motor.dispose();
      await ctx.resume();
      const signal = (await data).getChannelData(0);
      const energy = Array.from({ length: 5 }, (_, i) => {
        const chunk = signal.slice(i * 19200 + 7200, i * 19200 + 18000);
        return Math.sqrt(chunk.reduce((sum, x) => sum + x * x, 0) / chunk.length);
      });
      if (energy[4] !== 0 || energy.slice(0, 4).some((x) => x < 0.01 || x > 0.4))
        throw Error('Level ' + energy);
      const peak = Math.max(...signal.slice(18000, 22000).map(Math.abs));
      return { energy, peak };
    },
  };
}
