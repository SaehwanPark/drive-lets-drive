import type { Track } from '../../../src/shared/circuit/track';
import { mountainBattle } from '../../../src/mountain-battle';
import { mountainSimulation } from '../../../src/mountain-simulation';
import { Battle, battleGrid } from '../../../src/core/competition/battle';
import { mountainPreset } from '../../../src/shared/mountain-cars';
import type { Example } from '../motor/trace';

export const combinations = [
  ['r32', 0],
  ['r32', 1],
  ['nsx', 0],
  ['nsx', 1],
] as const;
export async function session(track: Track, car: Example, leader: 0 | 1, section = false) {
  const opponent = car === 'r32' ? 'nsx' : 'r32';
  const uphill = track.direction === 'reverse';
  if (!section)
    return mountainBattle(
      track,
      { car, uphill, time: 'late_night', drill: null },
      { rule: 'classic', opponent, leader },
      71,
    );
  const station = (i: number) => track.points[uphill ? track.points.length - 1 - i : i]!.s;
  const segment = {
    from: station(uphill ? 2080 : 1878),
    to: station(uphill ? 1878 : 2080),
    name: '계곡',
  };
  const sim = await mountainSimulation(track, battleGrid(track, segment), car, 71);
  try {
    const game = new Battle(
      sim,
      track,
      segment,
      sim.getPreset(),
      'Sport',
      { rule: 'classic', leader, level: 'Pro', route: 0 },
      71,
      mountainPreset(opponent),
    );
    return { sim, game };
  } catch (error) {
    sim.dispose();
    throw error;
  }
}

export function next(game: Battle) {
  const player = game.field.cars[0]!;
  const control =
    game.judge.started && game.progress[0]!.finish < 0
      ? player.driver.drive(game.field.cars, 0)
      : player.driver.input;
  game.step(control);
  return control;
}

export function row(game: Battle) {
  const { field, progress, judge } = game;
  return [
    game.ticks,
    judge.leader,
    Number(judge.validPass),
    judge.winner,
    ...field.cars.flatMap((c, i) => {
      const v = c.state,
        p = progress[i]!;
      return [
        c.loc.index,
        c.loc.s,
        v.position.x,
        v.position.y,
        v.position.z,
        v.rotation.x,
        v.rotation.y,
        v.rotation.z,
        v.rotation.w,
        v.speedKmh,
        v.engineRpm,
        v.gear,
        v.engineLoad,
        Number(v.brakingLightsOn),
        v.groundedWheels,
        v.totalCollisions,
        c.contact.mask,
        p.gate,
        p.finish,
      ];
    }),
  ];
}
