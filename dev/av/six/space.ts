import { mountainPreset } from '../../../src/shared/mountain-cars';
import { EngineAnchors } from '../../../src/audio/motor/anchors';
import { StrokeEngine } from '../../../src/audio/motor/engine';
import { pcm, pull, type Example } from '../motor/trace';
import { Structure } from './structure';
import { Partition } from '../../../src/audio/motor/partition';
import { Direct } from './direct';
import { Reflected } from './reflected';

export async function space(
  id: Example,
  room: boolean,
  revise: boolean,
  test: 'road' | 'turn' | 'pass' | 'return' | 'held',
) {
  const ctx = new OfflineAudioContext(2, 8 * 48000, 48000);
  const Piece = revise ? (room ? Structure : Partition) : room ? Reflected : Direct;
  const block = new Piece(ctx, ctx.destination),
    tail = new Piece(ctx, ctx.destination);
  const spec = mountainPreset(id).mountain!;
  const motor = new StrokeEngine(ctx, block.input, spec, tail.input);
  await motor.prepare();
  if (!motor['motor']) throw Error('Missing worklet');
  const rig = new EngineAnchors(spec);
  const points: number[][] = [];
  const active = await pull(id, (v) => {
    if (v.tick % 2) return;
    const now = (v.tick - 2) / 120;
    const pass = test === 'pass' || test === 'return',
      inside = test === 'turn' && now < 6;
    const turn = inside ? (now < 1 ? 0 : now < 3 ? 1.3 : now < 5 ? -1.3 : 0) : 0;
    const view = inside || pass ? 'cockpit' : test === 'turn' && now < 7 ? 'hood' : 'chase';
    rig.locate(
      view,
      spec,
      turn,
      pass ? (test === 'pass' ? 3 : -3) : 0,
      pass ? (4 - now) * 11 : 0,
      0,
    );
    points.push([v.tick, rig.x, rig.z, rig.endX, rig.endZ]);
    const a = pass ? 2.4 : inside ? 1.64 : view === 'hood' ? 1.4 : 6.82;
    const b = pass ? 2.4 : inside ? 2.4 : view === 'hood' ? 2.7 : 5.3;
    block.move(rig.x, rig.z, a, inside, false, now);
    tail.move(rig.endX, rig.endZ, b, inside, true, now);
    motor.update(
      test === 'road'
        ? v
        : {
            engineRpm: 4000,
            engineLoad: test === 'held' && now >= 4 && now < 6 ? 0 : 1,
            simTimeSec: now,
            gear: 2,
          },
      now,
    );
  });
  const rendered = await ctx.startRendering();
  if (!motor['motor']) throw Error('Worklet failed');
  motor.dispose();
  block.dispose();
  tail.dispose();
  return { ...active, points, raw: pcm(rendered) };
}
