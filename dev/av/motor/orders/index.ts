// Keep reflections in wall-clock time as the crank accelerates. Valve and
// exhaust pulses are separated in crank angle, not by a fixed playback delay.
function pipe(hz: number, ms: number) {
  const pole = Math.exp(-1 / (48 * ms));
  const c = 2 * pole * Math.cos((2 * Math.PI * hz) / 48000);
  const d = pole * pole;
  let y = 0,
    z = 0;
  return (excitation: number) => {
    const next = c * y - d * z + excitation;
    z = y;
    y = next;
    return y * Math.sin((2 * Math.PI * hz) / 48000);
  };
}
export function orderRig(dry: boolean) {
  const tail = pipe(129, 10),
    port = pipe(534, 3.5),
    shell = pipe(2670, 0.89),
    back = pipe(75, 11);
  let crank = 0,
    gas = 0,
    air = 0,
    rpm = 0,
    cut = 0,
    noise = 187;
  return (speed: number, load: number, shift: boolean, hold: boolean) => {
    if (hold) return 0;
    if (shift) cut = 2450;
    gas += ((cut > 0 ? 0 : load) - gas) * (cut > 0 ? 0.009 : 0.0019);
    if (cut > 0) cut--;
    rpm += (speed - rpm) * 0.004;
    if (rpm < 10) rpm = speed;
    const old = crank;
    crank = (old + rpm / 960000) % 6;
    const fire = Math.floor(old) !== Math.floor(crank);
    const intake = Math.floor(old + 0.57) !== Math.floor(crank + 0.57);
    const cam = Math.floor(old + 0.22) !== Math.floor(crank + 0.22);
    noise = (Math.imul(22695477, noise) + 1) | 0;
    const flutter = noise / 2147483648;
    const p = crank * 2 * Math.PI;
    const shot = fire ? (1 + 0.12 * flutter) * (0.34 + gas * 0.66) : 0;
    const exhaust = tail(shot);
    const draw = port(intake ? 0.77 * gas : 0.003 * flutter * gas);
    const valve = shell(cam ? 0.38 : 0);
    const coast = back(fire ? (1 - gas) * 0.5 : 0);
    air += 0.13 * (flutter - air);
    const orders = 0.72 * Math.sin(p) + 0.33 * Math.sin(2 * p + 0.4) + 0.19 * Math.sin(4 * p);
    return (
      0.224 *
      Math.tanh(
        (0.46 + 0.47 * gas) * orders +
          (dry ? 0 : 0.49 * exhaust + 0.41 * draw + 0.33 * valve + 0.54 * coast + 0.26 * gas * air),
      )
    );
  };
}
