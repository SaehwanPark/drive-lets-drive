import * as THREE from 'three';
import { readMedia } from '../shared/vehicle-media';
import { decodeModel, releaseModel } from './vehicle-decoder';
import type { relief } from './circuit-relief';
import type { grove } from './circuit-grove';
import type { foliageMaps } from './circuit-leaves';
import type { Track } from '../shared/circuit/track';
import type { CircuitReflection } from './circuit-reflection';
import type { Disposable } from './mesh-batch';

export interface Venue {
  // Optional visual replacements take effect only after the whole kit decodes.
  northFacilities?: boolean;
  southFacilities?: boolean;
  crowns?: Partial<ReturnType<typeof grove>>;
  light?(night: number): void;
  rail?(index: number): boolean;
  wire?(index: number, sign: number): boolean;
  forest?: typeof grove;
  contour?: NonNullable<Parameters<typeof relief>[1]>;
  horizon?(scene: THREE.Scene, resources: Disposable[]): NonNullable<Venue['contour']>;
  landscape?(
    track: Track,
    field: ReturnType<typeof relief>,
    stands: ReturnType<typeof grove>,
    scene: THREE.Scene,
    resources: Disposable[],
    maps: ReturnType<typeof foliageMaps>,
  ): void;
  install(
    track: Track,
    scene: THREE.Scene,
    resources: Disposable[],
    skyline?: CircuitReflection,
  ): void;
  dispose(): void;
}

// Validate the complete kit before handing any geometry to the scene.
export async function modules<K extends string>(
  info: Parameters<typeof readMedia>[0],
  names: readonly K[],
) {
  const signal = AbortSignal.timeout(5500);
  const file = await readMedia(info, signal);
  const root = await decodeModel(file);
  try {
    signal.throwIfAborted();
    const pieces = {} as Record<K, THREE.BufferGeometry>;
    for (const name of names) {
      const part = root.getObjectByName(name);
      if (!(part instanceof THREE.Mesh)) throw Error('Missing roadside module ' + name);
      const geo: THREE.BufferGeometry = part.geometry;
      if (
        !geo.index?.count ||
        ['position', 'uv', 'color', 'normal'].some((k) => !geo.hasAttribute(k))
      )
        throw Error('Incomplete roadside surface');
      pieces[name] = geo;
    }
    return { pieces, dispose: () => releaseModel(root) };
  } catch (e) {
    releaseModel(root);
    throw e;
  }
}
