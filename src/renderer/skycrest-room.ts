import * as T from 'three';
import { mountainPreset } from '../shared/mountain-cars';
import { modelFor } from '../shared/vehicle-media';
import type { Disposable } from './mesh-batch';
import { createActiveRenderer } from './create-renderer';
import { buildVehicleMeshes } from './vehicle-rig';
import { prepareVehicle } from './vehicle-parts';
import { bayLens } from './bay-lens';
import { serviceBay } from './service-bay';

export async function openSkycrestRoom(container: HTMLElement, abort: AbortSignal) {
  const model = modelFor('r32');
  if (!model) throw Error('Missing Skycrest');
  const scene = new T.Scene();
  const lens = new T.PerspectiveCamera(21, 1.6, 0.045, 60);
  const renderer = await createActiveRenderer(container);
  const owned: Disposable[] = [renderer];
  function dispose() {
    for (let i = owned.length - 1; i >= 0; i--) owned[i]!.dispose();
    owned.length = 0;
  }

  try {
    abort.throwIfAborted();
    const spec = mountainPreset('r32');
    const rig = buildVehicleMeshes(spec, owned, false, renderer.backendName.startsWith('WebGPU'));
    const kit = await prepareVehicle(model, rig, renderer, abort, 'r32', undefined, 'bay');
    owned.push(kit);
    abort.throwIfAborted();
    const finish = serviceBay(scene, renderer, owned);
    if (finish) rig.coat(finish);
    kit.attach();
    // The stationary turntable uses the production pivots in the unladen
    // design pose. Export coordinates are relative to the chassis origin.
    const compression = (spec.massKg * 9.81) / (4 * spec.suspension.springRateNm);
    const ride = spec.wheelRadiusM - rig.wheelOffsets[0]!.y - compression;
    rig.root.position.y = ride;
    for (const [i, wheel] of rig.wheelPivots.entries()) {
      wheel.position.copy(rig.wheelOffsets[i]!);
      wheel.position.y = spec.wheelRadiusM;
    }
    rig.headMat.emissiveIntensity = rig.brakeMat.emissiveIntensity = 0;
    rig.hazardMat.emissiveIntensity = rig.reverseMat.emissiveIntensity = 0;
    kit.animate();
    scene.add(rig.root, ...rig.wheelPivots);
    let azimuth = T.MathUtils.degToRad(42.849),
      elevation = 0.079,
      width = 5.16;
    let interior = false;
    const aim = new T.Vector3();
    const still = renderer.gpu && bayLens(renderer.gpu, scene, lens);
    if (still) owned.push(still);
    function view() {
      const distance = interior ? 1.643 : 8.74;
      const plane = Math.cos(elevation) * distance;
      if (interior) aim.set(0.122, 0.736, -0.1295);
      else aim.set(0, 0.618, 0);
      lens.position.set(
        -Math.sin(azimuth) * plane,
        distance * Math.sin(elevation),
        -Math.cos(azimuth) * plane,
      );
      lens.position.add(aim);
      lens.lookAt(aim);
      lens.fov = T.MathUtils.radToDeg(
        2 * Math.atan(width / (2 * Math.min(lens.aspect, 1.83) * distance)),
      );
      lens.updateProjectionMatrix();
      renderer.render(scene, lens);
      still?.settle(distance - (interior ? 0.196 : 0.65));
    }
    function resize() {
      const w = Math.max(1, container.clientWidth),
        h = Math.max(1, container.clientHeight);
      lens.aspect = w / h;
      renderer.setSize(w, h);
      view();
    }
    resize();
    await renderer.afterSubmission?.();
    abort.throwIfAborted();
    const observer = new ResizeObserver(resize);
    observer.observe(container);
    owned.push({ dispose: () => observer.disconnect() });
    abort.addEventListener('abort', dispose, { once: true });
    return {
      turn(dx: number, dy: number) {
        azimuth = interior ? T.MathUtils.clamp(azimuth - dx, -2.162, -1.8) : azimuth - dx;
        elevation = interior
          ? T.MathUtils.clamp(elevation + dy, 0.127, 0.418)
          : T.MathUtils.clamp(elevation + dy, -0.034, 0.51);
        view();
      },
      zoom(amount: number) {
        width = interior
          ? T.MathUtils.clamp(width + amount * 0.4, 1.012, 2.189)
          : T.MathUtils.clamp(width + amount, 2.39, 6.6);
        view();
      },
      door(open: boolean, detail = false) {
        kit.door?.swing(detail ? 1.186 : open ? 1.02 : 0);
        if (detail) {
          // Same open door and sightline as the full-scale cabin study.
          azimuth = T.MathUtils.degToRad(-114);
          elevation = T.MathUtils.degToRad(20);
          width = 1.792;
        } else if (open || interior) {
          azimuth = T.MathUtils.degToRad(-108);
          elevation = 0.164;
          width = 5.41;
        }
        interior = detail;
        view();
      },
      reset() {
        interior = false;
        azimuth = T.MathUtils.degToRad(42.849);
        elevation = 0.079;
        width = 5.16;
        kit.door?.swing(0);
        view();
      },
    };
  } catch (error) {
    dispose();
    throw error;
  }
}
