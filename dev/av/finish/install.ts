import { foil } from './foil';
import { casing } from './casing';
import { shoulder } from './shoulder';
import { bounce } from './bounce';
import type { RendererController } from '../../../src/renderer';
import { carId } from '../../../src/shared/fleet';
import { modelFor } from '../../../src/shared/vehicle-media';
import { TIME_STAGE_META } from '../../../src/shared/time-cycle';
import { prepareVehicle } from '../../../src/renderer/vehicle-parts';
import type { Disposable } from '../../../src/renderer/mesh-batch';
import { buildVehicleMeshes, updateSignalLights } from '../../../src/renderer/vehicle-rig';
import { rig } from './rig';
import { bones } from './bones';
import { matte } from './matte';

export async function install(r: RendererController, style: string) {
  const rival = r['rivals'][0]!,
    { spec, state } = rival.car;
  const id = carId(spec);
  const { skyline, scene } = r['built'],
    sky = r['sky'];
  const owned: Disposable[] = [];
  const vehicle = buildVehicleMeshes(spec, owned, true, !!(skyline && sky));
  if (skyline && sky) vehicle.coat((glass) => skyline.finish(glass, sky), sky.ambient);
  vehicle.plateMesh.material.map = null;
  vehicle.plateMesh.material.color.setHex(0xaba99f);
  vehicle.bodyMat.color.setHex(0xff6537);
  const parts = await prepareVehicle(
    modelFor(id)!,
    vehicle,
    r['renderer'],
    new AbortController().signal,
    id,
  );
  parts.attach();
  matte(vehicle);
  const overlay = ['shoulder', 'foil', 'casing'].includes(style)
    ? shoulder(vehicle)
    : style === 'bounce'
      ? bounce(vehicle, r['built'])
      : undefined;
  if (style === 'casing') casing(vehicle);
  if (style === 'foil') foil(vehicle);
  const mount = (style === 'rig' || ['shoulder', 'foil', 'casing'].includes(style) ? rig : bones)(
    scene,
    rival,
    vehicle,
    !!overlay,
  );
  return {
    vehicle,
    overlay,
    update() {
      r['rivalWheels']!['mesh'].visible = false;
      rival['shell'].visible = false;
      mount.pose();
      updateSignalLights(vehicle, state, r['glow']);
      const light = TIME_STAGE_META[r.circuitTime].lighting;
      vehicle.headMat.emissiveIntensity = light.headlightIntensity;
      overlay?.update();
      parts.animate(undefined, light.nightGlowFactor > 0, 1 / 60);
    },
    dispose() {
      overlay?.dispose();
      mount.dispose();
      parts.dispose();
      for (const asset of owned) asset.dispose();
    },
  };
}
