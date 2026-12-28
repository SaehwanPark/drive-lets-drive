"""Master only the original GT-32 cue. Run at repository root after pnpm install."""

import hashlib
import io
import subprocess
import sys
from pathlib import Path

import imageio_ffmpeg
import numpy as np
import pyloudnorm
import soundfile
from scipy.signal import butter, sosfilt

RATE = 48000
T = np.arange(60000) / RATE
METER = pyloudnorm.Meter(RATE)


def delay(wave, dt):
    n = round(dt * RATE)
    return np.pad(wave, (n, 0))[: len(T)]


def gate(on, full, hold, end):
    return np.clip((T - on) / (full - on), 0, 1) * np.clip((end - T) / (end - hold), 0, 1)


def band(wave, lo, hi):
    return sosfilt(butter(2, (lo, hi), "bandpass", fs=RATE, output="sos"), wave)


def trip(start, noise):
    # Steel plunger meets the ring, bounces once, then releases against its stop.
    dt = np.maximum(0, T - start)
    strike = 0.29 * band(noise, 1120, 6870) + 0.92 * band(noise, 330, 1650)
    for hz, decay, energy in [(254, 48, 0.23), (723, 31, 0.17), (1448, 64, 0.115)]:
        strike += energy * np.sin(2 * np.pi * hz * dt) * np.exp(-decay * dt)
    return (dt > 0) * np.exp(-44 * dt) * strike


def crank():
    rng = np.random.default_rng(198908)
    buzz, cone, gear, hiss = rng.normal(size=(4, len(T)))
    y = 1.44 * trip(0.025, gear) + 0.57 * trip(0.052, hiss) + 0.45 * trip(0.676, buzz)
    drag = band(cone, 315, 910)
    whirr = band(buzz, 1310, 4670)
    teeth = band(gear, 2650, 7720)
    throb = band(cone, 82, 282)
    # The pinion slows under each compression. Its pitch follows the same pulses.
    press = 0
    for i, (at, width) in enumerate(
        [(0.142, 0.147), (0.279, 0.119), (0.396, 0.093), (0.481, 0.083), (0.564, 0.068)]
    ):
        u = np.clip((T - at) / width, 0, 1)
        press += np.sin(np.pi * u**0.66) ** 2.65 * (0.68 + 0.093 * i)
        y += (0.16 + 0.04 * i) * trip(at + 0.02, buzz)
    free = gate(0.093, 0.22, 0.59, 0.719)
    spin = np.clip((T - 0.072) / 0.536, 0, 1) ** 0.48
    hz = (162 + 302 * spin) * (1 - 0.155 * press) + 109 * band(buzz, 7, 152)
    phase = np.cumsum(hz) * (2 * np.pi / RATE)
    ring = 0.024 * np.sin(phase) + 0.014 * np.sin(phase * 3.03)
    y += free * (0.338 + press) * (0.355 * drag + 0.148 * whirr + 0.045 * teeth + 0.45 * ring)
    y += (
        free
        * (0.37 + 0.58 * press)
        * (
            0.047 * np.sin(phase * 1.81)
            + 0.051 * np.sin(phase * 0.975)
            + 0.115 * band(gear, 775, 1570)
        )
    )
    y += 0.48 * gate(0.07, 0.161, 0.584, 0.732) * press * throb
    # Air through an open throttle on the first firing, then the flap closes.
    draw = gate(0.584, 0.649, 0.727, 0.891) ** 1.56
    y += gate(0.602, 0.71, 1.093, 1.21) * (
        0.12 * band(cone, 175, 610) + 0.061 * band(gear, 1180, 3720)
    )
    y += draw * (0.238 * band(hiss, 1760, 8120) + 0.09 * whirr + 0.31 * drag)
    return y


def mix():
    stem = subprocess.check_output(["node_modules/.bin/tsx", "dev/av/haruna/starter.ts"])
    engine, exhaust = np.frombuffer(stem, "<f4").reshape(len(T), 2).T
    bay = band(crank() + 3.61 * engine, 45, 12200)
    tail = band(exhaust, 33, 3880)
    body = band(bay + tail, 76, 2540)
    left = bay + 2.11 * delay(tail, 0.0081) + 0.31 * delay(body, 0.0044)
    right = 0.88 * delay(bay, 0.00021) + 2.34 * delay(tail, 0.0078) + 0.22 * delay(body, 0.0097)
    y = np.column_stack(
        (
            left + 0.23 * delay(body, 0.026) + 0.09 * delay(bay, 0.056),
            right - 0.19 * delay(body, 0.035) + 0.093 * delay(bay, 0.061),
        )
    )
    y = np.tanh(1.6 * y) * gate(0.003, 0.009, 1.083, 1.249)[:, None]
    return y * 10 ** ((-20 - METER.integrated_loudness(y)) / 20)


def master(dst):
    pcm = mix().astype("<f4")
    opus = subprocess.check_output(
        [
            imageio_ffmpeg.get_ffmpeg_exe(),
            "-loglevel",
            "error",
            "-f",
            "f32le",
            "-ar",
            "48000",
            "-ac",
            "2",
            "-i",
            "pipe:0",
            "-bitexact",
            "-c:a",
            "libopus",
            "-b:a",
            "160k",
            "-f",
            "ogg",
            "pipe:1",
        ],
        input=pcm.tobytes(),
    )
    audio, sr = soundfile.read(io.BytesIO(opus))
    assert audio.shape == (60000, 2) and sr == RATE and 0 < np.max(np.abs(audio)) < 1
    print("pcm", hashlib.sha256(pcm.tobytes()).hexdigest())
    print(
        "opus",
        hashlib.sha256(opus).hexdigest(),
        np.abs(audio).max(),
        METER.integrated_loudness(audio),
    )
    dst.write_bytes(opus)


if __name__ == "__main__":
    master(Path(sys.argv[1]))
