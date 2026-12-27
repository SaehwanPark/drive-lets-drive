import * as THREE from 'three';
import type { CarId } from '../shared/fleet';
import type { VehicleMedia } from '../shared/vehicle-media';
import type { Disposable } from './mesh-batch';
import type { RivalView } from './circuit-opponent';
import type { ActiveRenderer } from './create-renderer';
import type { MountainLight } from './haruna-optics';
import type { CitySky } from './city-sky';
import type { CircuitReflection } from './circuit-reflection';
import { buildVehicleMeshes, updateSignalLights } from './vehicle-rig';
import { prepareVehicle } from './vehicle-parts';

export interface FieldLight {
  renderer: ActiveRenderer;
  passLight?: MountainLight | undefined;
  sky: CitySky | null;
  skyline: CircuitReflection | undefined;
}

export type OpponentModel = Awaited<ReturnType<typeof prepareOpponent>>;

// The fallback stays on screen until this particular car is complete.
// Wheel pivots and contact patches use world space, outside the chassis.
export async function prepareOpponent(
  scene: THREE.Scene,
  car: RivalView,
  color: number,
  id: CarId,
  media: Pick<VehicleMedia, 'shell' | 'grain' | 'finish'>,
  { renderer, sky, skyline, passLight }: FieldLight,
  signal: AbortSignal,
) {
  const owned: Disposable[] = [];
  try {
    const group = new THREE.Group();
    const vehicle = buildVehicleMeshes(car.spec, owned, true, !!(sky && skyline));
    if (sky && skyline) vehicle.coat((glass) => skyline.finish(glass, sky), sky.ambient);
    vehicle.bodyMat.color.setHex(color);
    const parts = await prepareVehicle(media, vehicle, renderer, signal, id, passLight);
    return {
      group,
      vehicle,
      parts,
      attach() {
        parts.attach();
        group.add(vehicle.root, ...vehicle.wheelPivots, vehicle.tyreShadows);
        scene.add(group);
      },
      update(chassis: THREE.Group, glow: number, headlight: number, on: boolean, dt: number) {
        const { state: v, loc } = car;
        vehicle.root.position.copy(chassis.position);
        vehicle.root.quaternion.copy(chassis.quaternion);
        vehicle.bodyTiltGroup.rotation.set(
          v.track ? 0 : v.weightTransfer.visualPitchRad,
          0,
          v.track ? 0 : v.weightTransfer.visualRollRad,
        );
        const start = v.tick <= 1;
        if (start) vehicle.circuitShadow!.update(vehicle.blobShadow, vehicle.root, loc, true);
        vehicle.positionWheels(v.wheels, start);
        updateSignalLights(vehicle, v, glow);
        vehicle.headMat.emissiveIntensity = headlight;
        parts.animate(undefined, on, dt, v);
        parts.observe(glow);
      },
      dispose() {
        group.removeFromParent();
        parts.dispose();
        for (const asset of owned) asset.dispose();
      },
    };
  } catch (error) {
    for (const asset of owned) asset.dispose();
    throw error;
  }
}
