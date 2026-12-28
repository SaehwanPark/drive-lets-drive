import { HalfFloatType, LinearMipmapLinearFilter, type Scene } from 'three';
import { CubeCamera, CubeRenderTarget, type WebGPURenderer } from 'three/webgpu';
import {
  cubeTexture,
  float,
  max,
  min,
  mix,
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
      const clear = cubeTexture(map, direction, float(glass ? 1.41 : 1.28)).rgb;
      const particles = cubeTexture(map, direction, float(5.36)).rgb;
      // Include the room surrounding each strip in its image. Scatter
      // occurs before the glazing or metallic layers attenuate the light.
      const image = mix(clear, particles, glass ? 0.22 : 0.15);
      const peak = max(image.r, max(image.g, image.b));
      const reflected = image.div(peak.mul(glass ? 0.38 : 0.58).add(1));
      if (glass) return vec4(reflected, output.a);
      // Integrate both banks of high windows. A single lookup along
      // the door normal only sees the dark enamel below the sill.
      const light = vec3(0.84, 0.31, 0);
      const opposite = vec3(-0.84, 0.31, 0);
      const north = cubeTexture(map, opposite, float(6.87)).rgb;
      const south = cubeTexture(map, light, float(6.87)).rgb;
      const fill = mix(north, south, normalWorld.x.mul(0.41).add(0.5));
      const ambient = cubeTexture(map, normalWorld, float(7.28)).rgb;
      return lacquer(reflected, particles, ambient.add(fill.mul(1.31)), true);
    },
  };
}
