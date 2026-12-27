import { readFileSync, writeFileSync, mkdirSync } from 'node:fs';
import { join } from 'node:path';
import { parseTrack, reverseRoute } from '../../../src/shared/circuit/track';
import { session, combinations, next } from './session';
const ref = parseTrack(JSON.parse(readFileSync('public/circuits/haruna.json', 'utf8')), 'haruna');
const up = process.argv.includes('--up');
const track = up ? reverseRoute(ref) : ref;
const dir = join(process.argv[2]!, 'survey');
mkdirSync(dir, { recursive: true });
for (const [car, leader] of combinations) {
  const section = process.argv.includes('--section');
  const { game, sim } = await session(track, car, leader, section);
  const label = [up ? 'up' : 'down', car, leader, section ? 'section' : 'full'].join('-');
  try {
    const { field, judge, progress } = game;
    const [a, b] = [field.cars[0]!, field.cars[1]!];
    const zone: number[][] = [];
    let last = -1,
      braking = false;
    while (judge.racing && game.ticks < 130000) {
      const u = next(game);
      const k = up ? track.points.length - 1 - a.loc.index : a.loc.index;
      if (k >= 1885 && k <= 2074 && (last !== k || braking !== a.state.brakingLightsOn)) {
        zone.push([
          game.ticks,
          k,
          a.state.speedKmh,
          b.loc.s - a.loc.s,
          Number(a.state.brakingLightsOn),
          Number(b.state.brakingLightsOn),
          u.brake,
          u.throttle,
          a.state.totalCollisions,
          b.state.totalCollisions,
        ]);
        last = k;
        braking = a.state.brakingLightsOn;
      }
    }
    const receipt = {
      label,
      zone,
      finish: progress.map((p) => p.finish),
      faults: progress.map((p) => p.fault),
      ticks: game.ticks,
      verdict: judge.decision,
      winner: judge.winner,
    };
    writeFileSync(join(dir, label + '.json'), JSON.stringify(receipt));
    const measures = zone.filter((v) => [1890, 1926, 1960, 1981, 2015, 2065].includes(v[1]!));
    console.log(
      label,
      game.ticks,
      judge.decision,
      zone.length,
      measures.map((v) => Math.round(v[3]!)).join(','),
      zone
        .filter((v, i) => v[4] && !zone[i - 1]?.[4])
        .map((v) => v[1])
        .join(','),
      zone.at(-1)?.slice(-2),
    );
  } finally {
    sim.dispose();
  }
}
