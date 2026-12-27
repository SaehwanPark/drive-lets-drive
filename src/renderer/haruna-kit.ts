import type * as THREE from 'three';
import media from '../shared/haruna-media.json';
import { modules } from './venue-kit';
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
