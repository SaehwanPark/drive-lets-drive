import * as T from 'three';
import { MeshBatch, type Disposable } from '../../../src/renderer/mesh-batch';
import type { grove } from '../../../src/renderer/circuit-grove';
import type { relief } from '../../../src/renderer/circuit-relief';
import type { Track } from '../../../src/shared/circuit/track';
import { revetment } from './revetment';
import { aperture } from './aperture';

export type Study = {
  track: Track;
  field: ReturnType<typeof relief>;
  stands: ReturnType<typeof grove>;
  shell: MeshBatch;
  film: MeshBatch;
};
export function mock(
  track: Track,
  field: Study['field'],
  stands: Study['stands'],
  scene: T.Scene,
  resources: Disposable[],
) {
  const shell = new MeshBatch(),
    film = new MeshBatch();
  if (document.body.dataset.cut === 'revetment') revetment({ track, field, stands, shell, film });
  else if (document.body.dataset.cut === 'aperture')
    aperture({ track, field, stands, shell, film });
  else throw Error('Unknown plan');
  for (const b of [shell, film]) {
    const geo = b.build();
    const mat =
      b === shell
        ? new T.MeshStandardMaterial({ vertexColors: true, side: T.DoubleSide })
        : new T.MeshBasicMaterial({ vertexColors: true, side: T.DoubleSide });
    const mesh = new T.Mesh(geo, mat);
    mesh.castShadow = b === shell;
    mesh.receiveShadow = true;
    scene.add(mesh);
    resources.push(geo, mat);
  }
}
