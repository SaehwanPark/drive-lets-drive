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

export function haloTexture() {
  const size = 128;
  const data = new Uint8Array(size * size * 4);
  for (let i = 0; i < size * size; i++) {
    const x = (((i % size) + 0.5) / size) * 2 - 1,
      y = ((Math.floor(i / size) + 0.5) / size) * 2 - 1;
    const d = Math.hypot(x, y);
    const alpha =
      (Math.exp(-4 * d) +
        0.7 * Math.exp(-15 * d) +
        0.32 * Math.exp(-36 * Math.abs(y) - 2 * Math.abs(x))) *
      Math.max(0, 1 - d * d);
    data.set([255, 255, 255, Math.round(255 * Math.min(1, alpha))], 4 * i);
  }
  const tex = new T.DataTexture(data, size, size);
  tex.magFilter = T.LinearFilter;
  tex.needsUpdate = true;
  return tex;
}

export function lens(r: RendererController, game: Battle) {
  const sky = r['sky']!;
  const updates: (() => void)[] = [];
  const texture = haloTexture();
  for (const car of [r['built'].vehicle, r['rivals'][0]!['media'].current!.vehicle]) {
    for (const mat of [car.bodyMat, car.glassMat]) {
      if (!(mat instanceof MeshStandardNodeMaterial)) continue;
      const base = (mat.outputNode ?? output) as Node<'vec4'>;
      const facing = dot(normalView, positionViewDirection).abs().oneMinus().clamp(0, 1);
      const reach = smoothstep(-0.35, 0.44, reflectVector.y);
      const ray = sky.reflectedLight().mul(reach).mul(facing.pow(2).mul(1.4).add(0.24));
      const basecoat = materialColor.rgb.sqrt().mul(normalWorld.y.mul(0.56).add(0.44)).mul(0.25);
      const glint = vec3(0.29, 0.53, 0.98).mul(facing.pow(3.4)).mul(0.48);
      const spec =
        mat === car.bodyMat
          ? basecoat.add(glint).add(ray.mul(0.13))
          : ray.mul(0.68).add(glint.mul(0.34));
      mat.outputNode = vec4(base.rgb.add(spec), base.a);
      mat.needsUpdate = true;
    }
    const body = car.bodyTiltGroup.getObjectByName('Body')!;
    body.updateWorldMatrix(true, true);
    const dots: T.Sprite[] = [];
    const mat = new T.SpriteMaterial({
      map: texture,
      blending: T.AdditiveBlending,
      color: 0xff341f,
      depthTest: true,
      depthWrite: false,
      transparent: true,
    });
    body.traverse((mesh) => {
      if (
        !(mesh instanceof T.Mesh) ||
        mesh.material !== car.brakeMat ||
        !/^(Brake_|OuterStop)/.test(mesh.name)
      )
        return;
      mesh.geometry.computeBoundingBox();
      const pos = mesh.geometry.boundingBox!.getCenter(new T.Vector3());
      mesh.localToWorld(pos);
      body.worldToLocal(pos);
      const dot = new T.Sprite(mat);
      dot.position.copy(pos);
      dot.position.z += 0.085;
      dot.scale.set(Math.abs(pos.x) < 0.52 && Math.abs(pos.x) > 0.45 ? 1.3 : 0.95, 0.77, 1);
      dots.push(dot);
    });
    if (!dots.length) throw Error('No brake lenses');
    body.add(...dots);
    updates.push(() => {
      mat.opacity = car.brakeMat.emissiveIntensity > 1 ? 0.71 : 0.23;
    });
  }
  const a = game.field.cars[0]!,
    b = game.field.cars[1]!;
  let own = 1,
    other = 1;
  return () => {
    for (const update of updates) update();
    const beam = r['headlights']!;
    beam.intensity *= 0.79;
    own += (1.06 + (a.state.brakingLightsOn ? 0.16 : 0.08 * a.state.engineLoad) - own) * 0.19;
    other += (1.06 + (b.state.brakingLightsOn ? 0.26 : 0.13 * b.state.engineLoad) - other) * 0.19;
    return [own, other] as const;
  };
}
