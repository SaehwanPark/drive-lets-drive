import * as T from 'three';
import { type Node } from 'three/webgpu';
import { cameraPosition, mix, positionWorld, smoothstep, texture, vec2, vec3 } from 'three/tsl';
import { smoothstep as ramp } from '../shared/math';
import type { Survey } from './eifel-grid';

// Aligned to the existing 32 m terrain boundary, wholly inside the
// contiguous 8 m DGM/DOM block east of the Wehrseifen braking approach.
export const valleyBounds = { west: -800, east: 4992, north: -5984, south: -3040 };

export function wehrApproach(x: number, z: number) {
  return 1 - ramp(100, 228, Math.hypot(x + 470, z + 4660));
}

export function eastWindow(ray: Node<'vec3'>, distance: Node<'float'>) {
  const { east, north, south } = valleyBounds;
  const end = cameraPosition.xz.add(ray.xz.mul(distance));
  const margin = end.x.negate().add(east).min(end.y.sub(north)).min(end.y.negate().add(south));
  // The eye is always east of the west edge. Fade before the last
  // measured triangle even when turning north on the way into the bend.
  return smoothstep(0.63, 0.85, ray.x).mul(smoothstep(48, 256, margin));
}

// An elevated surface can also be a roof. Only use the local covered
// fraction and excess height as a material cue, never as additional relief.
export function valleyCover(survey: Survey) {
  const { west, north, east, south } = valleyBounds;
  const width = (east - west) / 8 + 1;
  const height = (south - north) / 8 + 1;
  const pixels = new Uint8Array(width * height * 2);
  for (let j = 0; j < height; j++) {
    for (let i = 0; i < width; i++) {
      const profile = survey.sample(west + i * 8, north + j * 8);
      // A missing cell must not turn into a facet spanning a hole.
      if (!profile) return;
      const k = 2 * (j * width + i);
      pixels[k] = Math.round(255 * profile.cover * ramp(4, 14, profile.height));
      pixels[k + 1] = Math.round(255 * profile.wet);
    }
  }
  const map = new T.DataTexture(pixels, width, height, T.RGFormat);
  map.minFilter = map.magFilter = T.LinearFilter;
  map.needsUpdate = true;
  return map;
}

export function valleyEarth(cover: T.DataTexture, light: Node<'float'>) {
  const { west, north } = valleyBounds;
  const { width, height } = cover.image;
  const uv = positionWorld.xz.sub(vec2(west - 4, north - 4)).div(vec2(8 * width, 8 * height));
  const site = texture(cover, uv);
  const diffuse = mix(vec3(0.235, 0.264, 0.129), vec3(0.072, 0.124, 0.068), site.r);
  return diffuse.mul(light.pow(2.3).mul(0.78).add(0.22)).mul(site.g.mul(-0.16).add(1));
}
