import { CircuitEffects } from '../../../src/audio/circuit-effects';
import { DriveSound } from '../../../src/audio/drive-sound';
import { Cues } from '../../../src/audio/cues';
import { DEFAULT_MIX } from '../../../src/shared/audio-mix';
import { ensure } from '../load/check';
import { pcm } from '../motor/trace';
import type { Route } from './route';
import { score } from './score';

// Same isolated road bus in the browser, including the real kerb and tyre loops.
export async function listen(route: Route) {
  const points = score(route);
  const ctx = new OfflineAudioContext(2, points.length * 400, 48000);
  const out = ctx.createGain();
  out.gain.value = DEFAULT_MIX.master * DEFAULT_MIX.drive;
  out.connect(ctx.destination);
  const other = ctx.createGain();
  const effects = new CircuitEffects(ctx, out, other);
  const cues = new Cues(ctx as unknown as AudioContext, other, out, true);
  const drive = new DriveSound(ctx, other, out);
  await Promise.all([effects.ready, cues.panel.ready]);
  ensure(effects.hasTyre, 'tyre');
  points.forEach(({ v, events }, i) => {
    const now = i / 120;
    for (const event of events) {
      if (event.type === 'collision') drive.contact.strike(event, now);
      cues.event(event, now);
    }
    drive.update(v, now, effects.hasTyre);
    effects.update(v, now);
  });
  const raw = await ctx.startRendering();
  cues.panel.dispose();
  effects.dispose();
  return pcm(raw);
}
