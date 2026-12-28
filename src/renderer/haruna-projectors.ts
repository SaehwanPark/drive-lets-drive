import * as T from 'three';
import { projectX, projectY, projectZ } from './skycrest-signals';
import type { BuiltVehicleMeshes } from './vehicle-rig';

const aperture = 0.852;
const tangent = Math.tan(aperture);

// Tangent space of each projector. At the right-hand cutoff the top
// of the beam falls 10 mm per metre. Lift the left, nearside verge.
// The two broad near pools converge before the concentrated far throw.
export function dippedPattern(x: number, y: number) {
  const elbow = T.MathUtils.smoothstep(-x, -0.015, 0.129);
  const limit = 0.028 + elbow * 0.024;
  const cut = 1 / (1 + Math.exp((y - limit) * 177));
  const taper = 1 / (1 + 3.03 * x * x);
  const hot = Math.exp(-43 * (x + 0.014) ** 2 - 763 * (y - 0.014) ** 2);
  const spread = Math.exp(-4.6 * x * x - 122 * (y + 0.018) ** 2);
  const verge = Math.exp(-18 * (x + 0.317) ** 2 - 184 * (y + 0.013) ** 2);
  const near = Math.exp(-3.2 * x * x - 41 * (y + 0.139) ** 2);
  // Nearside fan below the cutoff. It reaches the inside line a few
  // metres from the car without tracking the bend or aiming past it.
  const apron = Math.exp(-9.6 * (x + 0.726) ** 2 - 151 * (y + 0.106) ** 2);
  const spill = Math.exp(-3.2 * x * x - 16 * y * y);
  return Math.min(
    1,
    (0.528 * hot + 0.39 * spread + 0.137 * verge + 0.082 * near + 0.129 * apron) * cut * taper +
      0.017 * spill,
  );
}
function distribution() {
  const size = 512;
  const pixels = new Uint8Array(size * size * 4);
  const slope = (i: number) => (((i + 0.5) * 2) / size - 1) * tangent;
  for (let y = 0; y < size; y++) {
    for (let x = 0; x < size; x++) {
      const value = Math.round(255 * dippedPattern(slope(x), slope(y)));
      const k = 4 * (y * size + x);
      pixels[k] = pixels[k + 1] = pixels[k + 2] = value;
      pixels[k + 3] = 255;
    }
  }
  const map = new T.DataTexture(pixels, size, size);
  map.magFilter = map.minFilter = T.LinearFilter;
  map.needsUpdate = true;
  return map;
}

// Lens poles in headlights.py, relative to the physical chassis origin.
// Align the long throw with the grade, not a horizontal world plane.
// The shorter throw picks up nose motion under braking through the mount.
export function projectors(
  scene: T.Scene,
  car: Pick<BuiltVehicleMeshes, 'root' | 'bodyTiltGroup' | 'blobShadow'>,
  illuminate?: (point: T.Vector3, axis: T.Quaternion, power: number) => void,
) {
  const map = distribution();
  const pair = [-1, 1].map((side) => {
    const lamp = new T.SpotLight(0xffedd3, 0, 88, aperture, 0.86, 0.79);
    lamp.name = side < 0 ? 'Skycrest dipped L' : 'Skycrest dipped R';
    lamp.castShadow = true;
    lamp.shadow.mapSize.set(1024, 1024);
    lamp.shadow.normalBias = 0.012;
    lamp.shadow.bias = -0.000021;
    lamp.shadow.camera.near = 0.258;
    lamp.map = map;
    lamp.visible = false;
    scene.add(lamp, lamp.target);
    return { side, lamp };
  });
  const mount = new T.Quaternion();
  const aim = new T.Quaternion();
  const centre = new T.Vector3();
  return {
    update(amount: number, night: number) {
      const surface = car.blobShadow.quaternion;
      mount.multiplyQuaternions(car.root.quaternion, car.bodyTiltGroup.quaternion);
      aim.copy(surface).slerp(mount, 0.241);
      const power = amount * night ** 3;
      centre.set(0, projectY, projectZ).applyQuaternion(mount).add(car.root.position);
      illuminate?.(centre, aim, power);
      for (const { lamp, side } of pair) {
        lamp.intensity = 267 * power;
        // Changing the visible light list at the cut forces the whole road
        // to acquire new shaders while the driver is already braking.
        // Keep the same pair in a night scene. Both beams and their shadow
        // updates stay off beyond the taper, where the pass lamp takes over.
        lamp.visible = night > 0;
        lamp.shadow.autoUpdate = power > 0;
        if (!lamp.visible) continue;
        lamp.position
          .set(side * projectX, projectY, projectZ)
          .applyQuaternion(mount)
          .add(car.root.position);
        lamp.shadow.camera.up.set(0, 1, 0).applyQuaternion(aim);
        lamp.target.position
          .set(side * 0.018, -0.038, -1)
          .applyQuaternion(aim)
          .add(lamp.position);
      }
    },
    dispose() {
      for (const { lamp } of pair) {
        lamp.removeFromParent();
        lamp.target.removeFromParent();
        lamp.dispose();
      }
      map.dispose();
    },
  };
}
