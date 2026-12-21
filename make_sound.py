"""Original 18-second stereo water effects for the three splash comparisons.

Run with python make_sound.py (NumPy and SciPy). No samples or sound libraries
are used. This is illustrative sound design, not a calculation of acoustic pressure.
"""

from pathlib import Path
import numpy as np
from scipy import ndimage, signal
from scipy.io.wavfile import write

SR = 48_000
NUM = 18 * SR
rng = np.random.default_rng(29017)
ur = rng.uniform
dry = np.zeros((NUM, 2))


def timeline(d):
    return np.arange(round(SR * d)) / SR


def ramp(x):
    return 0.5 - 0.5 * np.cos(np.pi * np.clip(x, 0, 1))


def fade(t, a, r):
    return ramp(t / a) * ramp((t[-1] - t) / r)


def band(x, lo, hi, n=2):
    filt = signal.butter(n, (lo, hi), btype="bandpass", fs=SR, output="sos")
    return signal.sosfilt(filt, x, axis=0)


def noise(t, lo, hi):
    w = band(rng.normal(size=t.shape), lo, hi)
    return w / (np.sqrt(np.mean(w * w)) + 1e-12)


def drift(t, rate):
    x = np.arange(0, t[-1] + 2 / rate, 1 / rate)
    return np.interp(t, x, rng.uniform(0.19, 1.40, x.shape))


def osc(freq):
    return np.sin(np.cumsum(freq) * 2 * np.pi / SR)


def place(at, y, pan=0):
    idx = round(at * SR)
    n = min(len(y), NUM - idx)
    if n <= 0:
        return
    a = 0.25 * np.pi * (pan + 1)
    dry[idx : idx + n, 0] += y[:n] * np.cos(a)
    dry[idx : idx + n, 1] += y[:n] * np.sin(a)


def bubble(at, radius, amp, pan, stretch=1):
    # Approximate near-surface bubble resonance with radius in mm.
    f = np.clip(3260.0 / radius, 120, 6500)
    decay = stretch * ur(0.009, 0.024) * (550 / f) ** 0.57
    t = timeline(6.5 * decay)
    w = f * (1 + ur(0.065, 0.30) * (1 - np.exp(-t / (0.62 * decay))))
    y = osc(w) + 0.09 * osc(w * 2.017)
    y += 0.15 * noise(t, f * 0.24, f * 1.7) * np.exp(-t / decay)
    env = fade(t, max(0.0004, decay * 0.17), 0.0018) * np.exp(-t / decay)
    place(at, amp * y * env, pan)


def drop(at, gain, stretch):
    pan = ur(-0.79, 0.79)
    t = timeline(0.046 * stretch)
    place(
        at,
        gain
        * 0.24
        * noise(t, 750 / stretch, 6300 / stretch)
        * fade(t, 0.001, 0.002)
        * np.exp(-t / (0.006 * stretch)),
        pan,
    )
    radius = ur(1.3, 5.6) * stretch
    bubble(at + 0.004 * stretch, radius, gain * 0.82, pan, stretch)
    if ur() < 0.72:
        bubble(
            at + ur(0.011, 0.042) * stretch, 0.69 * radius, gain * 0.35, pan, stretch
        )


def surge(at, dur, depth, strength, width, slow):
    # Independent near and far turbulent layers on both sides of the cavity.
    for side in (-1, 1):
        for lo, hi, level, rise, tail, lag in [
            (57, 197, 0.62, 0.027, 0.21, 0),
            (100, 550, 0.74, 0.082, 0.24, 0.01),
            (310, 1800, 0.54, 0.068, 0.33, 0.02),
            (800, 3300, 0.27, 0.110, 0.20, 0.05),
            (2550, 7120, 0.18, 0.185, 0.20, 0.035),
        ]:
            t = timeline(dur)
            u = t / dur
            env = fade(u, rise, 0.18) * np.exp(-u / tail)
            env *= drift(u, ur(11, 27)) * (0.46 + 0.54 * drift(u, ur(80, 151)))
            y = noise(t, lo / depth, hi / depth) * env * level
            place(at + lag * dur, y * strength, side * ur(0.17, width))
    for _ in range(round(114 * dur / slow)):
        # A dense cluster of impacts then a widening, quieter distribution.
        q = rng.beta(1.05, 2.9)
        freq = np.exp(ur(np.log(370), np.log(5100))) / depth
        radius = 3260.0 / freq
        amp = ur(0.032, 0.31) * strength * np.exp(-1.84 * q)
        bubble(at + q * dur, radius, amp, ur(-width, width), slow)
    for _ in range(round(57 * dur / slow)):
        q = rng.beta(1.6, 3.6)
        t = timeline(ur(0.005, 0.046) * slow)
        f = ur(770, 4600) / depth
        spritz = noise(t, 0.6 * f, 1.7 * f) * np.hanning(len(t))
        place(
            at + q * dur,
            ur(0.040, 0.165) * strength * np.exp(-q * 2) * spritz,
            ur(-width, width),
        )


