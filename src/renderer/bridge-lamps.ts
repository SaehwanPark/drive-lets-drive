import * as T from 'three';
import { falloff } from './light-pools';
import type { MarketBridge } from './market-bridge';
import type { StreetJob } from './street-kit';

// Light the deck from the cluster of opal globes on each pier.
// The walk behind the rail stays dark enough to see through the gaps.
export function pierLights(bridge: MarketBridge, { group, owned }: StreetJob) {
  const map = falloff(6.5);
  const options = { map, transparent: true, depthWrite: false, blending: T.AdditiveBlending };
  const glow = new T.SpriteMaterial({ ...options, color: 0xffcd95 });
  const spill = new T.MeshBasicMaterial({ ...options, color: 0xffbf81 });
  const ground = new T.PlaneGeometry(17, 8.2).rotateX(-Math.PI / 2);
  owned.push(map, glow, spill, ground);
  for (const {
    center: [x, y, z],
  } of bridge.fittings.jobs.get('Standard') ?? []) {
    const beam = new T.Mesh(ground, spill);
    beam.position.set(x, 0.04, z - Math.sign(z) * 4.41);
    const cluster = new T.Sprite(glow);
    cluster.position.set(x, y + 3.782, z);
    cluster.scale.set(3.85, 3.49, 1);
    group.add(cluster, beam);
  }
  return (night: number) => {
    glow.opacity = 0.342 * night;
    spill.opacity = 0.235 * night;
  };
}
