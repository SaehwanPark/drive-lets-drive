import * as THREE from 'three';
import { RendererController } from '../../../src/renderer';
import { circuitLayout, parseTrack } from '../../../src/shared/circuit/track';
import { VEHICLE_PRESETS } from '../../../src/shared/presets';
import { mounts } from '../../../src/renderer/gp-marker';
import { offset } from '../../../src/renderer/circuit-location';
import { boardPositions } from '../../../src/renderer/circuit-boards';
import { ensure, until, tick } from '../load/check';
import { verifiedReference } from '../../../src/data/circuit-references';
import catalog from '../../../src/data/generated/road-references.json';
import type { Spot } from './drive';
import { roadside } from './edge';
import '../../../src/hud/styles.css';
async function trail(p: Spot) {
  const ref = catalog['north:1:3:road:ff_compact:Comfort:stock:1'];
  const lap = await verifiedReference(
    ref,
    await (await fetch('/circuits/ghosts/' + ref.file)).arrayBuffer(),
  );
  if (!lap) throw Error('invalid reference');
  const a = p.state.position;
  let best = Infinity,
    elapsed = -1;
  for (let i = 0; i < lap.samples.length; i += 7) {
    const d = Math.hypot(
      a.x - lap.samples[i]! / 100,
      a.y - lap.samples[i + 1]! / 100,
      a.z - lap.samples[i + 2]! / 100,
    );
    if (d < best) {
      best = d;
      elapsed = i / 70;
    }
  }
  ensure(best < 6, 'reference near contact');
  return { lap, elapsed: elapsed + 0.94 };
}
export async function road(points: Spot[], plan: string) {
  const start = points[0]!,
    id = start.id;
  const track = parseTrack(await (await fetch('/circuits/' + id + '.json')).json(), id);
  const r = await RendererController.create(
    document.querySelector('#canvas-root')!,
    circuitLayout(track, start.station),
    VEHICLE_PRESETS.ff_compact,
  );
  const draw = r['renderer'],
    scene = r['built'].scene,
    camera = r['cameraRig'].camera;
  const empty = new Float32Array(0);
  const project = (a: readonly number[]) => {
    const v = new THREE.Vector3(...a).project(camera);
    return [(v.x + 1) * 720, (1 - v.y) * 450, v.z];
  };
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
    await until(() => !r['media']['pending'], 'car');
    ensure(r['media'].current?.id === 'ff_compact', 'model');
    if (plan === 'edge') {
      extra = new THREE.Mesh(
        roadside(track),
        new THREE.MeshLambertMaterial({ side: THREE.DoubleSide, vertexColors: true }),
      );
      extra.castShadow = extra.receiveShadow = true;
      scene.add(extra);
    }
    const signs = boardPositions(track).brakes;
    const result = [];
    for (const p of points) {
      await tick();
      const v = p.state;
      const ghost = p.tag === 'ghost' ? await trail(p) : null;
      if (ghost) r.followGhost(ghost);
      r.resetVisuals(v);
      r.renderFrame(v, 1, 1 / 60, 1000 / 60, 1, empty, empty, 0);
      const jpg = draw.domElement.toDataURL('image/jpeg', 0.952).split(',')[1]!;
      const boards = signs
        .filter((b) => b.p.s > p.distance && b.p.s - p.distance < 163)
        .flatMap(({ p: q, h, side, index }) =>
          mounts(track, q, side, h).map((m) => ({
            mark: 150 - index * 50,
            center: project(offset(q, m.x, m.h + 0.52)),
          })),
        );
      let trailPoint;
      if (ghost) {
        const mesh = r['ghostCar']!.mesh;
        ensure(mesh.visible, 'ghost');
        trailPoint = {
          time: ghost.elapsed,
          pixel: project(mesh.position.toArray()),
          opacity: mesh.material.opacity,
        };
      }
      result.push({
        tag: p.tag,
        jpg,
        trailPoint,
        tick: v.tick,
        distance: p.distance,
        eye: camera.position.toArray(),
        kit: !!scene.getObjectByName('Eifel'),
        boards,
      });
    }
    return result;
  } finally {
    extra?.geometry.dispose();
    extra?.material.dispose();
    r.dispose();
  }
}
