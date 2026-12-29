import { MathUtils, type Object3D } from 'three';
import { legendPreset } from '../shared/circuit/legends';
import type { VehicleSnapshot } from '../shared/types';

const { drivetrain, track } = legendPreset('one');
const hybrid = track!.hybrid!;
const pack = track!.electric!;

export function onePart(root: Object3D, name: string) {
  const o = root.getObjectByName(name);
  if (!o) throw Error('Missing One Hybrid ' + name);
  return o;
}

type Reading = Pick<VehicleSnapshot, 'engineRpm' | 'track'>;

// Each power trace is a fraction of the corresponding machine's output,
// never a fraction of the combined output. The two H paths can overlap.
export function hybridScreens(cabin: Object3D) {
  const part = (name: string) => onePart(cabin, name);
  const meter = (name: string, max = 1) => {
    const o = part(name);
    return (value = 0) => {
      o.visible = value > 0;
      o.scale.x = MathUtils.clamp(value / max, 0.001, 1);
    };
  };
  const tach = meter('RPMRamp', drivetrain.maxRpm);
  const charge = meter('StateOfCharge');
  const flap = meter('FlapTravel');
  const open = part('DRSOn'),
    closed = part('DRSOff');
  const v6 = meter('Combustion', hybrid.engineKW);
  const crank = meter('CrankDrive', hybrid.crankKW);
  const front = meter('AxlePower', hybrid.frontKW);
  const compressor = meter('CompressorDraw', hybrid.generatorKW);
  const harvest = meter('ExhaustRecovery', hybrid.generatorKW);
  const braking = meter('BrakeRecovery', pack.chargeKW);
  return (v?: Readonly<Reading>) => {
    const e = v?.track?.electric,
      h = v?.track?.hybrid;
    tach(v?.engineRpm);
    charge(e && e.capacityKWh > 0 ? e.energyKWh / e.capacityKWh : 0);
    flap(e?.opening);
    open.visible = (e?.opening ?? 0) >= 0.999;
    closed.visible = !open.visible;
    v6(h?.engineKW);
    crank(h?.crankKW);
    front(h?.frontKW);
    compressor(h?.compressorKW);
    harvest(h?.generatorKW);
    braking(e?.regenKW);
  };
}
