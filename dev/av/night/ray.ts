import type { RendererController } from '../../../src/renderer';
import type { Battle } from '../../../src/core/competition/battle';
import { MeshStandardNodeMaterial, type Node } from 'three/webgpu';
import * as T from 'three';
import {
  dot,
  float,
  materialColor,
  max,
  mix,
  normalView,
  normalWorld,
  output,
  positionViewDirection,
  positionWorld,
  reflectVector,
  smoothstep,
  texture,
  vec2,
  vec3,
  vec4,
} from 'three/tsl';

export function rays() {
  const n = 128,
    data = new Uint8Array(n * n * 4);
  for (let i = 0; i < n * n; i++) {
    const x = (((i % n) + 0.5) / n) * 2 - 1,
      y = ((Math.floor(i / n) + 0.5) / n) * 2 - 1;
    const radius = Math.hypot(x, y);
    const bloom =
      (Math.exp(-radius * 4.2) + 0.35 * Math.exp(-radius * radius * 57)) * Math.max(0, 1 - radius);
    const streak = Math.exp(-Math.abs(y) * 57) * 0.33 * (1 - Math.abs(x)) ** 2;
    data.set([255, 158, 104, Math.round(255 * Math.min(1, bloom + streak))], i * 4);
  }
  const map = new T.DataTexture(data, n, n);
  map.magFilter = map.minFilter = T.LinearFilter;
  map.needsUpdate = true;
  return map;
}

export function ray(r: RendererController, game: Battle) {
  const sky = r['sky']!,
    field = r['built'].skyline!;
  const masks: (() => void)[] = [];
  const map = rays();
  for (const car of [r['built'].vehicle, r['rivals'][0]!['media'].current!.vehicle]) {
    const pos = positionWorld.xz.sub(vec2(field['x'], field['z'])).div(4).add(0.5);
    const size = vec2(field['width'], field['depth']);
    let leaves: Node<'float'> = float(0);
    for (const d of [4, 6, 9, 12, 15, 19, 24, 30, 37, 45, 56, 68]) {
      const sample = texture(field.field, pos.add(reflectVector.xz.mul(d / 4)).div(size));
      const above = sample.r
        .mul(field['metres'])
        .sub(sample.g.mul(positionWorld.y.add(reflectVector.y.mul(d))));
      leaves = max(leaves, smoothstep(-0.56, 0.86, above).mul(sample.g));
    }
    const y = reflectVector.y;
    const skyColor = sky.reflectedLight().mul(vec3(0.79, 0.97, 1.18));
    const crown = mix(vec3(1, 1, 1), vec3(0.11, 0.19, 0.18), leaves);
    const light = skyColor.mul(crown).mul(smoothstep(-0.17, 0.32, y));
    const edge = dot(normalView, positionViewDirection).abs().oneMinus().clamp(0, 1);
    const line = vec3(0.36, 0.55, 0.94).mul(edge.pow(3.3)).mul(0.26);
    const tone = materialColor.rgb
      .sqrt()
      .mul(normalWorld.y.mul(0.63).add(0.37).max(0))
      .mul(leaves.mul(-0.056).add(0.123));
    for (const mat of [car.bodyMat, car.glassMat]) {
      if (!(mat instanceof MeshStandardNodeMaterial)) continue;
      const base = (mat.outputNode ?? output) as Node<'vec4'>;
      const spec =
        mat === car.bodyMat
          ? tone.add(line).add(light.mul(0.51))
          : light.mul(edge.mul(1.02).add(0.37)).add(line.mul(0.32));
      mat.outputNode = vec4(base.rgb.add(spec), base.a);
      mat.needsUpdate = true;
    }
    const body = car.bodyTiltGroup.getObjectByName('Body')!;
    body.updateWorldMatrix(true, true);
    const sprites: T.Sprite[] = [];
    const beam = new T.SpriteMaterial({
      map,
      color: 0xff391c,
      depthWrite: false,
      transparent: true,
      blending: T.AdditiveBlending,
    });
    body.traverse((mesh) => {
      if (
        !(mesh instanceof T.Mesh) ||
        mesh.material !== car.brakeMat ||
        !/^(Brake_|OuterStop)/.test(mesh.name)
      )
        return;
      const bounds = new T.Box3().setFromObject(mesh);
      const p = body.worldToLocal(bounds.getCenter(new T.Vector3()));
      const lamp = new T.Sprite(beam);
      lamp.position.copy(p);
      lamp.position.z += 0.065;
      lamp.scale.set(1.17, 0.83, 1);
      sprites.push(lamp);
    });
    body.add(...sprites);
    const look = new T.Vector3();
    masks.push(() => {
      body.updateWorldMatrix(true, false);
      body.worldToLocal(look.copy(r['cameraRig'].camera.position)).normalize();
      beam.opacity =
        T.MathUtils.smoothstep(look.z, 0.25, 0.84) *
        (car.brakeMat.emissiveIntensity > 1 ? 0.61 : 0.146);
    });
  }
  const a = game.field.cars[0]!.state,
    b = game.field.cars[1]!.state;
  return () => {
    for (const update of masks) update();
    r['headlights']!.intensity *= 0.72;
    return [
      1 + (a.brakingLightsOn ? 0.146 : a.engineLoad * 0.108),
      1 + (b.brakingLightsOn ? 0.25 : b.engineLoad * 0.14),
    ] as const;
  };
}
