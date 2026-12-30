// Flat rolling pull and brake. No browser, persistence or lap timing.
import assert from 'node:assert/strict';
import { mountainSimulation } from '../../src/mountain-simulation';
import { straight } from './straight';
import { makeInput } from '../headless/scenarios';
import { aerodynamicLoads } from '../../src/physics/track-dynamics';
import { computeEffectiveMu } from '../../src/physics/tire-model';
import { SURFACES } from '../../src/shared/surfaces';
import { STOCK_ASSISTS } from '../../src/shared/driver-settings';
import { recordRevision } from '../../src/shared/circuit/revisions';
async function run(id: 'gt2' | 'gt3') {
  const sim = await mountainSimulation(straight(), 350, id, 731);
  try {
    const p = sim.getPreset(),
      spec = p.track!,
      v = sim.getSnapshot(),
      rig = sim['rig'],
      a = makeInput(0, 0, 0, 0, false);
    a.assists = STOCK_ASSISTS;
    sim.createCircuitField([{ preset: p, mode: 'Sport' }]).stage(0, 350, 0, 11);
    const rows = [];
    let braking = false;
    for (let i = 0; i < 2400; i++) {
      if (v.forwardSpeedMs * 3.6 >= 220) braking = true;
      if (braking && v.forwardSpeedMs * 3.6 <= 80) break;
      a.throttle = braking ? 0 : 1;
      a.brake = braking ? 1 : 0;
      sim.step(a);
      const t = v.track!,
        input = rig['dynamics']!.input;
      const wheels = v.wheels.map((w) => {
        const load = w.normalLoadN,
          fx = w.longitudinalForceN,
          fy = w.lateralForceN;
        const limit =
          load * computeEffectiveMu(p.tire, SURFACES[w.surface].gripMultiplier, load, w.index < 2);
        assert(load > 0 && w.surface === 'asphalt' && Math.hypot(fx, fy) <= limit + 1e-6);
        return { load, fx, fy, limit, requestNm: w.driveTorqueNm, slip: w.slipRatio };
      });
      const kw = (t.axleRearNm * input.speed) / p.wheelRadiusM / 1000;
      assert(
        !v.totalCollisions &&
          !t.axleFrontNm &&
          kw <= input.throttle * spec.powerKW * p.drivetrain.drivetrainEfficiency + 1e-6,
      );
      rows.push({
        i,
        braking,
        ...input,
        gear: v.gear,
        kw,
        boost: t.boost,
        frontDownN: t.frontDownN,
        rearDownN: t.rearDownN,
        dragN: t.dragN,
        axleFrontNm: t.axleFrontNm,
        axleRearNm: t.axleRearNm,
        absMask: t.absMask,
        angularLimits: t.angularLimits,
        wheels,
      });
    }
    assert(braking && v.forwardSpeedMs * 3.6 <= 80);
    const kmh = id === 'gt2' ? 200 : 285;
    const ref = { ...v.track! };
    aerodynamicLoads(spec, p.dragAreaCdA, (kmh / 3.6) ** 2, ref);
    return {
      id,
      revision: recordRevision(id),
      kmh,
      frontKgf: ref.frontDownN / 9.81,
      rearKgf: ref.rearDownN / 9.81,
      rows,
    };
  } finally {
    sim.dispose();
  }
}
console.log(JSON.stringify([await run('gt2'), await run('gt3')]));
