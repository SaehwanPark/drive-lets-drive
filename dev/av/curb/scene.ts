import { studies } from './studies';
import * as THREE from 'three';
import { RendererController } from '../../../src/renderer';
import { PHILLY_GRAPH, PHILLY_WORLD_LAYOUT } from '../../../src/data/philly-city';
import { VEHICLE_PRESETS } from '../../../src/shared/presets';
import { ensure, until, tick } from '../load/check';
import type { Still } from './fare';
import '../../../src/hud/styles.css';
export async function streetView(shots: { tag: string; frame: Still }[], plan: string) {
  const r = await RendererController.create(
    document.querySelector('#canvas-root')!,
    PHILLY_WORLD_LAYOUT,
    VEHICLE_PRESETS.ff_compact,
    PHILLY_GRAPH,
  );
  const draw = r['renderer'],
    scene = r['built'].scene,
    camera = r['cameraRig'].camera;
  const street = r['cityOverlays']!;
  const empty = new Float32Array(0);
  const project = (v: THREE.Vector3, view: THREE.Camera) => {
    const a = v.clone().project(view);
    return [(a.x + 1) * 720, (1 - a.y) * 450, a.z];
  };
  const results = [];
  const clear = studies(scene, plan);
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
    await until(() => !r['media']['pending'], 'player');
    ensure(r['media'].current?.id === 'ff_compact', 'asset');
    for (const { tag, frame } of shots) {
      await tick();
      const night = tag.endsWith('-dark');
      const v = frame.v;
      r['lightStage'] = undefined;
      r.resetVisuals(v);
      r.renderFrame(v, 1, 1 / 60, 1000 / 60, 1, empty, empty, 0, {
        ...frame.street,
        timeOfDay: night ? 'late_night' : 'midday',
      });
      const passenger = street['passenger']!['figure'];
      const foot = passenger.position;
      const place = street['passenger']!['current'];
      let view = camera;
      if (tag.includes('-walk') && place) {
        view = camera.clone();
        const a = place.anchor;
        view.position.set(
          foot.x - a.dirX * 4.21 - a.rightX * 2.89,
          1.72,
          foot.z - a.dirZ * 4.21 - a.rightZ * 2.89,
        );
        view.lookAt(foot.x + a.rightX * 0.57, 1.28, foot.z + a.rightZ * 0.57);
        view.updateMatrixWorld();
        draw.render(scene, view);
      }
      const jpg = draw.domElement.toDataURL('image/jpeg', 0.952).split(',')[1]!;
      const curb = street['curb'],
        marker = curb['sign'],
        pad = curb['pad'];
      const signals = street['signals'];
      const matrix = new THREE.Matrix4(),
        rgb = new THREE.Color();
      const found = [];
      for (let k = 0; k < signals['lights'].count; k++) {
        signals['lights'].getMatrixAt(k, matrix);
        const l = new THREE.Vector3().setFromMatrixPosition(matrix);
        const [x, y, z] = project(l, view) as [number, number, number];
        if (x < 0 || x >= 1440 || y < 0 || y >= 900 || z < 0 || z >= 1) continue;
        signals['lights'].getColorAt(k, rgb);
        found.push({ x, y, depth: l.distanceTo(view.position), rgb: rgb.getHexString() });
      }
      const meta = {
        tick: v.tick,
        phase: frame.phase,
        eye: view.position.toArray(),
        named: place?.anchor.id,
        passenger: passenger.visible
          ? {
              feet: project(foot, view),
              head: project(foot.clone().add(new THREE.Vector3(0, 1.68, 0)), view),
              alpha: passenger.material.opacity,
            }
          : null,
        marker: marker.visible ? project(marker.position, view) : null,
        pad: pad.visible ? project(pad.position, view) : null,
        lights: found.sort((a, b) => a.depth - b.depth).slice(0, 3),
        lampCount: signals['bloom']?.count,
        fill: street['passenger']!['curbLight']?.intensity,
        fallen: signals['poles'].count - signals['lights'].count,
      };
      if (plan === 'full') {
        ensure(meta.lampCount === signals['lights'].count, 'halo follows lamp');
        if (tag.startsWith('gone')) ensure(meta.fill === 0, 'light out');
      }
      if (tag.startsWith('near')) ensure(passenger.visible && pad.visible, 'pickup');
      if (tag.startsWith('gone')) ensure(!passenger.visible, 'on board');
      if (['upright', 'down', 'restored'].includes(tag))
        ensure(meta.fallen === Number(tag === 'down'), 'mast');
      results.push({ tag, jpg, meta, kit: !!scene.getObjectByName('Market row') });
    }
    return results;
  } finally {
    clear?.();
    r.dispose();
  }
}
