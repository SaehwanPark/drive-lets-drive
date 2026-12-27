import type { RendererController } from '../../../src/renderer';
import type { Battle } from '../../../src/core/competition/battle';
import { clamp } from '../../../src/shared/math';

// Read the front/rear reaction and recover upward with the suspension.
// The dipped beam and tail spill remain attached to the contact plane.
export function load(r: RendererController, game: Battle) {
  const car = game.field.cars[0]!,
    v = car.state;
  let pitch = 0,
    roll = 0,
    brake = 0;
  return () => {
    const camera = r['cameraRig'].camera;
    const g = v.weightTransfer;
    brake += 0.19 * (clamp(-g.longG, 0, 1) - brake);
    roll += 0.063 * (clamp(g.latG, -1, 1) * 0.034 - roll);
    pitch += 0.11 * (clamp(g.longG, -1, 1) * 0.061 - pitch);
    camera.position.y += 0.31 * brake;
    camera.rotateX(pitch);
    camera.rotateZ(roll);
    const rear = r['built'].rear!,
      beam = r['headlights']!;
    rear['lamps'].value.z *= 1.18 + brake * 1.62;
    beam.intensity *= 0.88 + brake * 0.32;
    beam.color.setHex(0xffe8c1);
    return [1 + brake * 0.18 + v.engineLoad * 0.11, 0.94] as const;
  };
}
