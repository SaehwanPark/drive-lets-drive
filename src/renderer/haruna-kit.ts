import type * as THREE from 'three';
import media from '../shared/haruna-media.json';
import { modules } from './venue-kit';
import { landform, installBend } from './haruna-cut';
import { installRidge, landscapeNames } from './haruna-ridge';
import { roadParts } from './haruna-hardware';
import { installPass } from './haruna-pass';
import { forestParts } from './haruna-forest';
import { passSurface } from './haruna-paving';
import { Canopy } from './haruna-canopy';
import { installFutatsudake } from './haruna-futatsudake';
import { shoulders } from './haruna-shoulders';
import { waysideNames } from './haruna-wayside';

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

// Never suppress a live barrier unless its complete replacement is ready.
// The previous ten-part kit remains available on failed fetch or decode.
export async function loadBend(gt32 = false) {
  const original = () => modules(media.grove, forestParts);
  const [local, trees, land, paths] = await Promise.all([
    modules(media.roadside, roadParts).catch(() => undefined),
    (gt32 ? modules(media.coppice, forestParts).catch(original) : original()).catch(
      () => undefined,
    ),
    modules(media.landscape, landscapeNames).catch(() => undefined),
    modules(media.wayside, waysideNames).catch(() => undefined),
  ]);
  if (!local || !trees || !paths) {
    paths?.dispose();
    local?.dispose();
    trees?.dispose();
  }
  const canopy = gt32 && local && trees && paths ? new Canopy() : undefined;
  const bend =
    local && trees && paths
      ? {
          surveyed: true,
          install: installPass.bind(null, local.pieces, trees.pieces, paths.pieces, canopy),
          dispose() {
            canopy?.dispose();
            local.dispose();
            trees.dispose();
            paths.dispose();
          },
        }
      : await modules(media.bend, components)
          .then((kit) => ({
            surveyed: false,
            install: installBend.bind(null, kit.pieces),
            dispose: kit.dispose,
          }))
          .catch(() => undefined);
  if (!bend) {
    land?.dispose();
    return;
  }
  return {
    surveyed: bend.surveyed,
    pave: bend.surveyed
      ? (surface: Parameters<typeof passSurface>[0]) => passSurface(surface, canopy)
      : undefined,
    landform: bend.surveyed ? shoulders : landform,
    installBend: bend.install,
    distantForest: bend.surveyed ? installFutatsudake : undefined,
    landscape: land && { pieces: land.pieces, installRidge },
    dispose() {
      land?.dispose();
      bend.dispose();
    },
  };
}