def splash(at, power, stretch, depth):
    t = timeline(0.44 * stretch)
    u = t / stretch
    # Wet contact and low, hollow deceleration, with a short entrained air pocket.
    y = (
        0.49 * osc((70 + 136 * np.exp(-u * 29)) / depth) * np.exp(-u * 8)
        + 0.23 * noise(t, 83 / depth, 380 / depth) * np.exp(-u * 13)
        + 0.13 * noise(t, 310 / depth, 2140 / depth) * np.exp(-u * 43)
    )
    place(at, power * y * fade(u, 0.003, 0.02))
    surge(at, 1.40 * stretch, depth, power * 0.60, 0.69, stretch)
    surge(
        at + 0.42 * stretch, 2.55 * stretch, 0.85 * depth, power * 0.34, 0.93, stretch
    )
    # Entrained bubble bursts, later return splash and sparse final drips.
    for when, pitch, a in [
        (0.068, 219, 0.37),
        (0.134, 354, 0.29),
        (0.20, 452, 0.21),
        (0.48, 280, 0.18),
        (0.58, 571, 0.15),
        (0.9, 697, 0.115),
    ]:
        bubble(
            at + when * stretch,
            (3260 / pitch) * depth * ur(0.9, 1.1),
            a * power,
            ur(-0.32, 0.32),
            stretch,
        )
    close = at + 2.17 * stretch
    surge(close, 1.98 * stretch, depth, 0.235 * power, 0.79, stretch)
    for _ in range(36):
        q = ur(0, 1)
        d = 0.76 * stretch + q * (5.0 - 0.76 * stretch)
        drop(at + d, power * ur(0.04, 0.19) * (1 - 0.77 * q), stretch)


# All three panels within a shot are synchronous and share one sonic event.
splash(0.600, 1.00, 1.0, 1.0)
splash(6.600, 0.97, 1.035, 1.08)
splash(12.800, 0.95, 1.54, 1.39)

# Quiet room and residual water movement. No score or narration.
t = timeline(18)
for side in (-0.86, 0.86):
    place(
        0,
        (
            0.008 * noise(t, 74, 260)
            + 0.0025 * noise(t, 260, 800)
            + 0.0006 * noise(t, 1100, 2850)
        )
        * (0.48 + 0.52 * drift(t, 0.9)),
        side,
    )
# Short ceramic reflections, then a decorrelated, dark room response.
mix = dry.copy()
for lag, amount in [
    (0.0034, 0.083),
    (0.0062, -0.057),
    (0.0097, 0.079),
    (0.0151, 0.051),
    (0.0236, -0.031),
]:
    k = round(lag * SR)
    mix[k:] += amount * dry[:-k, ::-1]
for ch in (0, 1):
    u = timeline(1.1)
    ir = noise(u, 135, 4600) * np.exp(-u * 6.6) * fade(u, 0.021, 0.05)
    ir /= np.linalg.norm(ir)
    mix[:, ch] += 0.245 * signal.fftconvolve(dry[:, ch], ir)[:NUM]

mix = band(mix, 38, 13500)
mix *= fade(t, 0.142, 0.48)[:, None]


def loudness(x):
    # ITU-R BS.1770 K weighting and gated 400 ms blocks.
    k = signal.lfilter(
        [1.53512486, -2.69169619, 1.19839281], [1, -1.69065929, 0.73248077], x, axis=0
    )
    k = signal.lfilter([1, -2, 1], [1, -1.99004745, 0.99007225], k, axis=0)
    p = (k * k).sum(axis=1).reshape(-1, 4800).mean(axis=1)
    p = np.convolve(p, np.ones(4) / 4, mode="valid")
    p = p[p > 10 ** ((-70 + 0.691) / 10)]
    return -0.691 + 10 * np.log10(p[p > np.mean(p) * 0.10].mean())


def cap(x):
    peak = ndimage.maximum_filter1d(abs(x).max(axis=1), size=2881)
    gain = np.minimum(1.0, 0.714 / np.maximum(peak, 1.0e-8))
    h = np.hanning(2305)
    gain = signal.fftconvolve(
        np.pad(gain, (1152, 1152), mode="edge"), h / h.sum(), mode="valid"
    )
    return x * gain[:, None]


for _ in range(5):
    mix = cap(mix * 10 ** ((-18.3 - loudness(mix)) / 20))
print(f"{loudness(mix):.1f} LUFS, {20*np.log10(np.max(abs(mix))):.2f} dBFS peak")
pcm = np.rint(mix * 32767).astype("<i2")
write(Path(__file__).resolve().with_name("mix.wav"), SR, pcm)
