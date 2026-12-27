import * as THREE from 'three';
import { RendererController } from '../../../src/renderer';
import { TrackPosition, circuitLayout, parseTrack } from '../../../src/shared/circuit/track';
import { VEHICLE_PRESETS } from '../../../src/shared/presets';
import { mounts } from '../../../src/renderer/gp-marker';
import { offset } from '../../../src/renderer/circuit-location';
import { boardPositions } from '../../../src/renderer/circuit-boards';
import { MeshBatch } from '../../../src/renderer/mesh-batch';
import { ensure, until, tick } from '../load/check';
import type { Point } from './grid';
import { recover } from './recovery';
import { gallery } from './cantilever';
import { scars } from './chalk';
import '../../../src/hud/styles.css';
export async function lane(points: Record<string, Point>, plan: string) {
  const gp = parseTrack(await (await fetch('/circuits/gp.json')).json(), 'gp');
  const spec = VEHICLE_PRESETS.ff_compact;
  const anchor = Object.values(points)[0]!;
  const field = anchor.poses.map((state, j) => ({
    state,
    spec,
    loc: new TrackPosition(gp, anchor.marks[j]!),
  }));
  const r = await RendererController.create(
    document.querySelector('#canvas-root')!,
    circuitLayout(gp, anchor.marks[0]!),
    spec,
  );
  const draw = r['renderer'],
    scene = r['built'].scene;
  const empty = new Float32Array(0);
  const camera = r['cameraRig'].camera;
  function project(a: readonly number[]) {
    const v = new THREE.Vector3(...a).project(camera);
    return [(v.x + 1) * 720, (1 - v.y) * 450, v.z];
  }
  let extra: THREE.Mesh<THREE.BufferGeometry, THREE.MeshLambertMaterial> | undefined;
  try {
    ensure(
      draw.backendName === 'WebGPU' &&
        innerWidth === 1440 &&
        innerHeight === 900 &&
        devicePixelRatio === 1,
      'standard',
    );
    r.setGraphics('quality');
    r.circuitTime = 'midday';
    r.reserveInstruments(false);
    await r.showField(field);
    const others = r['rivals'];
    await until(
      () => !r['media']['pending'] && others.every((o) => !o['media']['pending']),
      'cars',
    );
    ensure(r['media'].current && others.every((o) => o['media'].current), 'body');
    if (plan === 'gallery' || plan === 'scars') {
      const b = new MeshBatch();
      (plan === 'gallery' ? gallery : scars)(gp, b);
      extra = new THREE.Mesh(
        b.build(),
        new THREE.MeshLambertMaterial({ side: THREE.DoubleSide, vertexColors: true }),
      );
      extra.castShadow = extra.receiveShadow = true;
      scene.add(extra);
    }
    const signs = boardPositions(gp).brakes;
    const result = [];
    for (const [tag, p] of Object.entries(points)) {
      for (const [j, c] of field.entries()) {
        c.state = p.poses[j]!;
        c.loc.update(c.state.position, p.marks[j]!);
      }
      await tick();
      const v = field[0]!.state;
      r.resetVisuals(v);
      r.renderFrame(v, 1, 1 / 60, 1000 / 60, 1, empty, empty, 0);
      const jpg = draw.domElement.toDataURL('image/jpeg', 0.952).split(',')[1]!;
      const ahead = field.slice(1).map(({ state }, j) => {
        const { x, y, z } = state.position;
        return { rank: p.rank[j + 1], center: project([x, y + 0.36, z]), s: p.distances[j + 1] };
      });
      const boards = signs
        .filter((b) => b.p.s > p.distances[0]! && b.p.s - p.distances[0]! < 165)
        .flatMap(({ p, h, side, index }) =>
          mounts(gp, p, side, h).map((m) => ({
            mark: 150 - index * 50,
            s: p.s,
            center: project(offset(p, m.x, m.h + 0.52)),
            ends: [-1, 1].map((d) => project(offset(p, m.x + d, m.h))),
          })),
        );
      const recovery = plan === 'missing' ? await recover(gp, v) : undefined;
      result.push({
        tag,
        jpg,
        recovery,
        tick: p.tick,
        rank: p.rank,
        eye: camera.position.toArray(),
        ahead,
        boards,
        kit: !!scene.getObjectByName('GP gallery'),
      });
    }
    return result;
  } finally {
    extra?.geometry.dispose();
    extra?.material.dispose();
    r.dispose();
  }
}
