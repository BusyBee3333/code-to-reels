#!/usr/bin/env python3
"""Burton house SFX kit — soft, lowpassed, dry-tutor-brand sounds.
Usage:
    from sfx_kit import Mix, whoosh, pop, thunk, tick, riser, buzz_bed
    m = Mix(duration=10.0)
    m.add(whoosh(0.5, 0.45), at=0.05)
    m.add(thunk(0.8), at=2.32)
    m.add(buzz_bed('assets/burt-wing-buzz.wav', 7.0), at=3.0)
    m.write('audio.wav')
"""
import numpy as np, wave

SR = 44100

def _lowpass(x, a):
    y = np.zeros_like(x)
    for i in range(1, len(x)):
        y[i] = y[i-1] + a * (x[i] - y[i-1])
    return y

def _env(n, att, rel):
    e = np.ones(n)
    na, nr = max(1, int(att * SR)), max(1, int(rel * SR))
    e[:na] = np.linspace(0, 1, na)
    e[-nr:] *= np.linspace(1, 0, nr)
    return e

def whoosh(dur=0.5, vol=0.5, soft=0.10):
    """Air movement. soft: lowpass coefficient — smaller = darker/softer."""
    n = int(dur * SR)
    x = _lowpass(np.random.randn(n), soft) * _env(n, dur * 0.45, dur * 0.5)
    return x / (np.max(np.abs(x)) + 1e-9) * vol

def pop(f=320, vol=0.4):
    """Object pop-in. Vary f 300-520Hz across consecutive pops."""
    n = int(0.09 * SR); t = np.arange(n) / SR
    return np.sin(2 * np.pi * f * t) * np.exp(-t * 45) * vol

def thunk(vol=0.7):
    """Heavy landing."""
    n = int(0.35 * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * 82 * t) * np.exp(-t * 12)
    nc = int(0.012 * SR)
    s[:nc] += np.random.randn(nc) * 0.5
    return s * vol

def tick(vol=0.22):
    """Text-in blip."""
    n = int(0.05 * SR); t = np.arange(n) / SR
    return np.sin(2 * np.pi * 880 * t) * np.exp(-t * 90) * vol

def riser(dur=1.1, vol=0.35):
    """Anticipation swell for morphs; peak it at the crossfade moment."""
    n = int(dur * SR); t = np.arange(n) / SR
    f = 110 + 340 * (t / dur) ** 2
    ph = 2 * np.pi * np.cumsum(f) / SR
    s = (np.sin(ph) + 0.4 * np.sin(2.01 * ph)) * np.linspace(0.15, 1, n)
    s += _lowpass(np.random.randn(n), 0.06) * np.linspace(0, 0.8, n)
    return s / (np.max(np.abs(s)) + 1e-9) * vol * _env(n, dur * 0.8, dur * 0.15)

def buzz_bed(wav_path, dur, gain=0.30, settle_gain=0.12, fade_in=0.4, settle_after=None):
    """Burt's wing buzz, looped. Ducks to settle_gain near the end (or after settle_after s)."""
    with wave.open(wav_path) as f:
        buzz = np.frombuffer(f.readframes(f.getnframes()), dtype=np.int16).astype(float) / 32767
    n = int(dur * SR)
    loop = np.tile(buzz, int(np.ceil(n / len(buzz))))[:n]
    g = np.full(n, gain)
    nf = int(fade_in * SR)
    g[:nf] = np.linspace(0, gain, nf)
    ns = int((settle_after or dur * 0.88) * SR)
    if ns < n:
        g[ns:] = np.linspace(gain, settle_gain, n - ns)
    return loop * g

class Mix:
    def __init__(self, duration):
        self.buf = np.zeros(int(duration * SR))

    def add(self, sig, at=0.0):
        i0 = int(at * SR); i1 = min(len(self.buf), i0 + len(sig))
        self.buf[i0:i1] += sig[: i1 - i0]

    def write(self, path, peak=0.82):
        out = self.buf / (np.max(np.abs(self.buf)) + 1e-9) * peak
        pcm = (out * 32767).astype(np.int16)
        with wave.open(path, "w") as f:
            f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR)
            f.writeframes(pcm.tobytes())
        return path
