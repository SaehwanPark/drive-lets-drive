import { Scatter } from '../../../src/audio/pass/scatter';
import { PassTerrain } from '../../../src/audio/pass/terrain';
import { DriveSound } from '../../../src/audio/drive-sound';
import { passLevel } from '../../../src/audio/pass/sound';
import { Face } from '../echo/face';
import { mountainPreset } from '../../../src/shared/mountain-cars';
import {
  circuitLayout,
  parseTrack,
  reverseRoute,
  trackRotation,
} from '../../../src/shared/circuit/track';
import { HeadlessSimulation } from '../../../src/core/simulation';
import { pcm } from '../motor/trace';
import { makeInput } from '../../headless/scenarios';
import { ensure } from '../load/check';

export async function crossing(plan: 'pair' | 'face' | 'old', up: boolean) {
  const data = parseTrack(await (await fetch('/circuits/haruna.json')).json(), 'haruna');
  const track = up ? reverseRoute(data) : data;
  const at = (i: number) => (up ? track.points.length - 1 - i : i);
  const p = mountainPreset('r32'),
    layout = circuitLayout(track, at(465));
  const sim = await HeadlessSimulation.create({
    layout,
    seed: 71,
    presetId: p.id,
    drivingMode: 'Sport',
  });
  sim.loadPreset(p, true);
  const field = sim.createCircuitField([{ preset: p, mode: 'Sport' }]);
  field.stage(0, at(465), 0, 12);
  sim.step(makeInput(0.18));
  const snapshot = { ...sim.getSnapshot(), gear: 2, engineLoad: 0.81, freelookYaw: 0 };
  const ctx = new OfflineAudioContext(2, 48000 * 6, 48000);
  const effect =
    plan === 'face' ? new Face(ctx, ctx.destination) : new Scatter(ctx, ctx.destination);
  const drive = new DriveSound(ctx, effect.input, ctx.createGain(), undefined, p.mountain);
  const source = drive.installation!.source;
  await source.prepare();
  ensure(source['motor'], 'source');
  const terrain = new PassTerrain(track);
  const events = [];
  // Three distinct two-second sweeps across a district boundary. The same
  // rising engine order plays through each edit, independent of placement.
  for (const [j, station] of [465, 1262, 2911].entries()) {
    for (let frame = 0; frame < 120; frame++) {
      const q = at(station) + (frame - 60) / 6;
      const a = track.points[Math.floor(q)]!,
        b = track.points[Math.floor(q) + 1]!;
      const t = q - Math.floor(q),
        now = 2 * j + frame / 60;
      snapshot.position = {
        x: a.x + t * (b.x - a.x),
        y: a.y + t * (b.y - a.y),
        z: a.z + t * (b.z - a.z),
      };
      snapshot.rotation = trackRotation(a);
      snapshot.simTimeSec = now;
      snapshot.engineRpm = 2870 + now * 434;
      terrain.sample(snapshot, 'chase');
      if (plan === 'old') terrain.wall = terrain.trees = terrain.valley = terrain.town = 0;
      if (plan === 'face' && terrain.town) {
        terrain.wall = terrain.town * 0.59;
        terrain.side = 0.52 * terrain.orientation;
      }
      if (frame % 30 === 0)
        events.push({
          now,
          station: terrain.station,
          trees: terrain.trees,
          valley: terrain.valley,
          wall: terrain.wall,
          town: terrain.town,
          side: terrain.side,
        });
      effect.update(terrain, now);
      effect.input.gain.setTargetAtTime(passLevel(snapshot, false), now, 0.037);
      drive.update(snapshot, now, false, 'chase');
    }
  }
  const buffer = await ctx.startRendering();
  ensure(source['motor'], 'engine worklet');
  drive.installation!.dispose();
  sim.dispose();
  effect.dispose();
  return { raw: pcm(buffer), events };
}
