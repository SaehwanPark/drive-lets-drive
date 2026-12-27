import type { PassTerrain } from '../../../src/audio/pass/terrain';
import { Stone } from '../../../src/audio/pass/scatter';
export class Mean extends Stone {
  protected reflect(p: PassTerrain, t: number) {
    const reach = 0.82 + 0.18 * Math.min(1.4, 5.27 / p.range);
    this.early.delayTime.setTargetAtTime((2 * p.range) / 343, t, 0.038);
    const level = (p.view === 'cockpit' ? 0.23 : 0.39) * p.wall * reach + 0.098 * p.trees;
    this.presence.gain.setTargetAtTime(level, t, 0.029);
  }
}
