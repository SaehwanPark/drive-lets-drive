import { RendererController } from '../../../src/renderer';
import { parseTrack, circuitLayout } from '../../../src/shared/circuit/track';
import { VEHICLE_PRESETS } from '../../../src/shared/presets';
import { ensure, until, tick } from '../load/check';
import type { Route, Spot } from './route';
import '../../../src/hud/styles.css';

export async function stills(data: Route) {
  const gp = parseTrack(await (await fetch('/circuits/gp.json')).json(), 'gp');
  const preset = VEHICLE_PRESETS.ff_compact;
  const controller = await RendererController.create(
    document.querySelector('#canvas-root')!,
    circuitLayout(gp, 2),
    preset,
  );
  const media = controller['media'],
    draw = controller['renderer'];
  try {
    ensure(
      draw.backendName === 'WebGPU' &&
        innerWidth === 1440 &&
        innerHeight === 900 &&
        devicePixelRatio === 1,
      'standard',
    );
    controller.setGraphics('quality');
    controller.circuitTime = 'evening_rush';
    await until(() => !media['pending'], 'body');
    ensure(media.current?.id === preset.id, 'model');
    const empty = new Float32Array(0);
    const car = controller['built'].vehicle;
    const result: {
      tag: string;
      tick: number;
      lamp: number;
      cue: string;
      impact: number;
      photo: string;
    }[] = [];
    const render = draw.render.bind(draw);
    draw.render = (_s, c) => c.updateMatrixWorld();
    for (const key of ['line', 'kerb', 'wall'] as const) {
      const picks: Record<Spot, number[]> = { line: [72, 73, 141], kerb: [20, 96], wall: [50] };
      controller.resetVisuals(data[key][0]!.v);
      for (const { v } of data[key]) {
        controller.renderFrame(v, 1, 1 / 120, 1000 / 120, 1, empty, empty, 0);
        if (!picks[key].includes(v.tick)) continue;
        await tick();
        render(controller['built'].scene, controller['cameraRig'].camera);
        const photo = draw.domElement.toDataURL('image/jpeg', 0.947).split(',')[1]!;
        ensure(car.brakeMat.emissiveIntensity > 1 === v.brakingLightsOn, 'same tick');
        result.push({
          tag: key + v.tick,
          tick: v.tick,
          lamp: car.brakeMat.emissiveIntensity,
          cue: v.tireCue,
          impact: v.impact.wall,
          photo,
        });
      }
    }
    return result;
  } finally {
    controller.dispose();
  }
}
