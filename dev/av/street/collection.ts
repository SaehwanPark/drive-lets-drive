import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { writeFileSync, readFileSync } from 'node:fs';
import { gunzipSync } from 'node:zlib';
import { ProgressionStore, SAVE_KEY } from '../../../src/progression-store';
import { previousId } from '../../../src/shared/storage-keys';
import { VEHICLE_PRESETS, VEHICLE_PRESET_ORDER } from '../../../src/shared/presets';
import { applyUpgradeLoadout, UPGRADE_CATALOG, UPGRADE_SLOTS } from '../../../src/shared/upgrades';
import {
  VEHICLE_ECONOMY_CATALOG,
  parseProgressionState,
  createInitialProgression,
  purchaseVehicle,
  selectOwnedVehicle,
  purchaseUpgrade,
} from '../../../src/shared/progression';
import { modelFor } from '../../../src/shared/vehicle-media';

const path = 'docs/data/drive/61a/saves.json.gz';
const prior: { storage: Record<string, string> }[] = JSON.parse(
  gunzipSync(readFileSync(path)).toString(),
);
const key = previousId + ':progression:v1';
const raw = prior[2]!.storage[key]!;
const original = parseProgressionState(JSON.parse(raw));
assert(original && original.license === 'issued' && original.activeVehicleId === 'rr_classic');
const data = new Map([[key, raw]]);
const open = () =>
  new ProgressionStore(() => ({
    getItem: (k) => data.get(k) ?? null,
    setItem: (k, v) => data.set(k, v),
    removeItem: (k) => data.delete(k),
  }));
const store = open();
const restored = store.load();
assert.deepEqual(restored, original);
assert.equal(data.get(SAVE_KEY), raw);
const budget = VEHICLE_PRESET_ORDER.reduce(
  (n, id) =>
    n +
    VEHICLE_ECONOMY_CATALOG[id].price +
    UPGRADE_SLOTS.reduce(
      (cost, slot) => cost + UPGRADE_CATALOG[slot][2].cost + UPGRADE_CATALOG[slot][1].cost,
      0,
    ),
  0,
);
// Only the in-memory fixture has a workshop allowance.
let state = { ...restored, wallet: budget };
const cars = [];
for (const id of VEHICLE_PRESET_ORDER) {
  const owned = state.ownedVehicleIds.includes(id);
  const price = VEHICLE_ECONOMY_CATALOG[id].price;
  // Exercise the zero-price starter too, from the other starting car.
  const probe = owned
    ? createInitialProgression(id === 'ff_compact' ? 'rr_classic' : 'ff_compact', price)
    : state;
  assert.equal(selectOwnedVehicle(probe, id), null);
  const bought = purchaseVehicle(probe, id);
  assert(bought && bought.wallet === probe.wallet - price && bought.activeVehicleId === id);
  if (!owned) state = bought;
  assert.equal(purchaseVehicle(state, id), null);
  const chosen = selectOwnedVehicle(state, id);
  assert(chosen && chosen.activeVehicleId === id);
  state = chosen;
  let cost = 0;
  for (const slot of UPGRADE_SLOTS) {
    const current = state.upgradesByVehicle[id][slot];
    const tier = current === 0 ? 1 : 2;
    const next = purchaseUpgrade(state, id, slot);
    assert(next && next.upgradesByVehicle[id][slot] === tier);
    const charge = UPGRADE_CATALOG[slot][tier].cost;
    assert.equal(state.wallet - next.wallet, charge);
    cost += charge;
    state = next;
  }
  const effective = applyUpgradeLoadout(VEHICLE_PRESETS[id], state.upgradesByVehicle[id]);
  assert(effective.preset.brakeForceMaxN > VEHICLE_PRESETS[id].brakeForceMaxN);
  const file = modelFor(id)!.shell;
  assert.equal(file.path, 'av/cars/' + id + '.glb');
  assert.equal(
    createHash('sha256')
      .update(readFileSync('public/' + file.path))
      .digest('hex'),
    file.sha256,
  );
  cars.push({ id, owned, price, cost, parts: state.upgradesByVehicle[id], model: file.sha256 });
}
assert.equal(state.ownedVehicleIds.length, 8);
store.save(state);
assert.equal(store.saveIssue, null);
assert.deepEqual(open().load(), state);
assert.equal(data.get(key), raw);
writeFileSync(
  process.argv[2]!,
  JSON.stringify(
    {
      path,
      slot: 2,
      original: original.ownedVehicleIds,
      active: original.activeVehicleId,
      license: original.license,
      budget,
      remaining: state.wallet,
      cars,
      selected: state.activeVehicleId,
      legacyKept: true,
    },
    null,
    2,
  ) + '\n',
);
console.log(
  'Restored',
  original.activeVehicleId,
  original.ownedVehicleIds.length,
  'owned, saved',
  cars.length,
  'cars with',
  UPGRADE_SLOTS.length,
  'parts each',
);
