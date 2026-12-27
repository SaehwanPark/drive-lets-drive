import type { RendererController } from '../../../src/renderer';
import type { Battle } from '../../../src/core/competition/battle';
import { MeshStandardNodeMaterial, type Node } from 'three/webgpu';
import type { Mesh } from 'three';
import {
  dot,
  materialColor,
  normalView,
  normalWorld,
  output,
  positionViewDirection,
  smoothstep,
  uniform,
  vec3,
  vec4,
} from 'three/tsl';
import { smoothstep as rise } from '../../../src/shared/math';

export function rim(r: RendererController, game: Battle) {
  const a = game.field.cars[0]!,
    b = game.field.cars[1]!;
  const retro = r['built'].scene.getObjectByName('Haruna reflectors') as Mesh;
  const level = uniform(1);
  if (retro.material instanceof MeshStandardNodeMaterial && retro.material.emissiveNode) {
    retro.material.emissiveNode = (retro.material.emissiveNode as Node<'vec3'>).mul(level);
    retro.material.needsUpdate = true;
  }
  for (const car of [r['built'].vehicle, r['rivals'][0]!['media'].current!.vehicle]) {
    for (const mat of [car.bodyMat, car.glassMat]) {
      if (!(mat instanceof MeshStandardNodeMaterial)) continue;
      const base = (mat.outputNode ?? output) as Node<'vec4'>;
      const key = dot(normalWorld, vec3(0.62, 0.63, -0.46))
        .mul(0.5)
        .add(0.5);
      const blue = vec3(0.31, 0.53, 1);
      const facing = dot(normalView, positionViewDirection).abs().oneMinus().clamp(0, 1);
      const edge = blue
        .mul(facing.pow(2.6).mul(0.55).add(0.012))
        .mul(smoothstep(-0.54, 0.48, normalWorld.y));
      const diffuse = key.pow(2.3).mul(materialColor.rgb.sqrt()).mul(0.55);
      const local = mat === car.bodyMat ? diffuse.add(edge) : edge.mul(0.28);
      mat.outputNode = vec4(base.rgb.add(local), base.a);
      mat.needsUpdate = true;
    }
  }
  return () => {
    const beam = r['headlights']!;
    beam.color.setHex(0xffeed4);
    const pass = rise(2, 10, b.loc.s - a.loc.s);
    level.value = 1 + pass * 2.7;
    beam.intensity *= 0.69;
    return [1.03 + rise(15, 88, a.state.speedKmh) * 0.14, 1 + pass * 0.15] as const;
  };
}
