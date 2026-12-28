import type { BuiltVehicleMeshes } from './vehicle-rig';
import type { CitySky } from './city-sky';
import type { CircuitReflection } from './circuit-reflection';
import type { HarunaReflection } from './haruna-reflection';
import { MeshStandardNodeMaterial, type Node } from 'three/webgpu';
import * as T from 'three';
import {
  dot,
  uniform,
  materialColor,
  mix,
  normalView,
  normalWorld,
  output,
  positionViewDirection,
  reflectVector,
  smoothstep,
  vec3,
  vec4,
} from 'three/tsl';

function rays() {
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

export interface MountainLight {
  readonly sky: Pick<CitySky, 'reflectedLight'>;
  readonly field: Pick<CircuitReflection, 'nightCanopy'>;
  readonly camera: T.Camera;
  readonly reflection?: Pick<HarunaReflection, 'amount' | 'optics'> | undefined;
}

// Keep the running lamps and the brake signal on the same tick. The diffuse
// fringe reads from the physical emitting pieces so it moves with the shell.
export function nightOptics(
  car: Pick<BuiltVehicleMeshes, 'bodyMat' | 'glassMat' | 'brakeMat'>,
  body: T.Object3D,
  { sky, field, camera, reflection }: MountainLight,
  annular = false,
) {
  const map = rays();
  const strength = uniform(0);
  const originals = new Map<MeshStandardNodeMaterial, Node | null>();
  const leaves = field.nightCanopy();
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
    originals.set(mat, mat.outputNode);
    mat.outputNode = vec4(base.rgb.add(spec.mul(strength)), base.a);
    mat.needsUpdate = true;
  }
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
    lamp.name = 'Tail scatter';
    lamp.position.copy(p);
    lamp.position.z += 0.065;
    if (annular) lamp.scale.set(0.438, 0.361, 1);
    else lamp.scale.set(1.17, 0.83, 1);
    sprites.push(lamp);
  });
  body.add(...sprites);
  const look = new T.Vector3();

  beam.visible = false;
  return {
    update(glow: number) {
      const night = T.MathUtils.smoothstep(glow, 0.65, 1);
      strength.value = night * (1 - (reflection?.amount ?? 0));
      if (night === 0) {
        beam.visible = false;
        return;
      }
      body.updateWorldMatrix(true, false);
      body.worldToLocal(look.copy(camera.position)).normalize();
      beam.opacity =
        night *
        (annular ? 0.316 : 1) *
        T.MathUtils.smoothstep(look.z, 0.25, 0.84) *
        (car.brakeMat.emissiveIntensity > 1 ? 0.61 : 0.146);
      beam.visible = beam.opacity > 0;
    },
    dispose() {
      for (const lamp of sprites) lamp.removeFromParent();
      beam.dispose();
      map.dispose();
      for (const [mat, node] of originals) {
        mat.outputNode = node;
        mat.needsUpdate = true;
      }
    },
  };
}
