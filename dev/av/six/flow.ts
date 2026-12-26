// A throttle plate, inlet mass, rotor and relief tail have separate time
// constants. The order carrier is identical for both installations.
const TAU = 2 * Math.PI;

export function flow(mid: boolean) {
  let gas = 0,
    pressure = 0,
    air = 0,
    relief = 0,
    shaft = 0,
    rpm = 950,
    whistle = 0,
    low = 0,
    top = 0,
    seed = 3107;
  return (speed: number, load: number) => {
    rpm += (speed - rpm) * 0.004;
    gas += (load - gas) * 0.003;
    const boost = mid ? 0 : gas * Math.min(1, Math.max(0, (rpm - 1800) / 2450));
    pressure += (boost - pressure) * (boost > pressure ? 0.00012 : 0.0005);
    relief = Math.max(pressure - boost, relief * 0.99981);
    const port = mid ? (rpm > 5800 ? 1 : rpm > 4800 ? 0.54 : 0.27) : 0.36 + 0.4 * pressure;
    air += (port * gas - air) * (mid ? 0.0019 : 0.0009);
    shaft = (shaft + rpm / 960000) % 6;
    whistle = (whistle + (940 + 1710 * pressure) / 48000) % 1;
    seed = (Math.imul(seed, 22695477) + 1) | 0;
    const n = seed / 2147483648;
    low += 0.078 * (n - low);
    top += 0.46 * (n - top);
    const base = shaft * TAU;
    const power = 0.36 + 0.52 * gas + 0.12 * pressure;
    const crank =
      0.62 * Math.sin(base + 0.19 * low) +
      0.27 * Math.sin(base * 2 + 0.75) +
      0.21 * Math.cos(base * 3) +
      0.18 * Math.sin(base * 0.5);
    const breath =
      air *
      (0.23 * Math.cos(4 * base + 0.34) +
        0.18 * Math.sin(7 * base) +
        0.7 * low +
        0.24 * (top - low));
    const spin = 0.09 * pressure * Math.sin(whistle * TAU) + relief * (top - low) * 0.85;
    return 0.23 * Math.tanh(1.25 * (power * crank + breath + spin));
  };
}
