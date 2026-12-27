import * as THREE from 'three';
import { RendererController } from '../../../src/renderer';
import { PHILLY_GRAPH, PHILLY_WORLD_LAYOUT } from '../../../src/data/philly-city';
import { skillsLayout, gates } from '../../../src/data/skills-course';
import { VEHICLE_PRESETS } from '../../../src/shared/presets';
import { ensure, until, tick } from '../load/check';
import type { Frame } from './route';
import { study } from './studies';
import '../../../src/hud/styles.css';

export async function riverView(
  shots: { tag: string; frame: Frame }[],
  yard: boolean,
  plan: string,
) {
  const layout = yard ? skillsLayout() : PHILLY_WORLD_LAYOUT;
  const r = await RendererController.create(
    document.querySelector('#canvas-root')!,
    layout,
    VEHICLE_PRESETS.ff_compact,
    yard ? undefined : PHILLY_GRAPH,
  );
  const draw = r['renderer'],
    scene = r['built'].scene,
    camera = r['cameraRig'].camera;
  const clean = study(scene, plan, yard);
  const empty = new Float32Array(0);
  const results = [];
  try {
    ensure(
      draw.backendName === 'WebGPU' &&
        innerWidth === 1440 &&
        innerHeight === 900 &&
        devicePixelRatio === 1,
      'standard',
    );
    r.setGraphics('quality');
    r.reserveInstruments(false);
    await until(() => !r['media']['pending'], 'Civic');
    ensure(r['media'].current?.id === 'ff_compact', 'asset');
    for (const { tag, frame: f } of shots) {
      await tick();
      const night = tag.endsWith('-dark'),
        v = f.v;
      r['lightStage'] = undefined;
      r.resetVisuals(v);
      r.renderFrame(
        v,
        1,
        1 / 60,
        1000 / 60,
        1,
        f.positions ? new Float32Array(f.positions) : empty,
        f.rotations ? new Float32Array(f.rotations) : empty,
        layout.cones.length,
        f.street ? { ...f.street, timeOfDay: night ? 'late_night' : 'midday' } : undefined,
      );
      let view = camera;
      if (tag.includes('-walk')) {
        view = camera.clone();
        if (yard) {
          const gate = layout.cones[2]!;
          view.position.set(gate.x - 0.68, 1.64, gate.z + 3.02);
          view.lookAt(gate.x + 1.17, 0.55, gate.z - 1.41);
        } else if (tag.startsWith('distant')) {
          view.position.set(-725, 1.72, -850.6);
          view.lookAt(-740, 12, -1017);
        } else if (tag.startsWith('shore')) {
          view.position.set(-786.94, 1.72, -271);
          view.lookAt(-746, 2, -207);
        } else {
          view.position.set(-778, 1.72, -202.35);
          view.lookAt(-765, 3.4, -203);
        }
        view.updateMatrixWorld();
        draw.render(scene, view);
      }
      const gate = f.gate === undefined ? undefined : gates[f.gate];
      const point = gate ? new THREE.Vector3(gate.x, 0.02, gate.z).project(view) : null;
      const meta = {
        tick: v.tick,
        position: v.position,
        eye: view.position.toArray(),
        gate: f.gate,
        pixel: point ? [720 * (1 + point.x), 450 * (1 - point.y)] : null,
        cones: r['built'].coneInstances.count,
      };
      results.push({
        tag,
        meta,
        kit: !!scene.getObjectByName(yard ? 'Training yard' : 'Riveted bay'),
        jpg: draw.domElement.toDataURL('image/jpeg', 0.955).split(',')[1]!,
      });
    }
    return results;
  } finally {
    clean?.();
    r.dispose();
  }
}
