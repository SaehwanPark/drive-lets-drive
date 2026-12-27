import type { RendererController } from '../../../src/renderer';
import type { Battle } from '../../../src/core/competition/battle';
import { MeshStandardNodeMaterial, type Node } from 'three/webgpu';
import * as T from 'three';
import {
  dot,
  materialColor,
  normalView,
  normalWorld,
  output,
  positionViewDirection,
  reflectVector,
  smoothstep,
  vec3,
  vec4,
} from 'three/tsl';

export function facet(r: RendererController, game: Battle) {
  const sky = r['sky']!;
  const updates: (() => void)[] = [];
  const size = 128,
    data = new Uint8Array(size * size * 4);
  for (let i = 0; i < size * size; i++) {
    const x = Math.max(0, Math.abs((((i % size) + 0.5) / size) * 2 - 1) - 0.21);
    const y = ((Math.floor(i / size) + 0.5) / size) * 2 - 1;
    const radius = Math.hypot(x * 1.28, y);
    const glow = Math.max(0, 1 - radius) ** 4 / (1 + radius * 2);
    data.set([255, 192, 167, Math.round(glow * 255)], i * 4);
  }
  const map = new T.DataTexture(data, size, size);
  map.magFilter = T.LinearFilter;
  map.needsUpdate = true;
  for (const car of [r['built'].vehicle, r['rivals'][0]!['media'].current!.vehicle]) {
    const facing = dot(normalView, positionViewDirection).abs().clamp(0, 1);
    const band = dot(normalWorld, vec3(0.386, 0.89, -0.246))
      .mul(0.5)
      .add(0.5);
    const spec = dot(reflectVector, vec3(-0.29, 0.9, 0.327))
      .max(0)
      .pow(6);
    const skycap = vec3(0.57, 0.73, 1).mul(
      spec.mul(0.13).add(facing.oneMinus().pow(3.7).mul(0.58)),
    );
    const paint = materialColor.rgb.sqrt().mul(band.pow(2).mul(0.19).add(0.021));
    const sheen = sky
      .reflectedLight()
      .mul(smoothstep(-0.4, 0.24, reflectVector.y))
      .mul(facing.mul(-0.89).add(1.26));
    for (const mat of [car.bodyMat, car.glassMat]) {
      if (!(mat instanceof MeshStandardNodeMaterial)) continue;
      const base = (mat.outputNode ?? output) as Node<'vec4'>;
      const spec = mat === car.bodyMat ? paint.add(skycap) : sheen.add(skycap.mul(0.32));
      mat.outputNode = vec4(base.rgb.add(spec), base.a);
      mat.needsUpdate = true;
    }
    const body = car.bodyTiltGroup.getObjectByName('Body')!;
    body.updateWorldMatrix(true, true);
    const dots: T.Sprite[] = [];
    const mat = new T.SpriteMaterial({
      map,
      blending: T.AdditiveBlending,
      color: 0xff3122,
      depthWrite: false,
      transparent: true,
    });
    body.traverse((m) => {
      if (
        !(m instanceof T.Mesh) ||
        m.material !== car.brakeMat ||
        !/^(Brake_|OuterStop)/.test(m.name)
      )
        return;
      m.geometry.computeBoundingBox();
      const b = m.geometry
        .boundingBox!.clone()
        .applyMatrix4(m.matrixWorld)
        .applyMatrix4(body.matrixWorld.clone().invert());
      const light = new T.Sprite(mat);
      b.getCenter(light.position);
      light.position.z = b.max.z + 0.03;
      light.scale.set(0.16 + 2.65 * (b.max.x - b.min.x), 0.64, 1);
      dots.push(light);
    });
    body.add(...dots);
    const toEye = new T.Vector3();
    updates.push(() => {
      body.updateWorldMatrix(true, false);
      body.worldToLocal(toEye.copy(r['cameraRig'].camera.position)).normalize();
      mat.opacity = Math.max(0, toEye.z) ** 2 * (car.brakeMat.emissiveIntensity > 1 ? 0.67 : 0.19);
    });
  }
  const envelope = (i: number) => {
    const v = game.field.cars[i]!.state;
    let hold = 0;
    return () => {
      hold = Math.max(hold * 0.966, v.engineLoad);
      return 1.07 + Math.max(0, hold - v.engineLoad) * 0.36;
    };
  };
  const a = envelope(0),
    b = envelope(1);
  return () => {
    for (const update of updates) update();
    const beam = r['headlights']!;
    beam.intensity *= 0.86;
    beam.color.setHex(0xffefcf);
    return [a(), b()] as const;
  };
}
