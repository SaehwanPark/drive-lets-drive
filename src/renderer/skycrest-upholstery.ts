import type { MeshPhysicalNodeMaterial, Node } from 'three/webgpu';
import type { Object3D } from 'three';
import type { HarunaReflection } from './haruna-reflection';
import {
  cameraPosition,
  dot,
  floor,
  fwidth,
  hash,
  materialColor,
  mix,
  mx_fractal_noise_float,
  mx_noise_float,
  mx_noise_vec3,
  transformNormalToView,
  normalLocal,
  normalView,
  normalWorld,
  objectPosition,
  output,
  positionGeometry,
  positionLocal,
  positionViewDirection,
  positionWorld,
  reflectVector,
  smoothstep,
  vec2,
  vec3,
  vec4,
} from 'three/tsl';

// Small grain belongs to the upholstery. Fade its contrast past the
// sampling limit. The masks and instrument markings keep sharp edges.
export function upholstery(
  mat: MeshPhysicalNodeMaterial,
  night: Node<'float'>,
  driver: Node<'float'>,
  cluster?: Object3D,
  probe?: HarunaReflection['optics'],
) {
  const high = smoothstep(-0.43, 0.93, normalWorld.y);
  const open = high.max(normalView.x.abs().mul(0.35).add(0.23));
  const ambient = mix(vec3(0.155, 0.169, 0.185), vec3(0.027, 0.038, 0.062), night);
  // A short return from the shaded instruments grazes the steering
  // column and the fingers. Keep this attached to the cluster as Cabin
  // moves between the car and the driver's eye. It cannot light the seats.
  const dark = smoothstep(0.65, 1, night);
  let light = open.mul(ambient);
  if (cluster) {
    const toward = objectPosition(cluster).sub(positionWorld);
    const distance = toward.length().max(0.001);
    const reach = smoothstep(0.125, 0.493, distance).oneMinus();
    const facing = dot(normalWorld, toward.div(distance)).max(0).mul(0.79).add(0.21);
    const dial = vec3(0.114, 0.136, 0.117).mul(facing).mul(reach);
    // Diffuse road return through the screen. Upturned leather and
    // cloth catch more of the sky than the underside of the dashboard.
    const road = vec3(0.048, 0.045, 0.042).mul(high.mul(0.91).add(0.09));
    light = light.add(road.add(dial).mul(dark));
  }
  const bounce = materialColor.rgb.sqrt().mul(light);
  const base = output.rgb.mul(high.mul(0.24).add(0.55)).add(bounce);
  let shell: Node<'vec3'> = vec3(0);
  if (mat.name === 'Helmet' && probe) {
    // The rigid shell looks past the head restraint through the side
    // windows. Keep the crown under the headliner and let glancing light
    // from the road and dials catch the sides above the dark cloth.
    const flank = normalLocal.x.abs().mul(0.59).add(0.41);
    const edge = dot(normalView, positionViewDirection).abs().oneMinus().clamp(0, 1);
    const side = vec3(reflectVector.x, reflectVector.y.clamp(-0.18, 0.34), reflectVector.z);
    const ray = probe.gather(side, 5.47);
    const window = ray.div(ray.add(0.32)).mul(edge.mul(0.24).add(0.23));
    const rim = vec3(0.096, 0.112, 0.119).mul(dark).mul(edge.mul(0.5).add(0.5)).mul(probe.weight);
    shell = window.add(rim).mul(flank);
  } else if (mat.name === 'Twill' && probe) {
    // The upright shoulder is forward of the head restraint. It catches
    // the windscreen return even when the rear of the seat is in shadow.
    const facing = smoothstep(-0.48, 0.56, normalWorld.y);
    const side = probe.gather(normalWorld.add(vec3(0, 0.38, 0)), 6.6);
    const screen = vec3(0.091, 0.094, 0.106).mul(dark).mul(probe.weight);
    shell = side
      .div(side.add(0.37))
      .mul(0.23)
      .add(screen)
      .mul(materialColor.rgb.sqrt())
      .mul(facing);
  }
  const gloves = mat.name === 'Glove back' || mat.name === 'Palm' || mat.name === 'Glove piping';
  const rim = mat.name === 'Wheel hide' || mat.name === 'Leather thread' || mat.name === 'Fell';
  if (probe && cluster && (gloves || rim)) {
    // The dipped beams return through the screen. Look towards the road
    // just above the instrument hood, in the car's actual heading.
    const windscreen = objectPosition(cluster)
      .sub(cameraPosition)
      .add(vec3(0, 0.222, 0))
      .normalize();
    const road = probe.gather(windscreen, 6.7);
    const returnLight = road.div(road.add(0.111)).mul(0.7).add(0.3);
    const incidence = dot(windscreen, normalWorld).max(0);
    const edge = dot(normalView, positionViewDirection).abs().oneMinus().clamp(0, 1);
    const gloss = smoothstep(0.27, 0.92, dot(windscreen, reflectVector));
    const light = dark.mul(driver).mul(probe.weight).mul(returnLight);
    if (gloves) {
      const lift = incidence.mul(0.57).add(high.mul(0.36)).add(0.25);
      const thread = mat.name === 'Glove piping' ? 0.101 : 0.051;
      const leather = vec3(1.01, 0.975, 0.94).mul(lift).mul(thread);
      // Keep the arc of contact dark. Use the flexed glove in its own
      // coordinate frame so the shade follows the thumb as it opens.
      const gap = vec2(positionLocal.xy.length().sub(0.178), positionLocal.z).length();
      const contact = smoothstep(0.015, 0.037, gap).mul(0.68).add(0.32);
      shell = light.mul(leather.add(edge.mul(edge).mul(0.042)).add(gloss.mul(0.022))).mul(contact);
    } else {
      // A narrower, cooler reflection on the worn leather separates it
      // from the soft glove. Leave the lower half in the dash's shadow.
      const line = mat.name === 'Wheel hide' ? 0.007 : 0.052;
      const highlight = gloss.mul(0.061).add(edge.mul(edge).mul(0.028)).add(line);
      shell = light
        .mul(vec3(0.79, 0.96, 1.14))
        .mul(highlight)
        .mul(high.mul(0.6).add(0.4));
    }
  }
  // The glove is cut from fine leather. At the eye the larger cells
  // appropriate to pile would each span several pixels.
  if (mat.name === 'Glove back' || mat.name === 'Palm') {
    const pore = mx_noise_vec3(positionGeometry.mul(792));
    const fold = mx_noise_float(positionGeometry.mul(vec3(71, 217, 86)));
    const fade = smoothstep(0.71, 1.65, fwidth(positionGeometry).length().mul(792)).oneMinus();
    const hide = fold.mul(0.124).add(pore.z.mul(fade).mul(0.183)).add(1);
    mat.normalNode = transformNormalToView(normalLocal.add(pore.mul(fade).mul(0.076)).normalize());
    mat.roughnessNode = fold.mul(0.098).add(pore.y.mul(fade).mul(0.087)).add(mat.roughness);
    mat.outputNode = vec4(base.add(shell).mul(hide), output.a);
    return;
  }
  const fabric = mat.sheen > 0;
  const carpet = mat.name === 'Mat' || mat.name === 'Floor pile';
  const grain = positionGeometry.mul(carpet ? 378 : fabric ? 487 : 791);
  const fibre = hash(dot(floor(grain), vec3(1, 223, 1087))).sub(0.5);
  const fade = smoothstep(0.73, 2.41, fwidth(grain).length()).oneMinus();
  // Pile bends in small clumps, independently of the angular weft. Keep
  // the lower-frequency variation as individual fibres become too fine.
  const lay = fabric
    ? mx_fractal_noise_float(positionGeometry.mul(vec3(129, 192, 154)), 3, 2.31, 0.627)
    : mx_noise_float(positionGeometry.mul(268));
  const nap = lay.mul(carpet ? 0.213 : fabric ? 0.102 : 0.137);
  const pattern = fibre.mul(fade).mul(carpet ? 1.12 : fabric ? 0.771 : 0.452);
  mat.outputNode = vec4(base.mul(nap.add(pattern).add(1).max(0.24)).add(shell), output.a);
}
