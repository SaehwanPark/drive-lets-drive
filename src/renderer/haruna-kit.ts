import * as THREE from 'three';
import media from '../shared/haruna-media.json';
import { readMedia } from '../shared/vehicle-media';
import { decodeModel, releaseModel } from './vehicle-decoder';
import { landform, installBend } from './haruna-cut';
import { installRidge, landscapeNames } from './haruna-ridge';

const components = [
  'Rail',
  'Drain',
  'Cut0',
  'Cut1',
  'Trunk0',
  'Trunk1',
  'Crown0',
  'Crown1',
  'Frame',
  'Reflector',
] as const;
export type Component = (typeof components)[number];
export type Modules = Record<Component, THREE.BufferGeometry>;
export type Bend = NonNullable<Awaited<ReturnType<typeof loadBend>>>;

// Either all ten meshes are ready for the scene build or the original
// roadside remains intact, including the original wall and mirror.
async function modules<K extends string>(info: typeof media.bend, names: readonly K[]) {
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

export async function loadBend() {
  const [bend, land] = await Promise.all([
    modules(media.bend, components).catch(() => undefined),
    modules(media.landscape, landscapeNames).catch(() => undefined),
  ]);
  if (!bend) {
    land?.dispose();
    return;
  }
  return {
    pieces: bend.pieces,
    landform,
    installBend,
    landscape: land && { pieces: land.pieces, installRidge },
    dispose() {
      land?.dispose();
      bend.dispose();
    },
  };
}
