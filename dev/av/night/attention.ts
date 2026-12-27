import type { RendererController } from '../../../src/renderer';
import type { Battle } from '../../../src/core/competition/battle';
import * as THREE from 'three';
import { clamp, smoothstep } from '../../../src/shared/math';

// A turn in the opponent's trajectory precedes our rotation. Follow that
// turn and let the nearest brake lamp spill over the shoulder.
export function attention(r: RendererController, game: Battle) {
  const a = game.field.cars[0]!,
    b = game.field.cars[1]!;
  const pool = new THREE.PointLight(0xff321a, 0, 7, 1.75);
  r['built'].scene.add(pool);
  const target = new THREE.Vector3();
  let yaw = 0,
    tilt = 0;
  return () => {
    const camera = r['cameraRig'].camera;
    const other = r['rivals'][0]!['chassis'];
    const ds = b.loc.s - a.loc.s;
    const v = b.state;
    const active = smoothstep(0, 7, ds) * (1 - smoothstep(30, 55, ds));
    camera.updateMatrixWorld();
    target.copy(other.position).applyMatrix4(camera.matrixWorldInverse);
    const error = Math.atan2(target.x, Math.max(2, -target.z));
    yaw += 0.15 * (active * clamp(error * 0.57, -0.19, 0.19) - yaw);
    tilt += 0.09 * (active * (0.022 + (v.brakingLightsOn ? 0.022 : 0)) - tilt);
    camera.rotateY(-yaw);
    camera.rotateX(-tilt);
    pool.position
      .set(0, 0.34, b.spec.halfLengthM + 0.26)
      .applyQuaternion(other.quaternion)
      .add(other.position);
    pool.intensity = active * (v.brakingLightsOn ? 3.6 : 0.21);
    return [1 - 0.12 * active, 1 + active * (v.brakingLightsOn ? 1.84 : 1.48)] as const;
  };
}
