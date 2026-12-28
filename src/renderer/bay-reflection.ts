import { HalfFloatType, LinearMipmapLinearFilter, type Scene } from 'three';
import { CubeCamera, CubeRenderTarget, type WebGPURenderer } from 'three/webgpu';
import {
  cubeTexture,
  float,
  min,
  normalWorld,
  output,
  positionWorld,
  reflectVector,
  vec3,
  vec4,
} from 'three/tsl';
import { lacquer } from './skycrest-lacquer';

// Project each panel onto the bay's six inner planes. A windshield,
// moving door and sill do not see the mullions from one common point.
export function bayReflection(scene: Scene, renderer: WebGPURenderer) {
  const target = new CubeRenderTarget(512, {
    type: HalfFloatType,
    generateMipmaps: true,
    minFilter: LinearMipmapLinearFilter,
  });
  const camera = new CubeCamera(0.05, 70, target);
  camera.position.set(0, 0.98, 0);
  try {
    camera.update(renderer, scene);
  } catch (error) {
    target.dispose();
    throw error;
  }
  const ray = reflectVector;
  const centre = vec3(0, 2.78, 0);
  const delta = positionWorld.sub(centre);
  const edge = vec3(9.65, 2.78, 11.55).sub(delta.mul(ray.sign()));
  const hit = edge.div(ray.abs().max(0.0001));
  const distance = min(hit.x, min(hit.y, hit.z));
  const direction = positionWorld
    .add(ray.mul(distance))
    .sub(vec3(0, 0.98, 0))
    .normalize();
  const map = target.texture;
  return {
    target,
    finish(glass: boolean) {
      const clear = cubeTexture(map, direction, float(glass ? 0.56 : 1.46)).rgb;
      if (glass) return vec4(clear, output.a);
      const particles = cubeTexture(map, direction, float(5.19)).rgb;
      const ambient = cubeTexture(map, normalWorld, float(7.36)).rgb;
      return lacquer(clear, particles, ambient, true);
    },
  };
}
