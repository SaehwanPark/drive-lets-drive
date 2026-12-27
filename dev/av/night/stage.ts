import { parseTrack, reverseRoute } from '../../../src/shared/circuit/track';
import { RendererController } from '../../../src/renderer';
import { session, next, row } from './session';
import { dash } from './dash';
import { sound } from './sound';
import { attention } from './attention';
import { load } from './load';
import { ensure, until, tick } from '../load/check';
import type { Example } from '../motor/trace';
import '../../../src/hud/styles.css';
import '../../../src/hud/mountain.css';
import '../../../src/hud/contest.css';
import '../../../src/hud/circuit.css';

import { rim } from './rim';
import { lens } from './lens';

import { ray } from './ray';
import { facet } from './facet';
export const choices = { attention, load, rim, lens, ray, facet };
export type Plan = keyof typeof choices | 'base' | 'final';
export const sites = [
  1909, 1926, 1942, 1956, 1966, 1974, 1978, 1981, 1985, 1990, 1999, 2010, 2021, 2040,
];
export const start = 720,
  end = 3600;

export async function stage(
  id: Example,
  leader: 0 | 1,
  up: boolean,
  plan: Plan,
  music = false,
  hud = false,
) {
  const ref = parseTrack(await (await fetch('/circuits/haruna.json')).json(), 'haruna');
  const track = up ? reverseRoute(ref) : ref;
  const { game, sim } = await session(track, id, leader, true);
  const { field } = game;
  const a = field.cars[0]!,
    b = field.cars[1]!,
    v = a.state;
  const r = await RendererController.create(
    document.querySelector('#canvas-root')!,
    sim.layout,
    a.spec,
  );
  r.setGraphics('quality');
  r.circuitTime = 'late_night';
  r.markPractice(game.route);
  r.reserveInstruments(hud);
  await r.showField(field.cars);
  const player = r['media'],
    rival = r['rivals'][0]!['media'];
  await until(() => !player['pending'] && !rival['pending'], 'both cars');
  ensure(
    player.current?.id === id && rival.current?.parts.id === b.state.mountain?.id,
    'authored bodies',
  );
  ensure(r['built'].scene.getObjectByName('Haruna bend frame'), 'mirror');
  r.resetVisuals(v);
  const panel = hud ? dash(game, r) : undefined;
  const lamps: number[][] = [];
  const run = await sound(game, end, music);
  const draw = r['renderer'],
    render = draw.render.bind(draw);
  const effect = plan === 'base' || plan === 'final' ? undefined : choices[plan](r, game);
  const seen = new Set<number>();
  const empty = new Float32Array(0),
    trace: number[][] = [],
    frames: number[][] = [];
  const pictures: Record<string, string> = {};
  let submit = false;
  let levels: readonly number[] = [1, 1];
  draw.render = (scene, camera) => {
    if (effect) levels = effect();
    camera.updateMatrixWorld();
    if (submit) render(scene, camera);
  };
  function advance(capture = false) {
    run.begin();
    for (let k = 0; k < 2; k++) {
      const u = next(game);
      trace.push([...row(game), u.throttle, u.brake, u.steer]);
    }
    ensure(
      game.ticks === trace.length && !v.totalCollisions && !b.state.totalCollisions,
      'trace ' + game.ticks,
    );
    const site = up ? track.points.length - 1 - a.loc.index : a.loc.index;
    const sample = sites.includes(site) && !seen.has(site);
    submit = sample || game.ticks <= 6 || capture;
    r.renderFrame(v, 1, 1 / 60, 1000 / 60, 1, empty, empty, 0);
    if (panel && game.ticks % 6 === 2) {
      panel.update();
      panel.paint();
    }
    if (capture) {
      const car = r['built'].vehicle,
        other = rival.current!.vehicle;
      const dot = car.bodyTiltGroup.getObjectByName('Tail scatter');
      const away = other.bodyTiltGroup.getObjectByName('Tail scatter');
      ensure(dot && away, 'no tail light');
      const local = car.brakeMat.emissiveIntensity,
        remote = other.brakeMat.emissiveIntensity;
      ensure(
        local > 1 === v.brakingLightsOn && remote > 1 === b.state.brakingLightsOn,
        'braking phase',
      );
      lamps.push([
        game.ticks,
        local,
        remote,
        r['headlights']!.intensity,
        Number(!!panel),
        Number(!!r.guide?.visible),
      ]);
    }
    const profile = plan === 'final' ? run.update() : run.update(levels[0]!, levels[1]!);
    const cam = r['cameraRig'].camera;
    frames.push([
      game.ticks,
      site,
      v.speedKmh,
      Number(v.brakingLightsOn),
      Number(b.state.brakingLightsOn),
      b.loc.s - a.loc.s,
      cam.fov,
      ...cam.position.toArray(),
      ...cam.quaternion.toArray(),
      ...profile,
    ]);
    if (sample) {
      seen.add(site);
      pictures[site] = draw.domElement.toDataURL('image/jpeg', 0.962).split(',')[1]!;
    }
    return site;
  }
  return {
    advance,
    warm() {
      while (game.ticks < start) advance();
      return document.fonts.ready.then(() => true);
    },
    async scan() {
      while (game.ticks < end) {
        advance();
        if (game.ticks % 300 === 0) await tick();
      }
    },
    async finish() {
      ensure(seen.size === sites.length, 'missing stations ' + [...seen]);
      const info = await run.finish();
      return {
        trace,
        frames,
        lamps,
        pictures,
        info,
        plates: window.blankPlates,
        backend: draw.backendName,
      };
    },
    extract: run.extract,
    close() {
      r.dispose();
      sim.dispose();
    },
  };
}
