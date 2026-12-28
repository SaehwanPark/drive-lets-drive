import * as T from 'three';
import { MeshPhysicalNodeMaterial, MeshStandardNodeMaterial, type Node } from 'three/webgpu';
import { attribute, output, uniform, vec3 } from 'three/tsl';
import { coverScatter, projectorGlass, plateLight } from './skycrest-signals';
import type { BuiltVehicleMeshes } from './vehicle-rig';
import type { HarunaReflection } from './haruna-reflection';
import { upholstery } from './skycrest-upholstery';
import { dielectric, footprint, clearCover, shadeBarrel, surface } from './skycrest-surfaces';

const seat = new Set([
  'Padded dash',
  'Satin console',
  'Black ABS',
  'Horn surround',
  'Wheel hide',
  'Leather thread',
  'Fell',
  'Trim edge',
  'Thread',
  'Baffle',
  'Instrument',
  'Mask',
  'Palm',
  'Glove back',
  'Glove piping',
  'Seam',
  'Webbing',
  'Helmet',
]);
const markings = new Set(['Ivory', 'Needle', 'Dial red', 'Filter blue', 'Filter green']);

// These properties belong to the attachment. Paint identity, live signal
// intensity and the road reflection field continue to be owned by the rig.
export function skycrestFinish(
  v: BuiltVehicleMeshes,
  body: T.Object3D,
  paint: T.MeshStandardMaterial,
  plate?: T.Material,
  optics?: 'bay' | HarunaReflection['optics'],
) {
  const {
    bodyMat: coat,
    glassMat: glass,
    brakeMat: stop,
    headMat: head,
    reverseMat: reverse,
    hazardMat: signal,
  } = v;
  const finish = {
    roughness: coat.roughness,
    metalness: coat.metalness,
    clearcoat: coat.clearcoat,
    clearcoatRoughness: coat.clearcoatRoughness,
  };
  const hue = coat.color.clone();
  const lamps = [stop, head, signal, reverse].map((light) => ({
    light,
    color: light.color.clone(),
    emissive: light.emissive.clone(),
  }));
  const original = new Map<T.Mesh, T.MeshStandardMaterial>();
  const pieces = new Map<T.MeshStandardMaterial, MeshPhysicalNodeMaterial>();
  const load: ReturnType<typeof footprint>[] = [];
  const worn = new Set<MeshPhysicalNodeMaterial>();
  const covers: [T.Mesh, T.Mesh][] = [];
  const shells = new Map<T.MeshStandardMaterial, MeshPhysicalNodeMaterial>();
  const cluster = body.getObjectByName('DialMount');
  const night = uniform(0);
  const driver = uniform(0);
  const power = uniform(0);
  const emitter = stop instanceof MeshStandardNodeMaterial ? stop.emissiveNode : null;
  const nodes = coat instanceof MeshPhysicalNodeMaterial;
  const windows = (
    glass instanceof MeshPhysicalNodeMaterial ? (glass.outputNode ?? output) : output
  ) as Node<'vec4'>;

  function panel(mesh: T.Object3D) {
    if (!(mesh instanceof T.Mesh) || !(mesh.material instanceof T.MeshStandardMaterial)) return;
    const m = mesh.material;
    if (
      !('ior' in m.userData) ||
      m === coat ||
      m === stop ||
      m === head ||
      m === signal ||
      m === reverse ||
      m.name === 'Ground'
    )
      return;
    if (m.transparent) {
      mesh.castShadow = false;
      m.depthWrite = false;
      mesh.renderOrder = m.name === 'Projector lens' ? 1 : 2;
    }
    if (!nodes) return;
    let part = pieces.get(m);
    if (!part) {
      part = m.transparent ? dielectric(m, windows, driver, optics, power) : surface(m);
      if (m.name === 'Projector lens') {
        projectorGlass(part, night);
      } else if (m.name === 'Pressed glass') {
        coverScatter(part, night);
      } else if (m.name === 'Pewter') {
        shadeBarrel(part);
      } else if (m.vertexColors && ['Grille', 'Shadow', 'Intake', 'Wheel arch'].includes(m.name)) {
        // These unprinted surfaces carry the visibility of the assembled
        // parts. The recessed shelves also screen the reflected ceiling.
        part.aoNode = attribute('color', 'vec3').r;
      } else if (m.name === 'Heater') {
        // Finest wire is narrower than a displayed pixel in the mirror.
        // Let it contribute partial coverage beneath the rear pane.
        part.transparent = true;
        part.depthWrite = false;
        part.opacity = 0.437;
        part.roughness = 0.592;
      } else if (markings.has(m.name)) {
        // Daylight reaches the card obliquely beneath the brow. Night
        // backlighting follows the same dimmer as the rest of the cluster.
        // From behind the car, the instrument hoods and recessed readouts
        // suppress the telltales at a shallow angle through the backlight.
        const dial = night.mul(-0.105).add(0.34);
        const aperture = driver.mul(0.87).add(0.13);
        part.emissiveNode = vec3(m.color.r, m.color.g, m.color.b).mul(dial).mul(aperture);
      } else if (m.userData.sheen || seat.has(m.name))
        upholstery(part, night, driver, cluster, optics === 'bay' ? undefined : optics);
      pieces.set(m, part);
    }
    if (
      m.name === 'Ruby' ||
      (optics === 'bay' && (m.name === 'Pressed glass' || m.name === 'Amber'))
    ) {
      let dome = shells.get(m);
      if (!dome) {
        dome = clearCover(m, windows, optics);
        shells.set(m, dome);
      }
      const gloss = new T.Mesh(mesh.geometry, dome);
      gloss.name = m.name === 'Ruby' ? 'Combination reflection' : m.name + ' reflection';
      gloss.renderOrder = mesh.renderOrder + 1;
      covers.push([mesh, gloss]);
    }
    original.set(mesh, m);
    mesh.material = part;
  }

  function apply() {
    if (hue.getHex() === 0x4a5263) coat.color.copy(paint.color);
    coat.roughness = paint.roughness;
    coat.metalness = paint.metalness;
    coat.clearcoat = paint.userData.clearcoat;
    coat.clearcoatRoughness = paint.userData.coatRoughness;
    head.color.setRGB(0.172, 0.153, 0.13);
    head.emissive.setRGB(1, 0.819, 0.573);
    reverse.color.setRGB(0.643, 0.634, 0.592);
    signal.color.setRGB(0.512, 0.261, 0.032);
    stop.color.setRGB(0.143, 0.001, 0.004);
    if (stop instanceof MeshStandardNodeMaterial) {
      // Two distinct pools of light behind each annular cover.
      const prism = attribute('color', 'vec3');
      stop.emissiveNode = prism
        .mul(vec3(4.9, 0.597, 0.139))
        .add(vec3(0.36, 0.023, 0.002))
        .mul(power);
      stop.needsUpdate = true;
    }
    plateLight(plate, night);
    body.traverse(panel);
    for (const [lens, gloss] of covers) lens.add(gloss);
    for (const bearing of v.wheelPivots) {
      const turn = bearing.children.find((p) => p.name.startsWith('Steer_'));
      if (!turn) continue;
      const spin = turn.children.find((p) => p.name.startsWith('Spin_'));
      if (!spin || !nodes) continue;
      let patch: ReturnType<typeof footprint> | undefined;
      turn.traverse((mesh) => {
        if (!(mesh instanceof T.Mesh) || !(mesh.material instanceof T.MeshStandardMaterial)) return;
        if (!mesh.name.startsWith('Tread')) {
          panel(mesh);
          return;
        }
        if (!patch) load.push((patch = footprint(spin, mesh)));
        const rubber = surface(mesh.material);
        patch.fit(rubber);
        original.set(mesh, mesh.material);
        mesh.material = rubber;
        worn.add(rubber);
      });
    }
  }
  return {
    apply,
    illuminate(glow: number) {
      night.value = glow;
    },
    update(inside = false) {
      driver.value = inside ? 1 : 0;
      // 0.15 is the old unlit reflector's floor. The red lens and the
      // silvered bowl now supply it without energising the filament.
      const energy = stop.emissiveIntensity;
      power.value = energy > 1 ? energy : Math.max(0, energy - 0.15) * 1.81;
      for (const patch of load) patch.update();
    },
    dispose() {
      for (const [, gloss] of covers) gloss.removeFromParent();
      for (const shell of shells.values()) shell.dispose();
      for (const [mesh, material] of original) mesh.material = material;
      for (const material of pieces.values()) material.dispose();
      for (const material of worn) material.dispose();
      for (const { light, color, emissive } of lamps) {
        light.color.copy(color);
        light.emissive.copy(emissive);
      }
      if (stop instanceof MeshStandardNodeMaterial) {
        stop.emissiveNode = emitter;
        stop.needsUpdate = true;
      }
      coat.color.copy(hue);
      Object.assign(coat, finish);
    },
  };
}
