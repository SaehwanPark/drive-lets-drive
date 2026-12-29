import * as T from 'three';
import { streetRanges, type StreetRange } from './street-range';
import type { Disposable, Point } from './mesh-batch';
import { NearbyInstances, type Placement } from './nearby-instances';
import type { BlockDesign } from './block-design';

export type StreetJob = {
  group: T.Group;
  range: StreetRange;
  nearby: NearbyInstances[];
  owned: Disposable[];
};
export function faceOf(b: BlockDesign, side: number) {
  const yaw = (b.yawRad ?? 0) + side * Math.PI * 0.5;
  const depth = side % 2 ? b.halfWidthX : b.halfLengthZ;
  const s = Math.sin(yaw),
    c = Math.cos(yaw);
  function at(x: number, y: number, out = 0): Point {
    return [b.centerX + c * x + s * (depth + out), y, b.centerZ - s * x + c * (depth + out)];
  }
  return { yaw, at };
}
export class StreetParts<K extends string> {
  readonly jobs = new Map<K, Placement[]>();
  add(name: K, center: Point, yaw: number, size: Point = [1, 1, 1], color = 0xffffff) {
    const batch = this.jobs.get(name) ?? [];
    batch.push({ center, size, color, yaw });
    this.jobs.set(name, batch);
  }
  install(prefix: string, kit: Record<K, T.BufferGeometry>, emit: readonly K[], job: StreetJob) {
    const lights: T.Color[] = [];
    const { range, owned, group, nearby } = job;
    for (const [key, entries] of this.jobs) {
      const light = emit.includes(key);
      const options = { vertexColors: true, side: T.DoubleSide };
      const material = light
        ? range.light(streetRanges.trim, options)
        : range.surface(streetRanges.trim, { ...options, roughness: 0.69, metalness: 0.08 });
      if (light) lights.push(material.color);
      const object = new NearbyInstances(entries, kit[key].clone(), material, streetRanges.trim);
      object.mesh.name = prefix + ' ' + key;
      object.mesh.receiveShadow = object.mesh.castShadow = !light;
      group.add(object.mesh);
      owned.push(object);
      nearby.push(object);
    }
    return (night: number) => {
      for (let i = 0; i < lights.length; i++) lights[i]!.setScalar(0.67 + night * 1.34);
    };
  }
}
