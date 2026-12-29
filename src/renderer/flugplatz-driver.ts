import { MathUtils, type Object3D } from 'three';
import { legendPreset } from '../shared/circuit/legends';
import type { ElectricTelemetry } from '../shared/types';

const spec = legendPreset('idr').track!;

type Current = Pick<
  ElectricTelemetry,
  'motorKW' | 'regenKW' | 'opening' | 'capacityKWh' | 'energyKWh'
>;

function part(root: Object3D, name: string) {
  const o = root.getObjectByName(name);
  if (!o) throw Error('Missing ID-X part ' + name);
  return o;
}

// One row of ten lenses. Motor output fills from the left, recovered
// mechanical power fills from the right. With neither, leave the row dark.
export function powerRow(wheel: Object3D) {
  const lamps = (key: string) => Array.from({ length: 10 }, (_, i) => part(wheel, key + i));
  const draw = lamps('Draw'),
    regen = lamps('Harvest');
  const charge = part(wheel, 'StateOfCharge'),
    flap = part(wheel, 'FlapTravel');
  const open = part(wheel, 'DRSOn'),
    closed = part(wheel, 'DRSOff');
  function meter(group: Object3D, amount: number) {
    group.visible = amount > 0;
    group.scale.x = MathUtils.clamp(amount, 0.001, 1);
  }
  return (e?: Readonly<Current>) => {
    const sending = Math.ceil(((e?.motorKW ?? 0) * 10) / spec.powerKW);
    const harvesting = Math.ceil(((e?.regenKW ?? 0) * 10) / spec.electric!.chargeKW);
    for (let i = 0; i < 10; i++) {
      draw[i]!.visible = i < sending && !harvesting;
      regen[i]!.visible = 9 - i < harvesting;
    }
    meter(charge, e && e.capacityKWh > 0 ? e.energyKWh / e.capacityKWh : 0);
    meter(flap, e?.opening ?? 0);
    open.visible = (e?.opening ?? 0) >= 0.999;
    closed.visible = !open.visible;
  };
}
