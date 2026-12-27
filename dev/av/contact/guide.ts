import { Cues } from '../../../src/audio/cues';
import { ensure } from '../load/check';

// A missing body sample must leave the synthesized thump and the guidance
// channel intact. Isolate those two paths at the same audio clock.
export async function guide() {
  const ctx = new OfflineAudioContext(2, 48000, 48000);
  const output = ctx.createChannelMerger(2);
  const nav = ctx.createGain(),
    impact = ctx.createGain();
  for (const [i, node] of [nav, impact].entries()) {
    node.channelCountMode = 'explicit';
    node.channelCount = 1;
    node.connect(output, 0, i);
  }
  output.connect(ctx.destination);
  const cues = new Cues(ctx as unknown as AudioContext, nav, impact);
  await cues.panel.ready;
  ensure(!cues.panel.loaded, 'expected missing impact');
  const impactEvent = {
    type: 'collision',
    targetKind: 'npc',
    surface: 'asphalt',
    worldPos: { x: 0, y: 0, z: 0 },
    tick: 0,
    simTimeSec: 0,
    impulseNs: 5400,
  } as const;
  cues.event(
    {
      type: 'nav_turn_cue',
      tick: 0,
      simTimeSec: 0,
      maneuver: 'left',
      distanceM: 32,
      streetName: '',
    },
    0,
  );
  cues.event(impactEvent, 0.17);
  cues.event(impactEvent, 0.59);
  cues.silence(0.592);
  cues.event(impactEvent, 0.674);
  const out = await ctx.startRendering();
  const area = (channel: number, begin: number, end: number) => {
    const x = out.getChannelData(channel).subarray(begin * 48, end * 48);
    return Math.sqrt(x.reduce((sum, v) => sum + v * v, 0) / x.length);
  };
  const a = area(0, 14, 66),
    b = area(0, 181, 252);
  const hit = area(1, 181, 240),
    stop = area(1, 623, 660),
    retry = area(1, 690, 762);
  ensure(a > 0 && b > 0 && hit > 0 && stop < 1e-6 && retry > 0, 'guidance or release');
  cues.panel.dispose();
  return { a, b, hit, stop, retry };
}
