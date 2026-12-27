import * as THREE from 'three';
import { MeshBatch } from '../../../src/renderer/mesh-batch';
import type { Track } from '../../../src/shared/circuit/track';
import { markers } from './wayside';
import { masses } from './sightline';
export type Plan =
  'markers' | 'contour' | 'old' | 'gap' | 'full' | 'shelf' | 'crown' | 'street' | 'garden' | 'ray';
export const samples = [191, 503, 1280, 2994];
export function mount(scene: THREE.Scene, track: Track, plan: Plan) {
  if (plan !== 'markers' && plan !== 'contour') return () => {};
  const batch = new MeshBatch();
  for (const i of samples) (plan === 'markers' ? markers : masses)(track, i, batch);
  const m = new THREE.Mesh(
    batch.build(),
    new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide }),
  );
  m.castShadow = m.receiveShadow = true;
  scene.add(m);
  return () => {
    scene.remove(m);
    m.geometry.dispose();
    m.material.dispose();
  };
}
