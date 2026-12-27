import { DriveSound } from '../../../src/audio/drive-sound';
import { TrafficSound } from '../../../src/audio/traffic-sound';
import { createNpcRenderBuffer } from '../../../src/shared/phase2-types';
import { cycle, length } from './trace';
import { pcm } from '../motor/trace';
import type { VehicleSnapshot } from '../../../src/shared/types';

export async function render() {
  const ctx = new OfflineAudioContext(2, length * 400, 48000);
  const local = new DriveSound(ctx, ctx.destination, ctx.createGain(), 'idr');
  const points: number[][] = [];
  const sides = [1, -1].map((sign) => {
    const room = new OfflineAudioContext(2, length * 400, 48000);
    const cars = {
      ...createNpcRenderBuffer(1),
      models: ['idr'] as const,
      powertrains: [] as Readonly<VehicleSnapshot>[],
      firingHz: new Float32Array(1),
    };
    cars.count = 1;
    let remote: TrafficSound | undefined;
    let ear: VehicleSnapshot | undefined;
    return {
      draw(v: Readonly<VehicleSnapshot>, t: number) {
        if (!remote) {
          cars.powertrains.push(v);
          remote = new TrafficSound(room, room.destination, true, cars);
          ear = {
            ...v,
            position: { x: 0, y: 0, z: 0 },
            rotation: { x: 0, y: 0, z: 0, w: 1 },
            linearVelocity: { x: 0, y: 0, z: 0 },
            freelookYaw: 0,
          };
        }
        const distance = sign * Math.min(25, Math.max(-25, (6 - t) * 10));
        cars.posX[0] = -sign * 3;
        cars.posZ[0] = 6.905 + distance;
        cars.speedMs[0] = v.speedMs;
        ear!.linearVelocity.z = -(v.speedMs + (Math.abs(distance) < 25 ? -sign * 10 : 0));
        const drop = sign === 1 && t >= 11 && t < 11.75;
        remote.update(ear!, t, drop ? undefined : cars, 'chase');
        const p = remote['electric']?.[0]?.['anchors'];
        if (p && (t === 5 || t === 6 || t === 7)) points.push([t, sign, p.x, p.z, p.endX, p.endZ]);
      },
      async finish() {
        const buffer = await room.startRendering();
        remote?.dispose();
        return pcm(buffer);
      },
    };
  });
  const trace = await cycle((v) => {
    if (v.tick % 2) return;
    const t = (v.tick - 2) / 120;
    local.update(v, t, false, 'chase');
    for (const s of sides) s.draw(v, t);
  });
  const [drive, left, right] = await Promise.all([
    ctx.startRendering().then(pcm),
    sides[0]!.finish(),
    sides[1]!.finish(),
  ]);
  local.electric?.dispose();
  return { trace, drive, left, right, points };
}
