import * as scenes from './session';
import * as audio from './sound';
import * as routes from '../../../src/shared/circuit/track';
import type { Example } from '../motor/trace';
export async function isolate(id: Example, leader: 0 | 1) {
  const route = routes.parseTrack(await (await fetch('/circuits/haruna.json')).json(), 'haruna');
  async function listen(on: boolean) {
    const { game, sim } = await scenes.session(route, id, leader, true);
    try {
      const bus = await audio.sound(game, 3600, on);
      while (game.ticks < 3600) {
        bus.begin();
        scenes.next(game);
        scenes.next(game);
        bus.update();
      }
      const info = await bus.finish();
      function pair(p: number) {
        const channels = [];
        for (let s = 6; s < 30; s += 3) {
          const bytes = Uint8Array.from(atob(bus.extract(p, s * 48000, 144000)), (v) =>
            v.charCodeAt(0),
          );
          channels.push(new Float32Array(bytes.buffer));
        }
        return channels;
      }
      return { info, dry: pair(1), traffic: pair(2), full: pair(0) };
    } finally {
      sim.dispose();
    }
  }
  const off = await listen(false),
    on = await listen(true);
  function error(a: Float32Array[], b: Float32Array[]) {
    let square = 0,
      peak = 0,
      samples = 0;
    for (let j = 0; j < a.length; j++)
      for (let i = 0; i < a[j]!.length; i++) {
        const d = a[j]![i]! - b[j]![i]!;
        peak = Math.max(peak, Math.abs(d));
        square += d * d;
        samples++;
      }
    return { peak, rms: Math.sqrt(square / samples), samples };
  }
  return {
    id,
    leader,
    off: off.info,
    on: on.info,
    bypass: error(off.dry, off.full),
    dry: error(off.dry, on.dry),
    traffic: error(off.traffic, on.traffic),
    music: error(off.full, on.full),
  };
}
