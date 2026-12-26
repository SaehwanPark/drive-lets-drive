import { wheelRadius } from '../../../src/shared/presets';
import * as T from 'three';
import type { CircuitOpponent } from '../../../src/renderer/circuit-opponent';
import type { BuiltVehicleMeshes } from '../../../src/renderer/vehicle-rig';

// Follow existing skeleton instead. The left tyre of the one-material car
// is a mirrored instance. Undo that half turn and separate steer from roll.
export function bones(
  _scene: T.Scene,
  rival: CircuitOpponent,
  model: BuiltVehicleMeshes,
  ground = false,
) {
  const frame = rival['chassis'];
  frame.add(model.root);
  const carriers = rival.wheels.map((joint, i) => {
    const holder = new T.Group();
    joint.add(holder);
    holder.add(model.wheelPivots[i]!);
    return holder;
  });
  return {
    pose() {
      for (let i = 0; i < 4; i++) {
        const angle = rival.car.state.wheels[i]!.spinAngleRad;
        carriers[i]!.rotation.set(angle, i % 2 === 0 ? Math.PI : 0, 0, 'YXZ');
        model.wheelSpinners[i]!.rotation.x = -angle;
        if (ground)
          model.wheelPivots[i]!.position.y =
            rival.car.state.tick <= 1
              ? wheelRadius(rival.car.spec, i) - rival.car.loc.height - rival.wheels[i]!.position.y
              : 0;
      }
    },
    dispose() {
      model.root.removeFromParent();
      for (const carrier of carriers) carrier.removeFromParent();
    },
  };
}
