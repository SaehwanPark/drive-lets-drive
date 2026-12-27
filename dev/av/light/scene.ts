import { RendererController } from '../../../src/renderer';
import { parseTrack } from '../../../src/shared/circuit/track';
import { session, next } from '../night/session';
import { ensure, until, tick } from '../load/check';
import { pickup } from '../street/pickup';
import { bounce } from './bounce';
import { cutoff } from './cutoff';
import type { BuiltVehicleMeshes } from '../../../src/renderer/vehicle-rig';

export type Plan = 'base' | 'fill' | 'shade' | 'film' | 'facet' | 'cluster' | 'final';
const white = 0xf4f4ef,
  black = 0x12151a;
function mount(r: RendererController, plan: Plan, cars: BuiltVehicleMeshes[]) {
  ensure(
    r['renderer'].backendName === 'WebGPU' &&
      innerWidth === 1440 &&
      innerHeight === 900 &&
      devicePixelRatio === 1,
    'standard',
  );
  if (plan === 'shade') cars.forEach(cutoff);
  if (plan === 'fill') bounce(r);
}
function photo(r: RendererController) {
  const cv = document.createElement('canvas');
  cv.width = innerWidth;
  cv.height = innerHeight;
  cv.getContext('2d')!.drawImage(r['renderer'].domElement, 0, 0);
  return cv.toDataURL('image/jpeg', 0.97).split(',')[1]!;
}
export async function city(plan: Plan) {
  const api = await pickup();
  try {
    await api.change('ff_exec', false);
    const r = api.controller;
    const car = r['built'].vehicle;
    car.bodyMat.color.setHex(black);
    mount(r, plan, [car]);
    await tick();
    api.view(false);
    return photo(r);
  } finally {
    api.dispose();
  }
}
export async function hill(plan: Plan) {
  const track = parseTrack(await (await fetch('/circuits/haruna.json')).json(), 'haruna');
  const { game, sim } = await session(track, 'r32', 1, true);
  const [a, b] = [game.field.cars[0]!, game.field.cars[1]!];
  const r = await RendererController.create(
    document.querySelector('#canvas-root')!,
    sim.layout,
    a.spec,
  );
  try {
    r.setGraphics('quality');
    r.circuitTime = 'late_night';
    await r.showField(game.field.cars);
    const one = r['media'],
      two = r['rivals'][0]!['media'];
    await until(() => !one['pending'] && !two['pending'], 'paint');
    ensure(one.current?.id === 'r32' && two.current?.parts.id === 'nsx', 'field');
    const car = r['built'].vehicle,
      ahead = two.current.vehicle;
    car.bodyMat.color.setHex(black);
    ahead.bodyMat.color.setHex(white);
    r.resetVisuals(a.state);
    const draw = r['renderer'],
      render = draw.render.bind(draw);
    const empty = new Float32Array(0);
    draw.render = (_s, c) => c.updateMatrixWorld();
    function frame(dt = 1 / 60) {
      r.renderFrame(a.state, 1, dt, dt * 1000, 1, empty, empty, 0);
    }
    const photos: Record<string, string> = {},
      logs: Record<string, unknown> = {};
    const cam = r['cameraRig'].camera;
    async function snap(tag: string) {
      await tick();
      if (plan === 'fill') bounce(r);
      render(r['built'].scene, cam);
      photos[tag] = photo(r);
      logs[tag] = {
        tick: game.ticks,
        site: a.loc.index,
        gap: b.loc.s - a.loc.s,
        speed: a.state.speedKmh,
        paints: [car, ahead].map((v) => v.bodyMat.color.getHex()),
        signal: [a, b].map((x) => x.state.brakingLightsOn),
        intensity: [car, ahead].map((v) => v.brakeMat.emissiveIntensity),
        position: cam.position.toArray(),
        orientation: cam.quaternion.toArray(),
        beam: r['headlights']!.intensity,
        floor: car.blobShadow.position.toArray(),
        patches: [car, ahead].map((v) => v.tyreShadows.geometry.drawRange.count / 6),
        contact: [a, b].map((x) => x.state.groundedWheels),
        sun: r['built'].sunLight.intensity,
        sky: r['built'].hemiLight.intensity,
      };
    }
    for (let i = 0; i < 284; i++) {
      next(game);
      next(game);
      frame();
      if (i === 0 && plan !== 'fill') mount(r, plan, [car, ahead]);
      if (plan === 'final' && (game.ticks === 534 || game.ticks === 536))
        await snap('t' + game.ticks);
    }
    if (plan !== 'cluster') await snap('pass');
    if (plan === 'film' || plan === 'facet' || plan === 'cluster' || plan === 'final') {
      await r.view.select('cockpit');
      frame(0);
      await snap('driver');
    }
    if (plan === 'final') {
      await r.view.select('chase');
      frame(0);
      await snap('return');
      car.bodyMat.color.setHex(white);
      ahead.bodyMat.color.setHex(black);
      await snap('swap');
      await r.view.select('cockpit');
      frame(0);
      await snap('inside');
    }
    return { logs, photos };
  } finally {
    r.dispose();
    sim.dispose();
  }
}
