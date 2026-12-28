#!/usr/bin/env python3
"""
Broadcast Audio Master (-14 LUFS) with Procedural BGM, Foley SFX & Voice Ducking.
Combines Kokoro neural voiceover with subtle procedural underscore and timed Foley cues,
sidechain-ducks BGM smoothly during speech, and normalizes via FFmpeg loudnorm.
"""

import argparse
import json
import os
import subprocess
import tempfile
import numpy as np
import soundfile as sf
from scipy import signal

SR = 44100


def load_stereo(path: str) -> np.ndarray:
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tf:
        tmp = tf.name
    try:
        subprocess.run(
            ["ffmpeg", "-y", "-i", path, "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le", tmp],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        data, _ = sf.read(tmp, dtype="float64")
        if data.ndim == 1:
            data = np.column_stack([data, data])
        return data
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


def synth_sfx(kind: str) -> np.ndarray:
    rng = np.random.default_rng(42)
    if kind == "whoosh":
        n = int(0.38 * SR)
        t = np.linspace(0, 0.38, n)
        noise = rng.normal(0, 1, n)
        b, a = signal.butter(3, [180 / (SR / 2), 2600 / (SR / 2)], btype="band")
        filt = signal.lfilter(b, a, noise)
        env = np.sin(np.pi * t / 0.38) ** 1.6
        tone = np.sin(2 * np.pi * (140 + 280 * t / 0.38) * t) * 0.25
        sig = (filt * 0.55 + tone) * env * 0.42
        return np.column_stack([sig, sig * 0.96])

    if kind == "pop":
        n = int(0.11 * SR)
        t = np.linspace(0, 0.11, n)
        freq = 560 * np.exp(-t * 28) + 180
        sig = np.sin(2 * np.pi * np.cumsum(freq) / SR) * np.exp(-t * 38) * 0.52
        return np.column_stack([sig, sig])

    if kind == "chime":
        n = int(0.65 * SR)
        t = np.linspace(0, 0.65, n)
        sig = (
            np.sin(2 * np.pi * 587.33 * t) * 0.45
            + np.sin(2 * np.pi * 880.0 * t) * 0.32
            + np.sin(2 * np.pi * 1174.66 * t) * 0.2
        ) * np.exp(-t * 5.2) * (1 - np.exp(-t * 140)) * 0.42
        return np.column_stack([sig, sig * 0.98])

    if kind == "sub_drop":
        n = int(0.45 * SR)
        t = np.linspace(0, 0.45, n)
        freq = 115 * np.exp(-t * 5.5) + 42
        sig = np.sin(2 * np.pi * np.cumsum(freq) / SR) * np.exp(-t * 6.5) * 0.65
        return np.column_stack([sig, sig])

    if kind == "data_tick":
        n = int(0.06 * SR)
        t = np.linspace(0, 0.06, n)
        sig = np.sin(2 * np.pi * 1320 * t) * np.exp(-t * 75) * 0.35
        return np.column_stack([sig, sig])

    # Default crisp click
    n = int(0.05 * SR)
    t = np.linspace(0, 0.05, n)
    sig = np.sin(2 * np.pi * 920 * t) * np.exp(-t * 95) * 0.36
    return np.column_stack([sig, sig])


def synth_bgm(duration: float, mood: str = "editorial") -> np.ndarray:
    n = int(np.ceil(duration * SR))
    t = np.arange(n, dtype=np.float64) / SR

    progressions = {
        "editorial": [[220.0, 261.63, 329.63], [196.0, 246.94, 293.66], [174.61, 220.0, 261.63], [164.81, 196.0, 246.94]],
        "kinetic": [[146.83, 220.0, 293.66], [164.81, 246.94, 329.63], [174.61, 261.63, 349.23], [196.0, 293.66, 392.0]],
        "precision": [[261.63, 329.63, 392.0], [220.0, 261.63, 329.63], [174.61, 220.0, 261.63], [196.0, 246.94, 293.66]],
        "cinema": [[130.81, 196.0, 261.63], [110.0, 164.81, 220.0], [146.83, 220.0, 293.66], [123.47, 185.0, 246.94]],
    }
    chords = progressions.get(mood, progressions["editorial"])
    bar_sec = 4.0
    left = np.zeros(n, dtype=np.float64)
    right = np.zeros(n, dtype=np.float64)

    num_bars = int(np.ceil(duration / bar_sec))
    for b in range(num_bars):
        s = int(b * bar_sec * SR)
        e = min(n, int((b + 1) * bar_sec * SR))
        if e <= s:
            break
        lt = np.arange(e - s, dtype=np.float64) / SR
        chord = chords[b % len(chords)]
        pad_env = np.minimum(1.0, lt / 0.35) * np.minimum(1.0, (bar_sec - lt) / 0.35)
        pad_env = np.clip(pad_env, 0.0, 1.0)
        pad_l = np.zeros_like(lt)
        pad_r = np.zeros_like(lt)
        for idx, f in enumerate(chord):
            pad_l += np.sin(2 * np.pi * f * lt) * 0.25 + np.sin(2 * np.pi * (f * 2.0) * lt) * 0.06
            pad_r += np.sin(2 * np.pi * (f * 1.003) * lt + 0.4 * idx) * 0.25 + np.sin(2 * np.pi * (f * 2.0) * lt) * 0.06
        # Subtle pulse
        pulse_hz = 2.0 if mood == "kinetic" else 1.0
        pulse = 0.85 + 0.15 * np.sin(2 * np.pi * pulse_hz * lt)
        # Warm bass root
        bass = np.sin(2 * np.pi * (chord[0] * 0.5) * lt) * 0.32
        left[s:e] += (pad_l * pulse + bass) * pad_env
        right[s:e] += (pad_r * pulse + bass) * pad_env

    # Low-pass filter for warm non-intrusive underscore
    b_lp, a_lp = signal.butter(2, 1100.0 / (SR / 2), btype="low")
    left = signal.lfilter(b_lp, a_lp, left)
    right = signal.lfilter(b_lp, a_lp, right)

    # Fade in / out
    fi = min(n, int(0.8 * SR))
    fo = min(n, int(1.2 * SR))
    left[:fi] *= np.linspace(0, 1, fi)
    right[:fi] *= np.linspace(0, 1, fi)
    left[-fo:] *= np.linspace(1, 0, fo)
    right[-fo:] *= np.linspace(1, 0, fo)

    mix = np.column_stack([left, right])
    peak = np.max(np.abs(mix)) or 1.0
    return (mix / peak) * 0.18


def ducking_envelope(voice: np.ndarray, total_n: int, duck_db: float = -10.5) -> np.ndarray:
    env = np.ones(total_n, dtype=np.float64)
    vlen = min(len(voice), total_n)
    mono = np.max(np.abs(voice[:vlen]), axis=1)
    win = max(1, int(0.14 * SR))
    kernel = np.ones(win) / win
    smooth = np.convolve(mono, kernel, mode="same")
    active = np.clip((smooth - 0.012) / 0.05, 0.0, 1.0)
    duck_gain = 10.0 ** (duck_db / 20.0)
    env[:vlen] = 1.0 - active * (1.0 - duck_gain)
    return env


def main():
    parser = argparse.ArgumentParser(description="Master Kokoro voiceover + BGM + SFX to -14 LUFS")
    parser.add_argument("--voice", required=True, help="Kokoro voiceover.wav")
    parser.add_argument("--timeline", required=True, help="timeline.json")
    parser.add_argument("--out", required=True, help="Output master.wav")
    parser.add_argument("--mood", default="editorial", choices=["editorial", "kinetic", "precision", "cinema"])
    parser.add_argument("--events-json", default=None, help="Optional JSON file with [{t, sfx, gain}]")
    args = parser.parse_args()

    with open(args.timeline, "r", encoding="utf-8") as f:
        tl = json.load(f)

    duration = float(tl["duration"])
    total_n = int(np.ceil(duration * SR))

    voice = load_stereo(args.voice)
    if len(voice) < total_n:
        voice = np.vstack([voice, np.zeros((total_n - len(voice), 2))])
    else:
        voice = voice[:total_n]

    bgm = synth_bgm(duration, args.mood)
    env = ducking_envelope(voice, total_n)
    mix = voice * 0.92 + bgm * env[:, None]

    # Add automatic scene-transition Foley cues plus any custom events
    events = []
    for idx, seg in enumerate(tl.get("segments", [])):
        if idx == 0:
            events.append({"t": 0.15, "sfx": "chime", "gain": 0.35})
        else:
            events.append({"t": max(0.0, float(seg["start"]) - 0.08), "sfx": "whoosh", "gain": 0.32})
            events.append({"t": float(seg["start"]) + 0.06, "sfx": "pop", "gain": 0.25})
    if args.events_json and os.path.exists(args.events_json):
        with open(args.events_json, "r", encoding="utf-8") as f:
            events.extend(json.load(f))

    for ev in events:
        t0 = float(ev.get("t", 0.0))
        kind = ev.get("sfx", "pop")
        gain = float(ev.get("gain", 0.3))
        sfx = synth_sfx(kind) * gain
        pos = int(t0 * SR)
        if 0 <= pos < total_n:
            end = min(total_n, pos + len(sfx))
            mix[pos:end] += sfx[: end - pos]

    # Soft limiter before loudnorm
    mix = np.tanh(mix * 1.05) * 0.92

    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tf:
        raw_wav = tf.name
    try:
        sf.write(raw_wav, mix, SR, subtype="PCM_16")
        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-i",
                raw_wav,
                "-af",
                "loudnorm=I=-14:TP=-1.5:LRA=11",
                "-ar",
                str(SR),
                "-ac",
                "2",
                "-c:a",
                "pcm_s16le",
                args.out,
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
    finally:
        if os.path.exists(raw_wav):
            os.unlink(raw_wav)

    print(f"Mastered -14 LUFS audio: {args.out} ({duration:.2f}s, mood={args.mood})")


if __name__ == "__main__":
    main()
