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
    const kit = await prepareVehicle(model, rig, renderer, abort, 'r32', undefined, true);
    owned.push(kit);
    abort.throwIfAborted();
    serviceBay(scene, renderer, owned);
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
    const distance = 8.74;
    const still = renderer.gpu && bayLens(renderer.gpu, scene, lens, distance - 0.65);
    if (still) owned.push(still);
    function view() {
      const plane = Math.cos(elevation) * distance;
      const aim = 0.618;
      lens.position.set(
        -Math.sin(azimuth) * plane,
        aim + distance * Math.sin(elevation),
        -Math.cos(azimuth) * plane,
      );
      lens.lookAt(0, aim, 0);
      lens.fov = T.MathUtils.radToDeg(
        2 * Math.atan(width / (2 * Math.min(lens.aspect, 1.83) * distance)),
      );
      lens.updateProjectionMatrix();
      renderer.render(scene, lens);
      still?.settle();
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
        azimuth -= dx;
        elevation = T.MathUtils.clamp(elevation + dy, -0.034, 0.51);
        view();
      },
      zoom(amount: number) {
        width = T.MathUtils.clamp(width + amount, 2.39, 6.6);
        view();
      },
      door(open: boolean) {
        kit.door?.swing(open ? 1.02 : 0);
        if (open) {
          azimuth = T.MathUtils.degToRad(-108);
          elevation = 0.164;
          width = 5.41;
        }
        view();
      },
      reset() {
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
