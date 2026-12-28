#!/usr/bin/env python3
"""
Kokoro Neural TTS Voiceover Generator & Timeline Aligner.
Synthesizes segment-by-segment voiceover audio with kokoro-onnx, measures exact
timestamps for frame-accurate visual synchronization, stitches a clean WAV,
and writes timeline.json + captions.srt.
"""

import argparse
import json
import os
import re
from pathlib import Path
import numpy as np
import soundfile as sf
from kokoro_onnx import Kokoro

DEFAULT_MODEL = "/home/antigravity/scratch/kokoro/kokoro-v1.0.onnx"
DEFAULT_VOICES = "/home/antigravity/scratch/kokoro/voices-v1.0.bin"


def trim_silence(audio: np.ndarray, sr: int, threshold: float = 0.008, pad_ms: int = 35) -> np.ndarray:
    idx = np.where(np.abs(audio) > threshold)[0]
    if len(idx) == 0:
        return audio
    pad = int(sr * pad_ms / 1000.0)
    start = max(0, int(idx[0]) - pad)
    end = min(len(audio), int(idx[-1]) + pad)
    return audio[start:end]


def format_srt_time(sec: float) -> str:
    ms = int(round(max(0.0, sec) * 1000))
    h = ms // 3600000
    m = (ms % 3600000) // 60000
    s = (ms % 60000) // 1000
    rem = ms % 1000
    return f"{h:02d}:{m:02d}:{s:02d},{rem:03d}"


def build_word_cues(text: str, start: float, end: float) -> list[dict]:
    words = [w for w in re.split(r"\s+", text.strip()) if w]
    if not words:
        return []
    weights = [max(2, len(re.sub(r"[^a-zA-Z0-9]", "", w))) + (3 if w[-1] in ".,;:!?" else 0) for w in words]
    total_w = float(sum(weights))
    dur = max(0.05, end - start)
    cues = []
    t = start
    for w, wt in zip(words, weights):
        wd = dur * (wt / total_w)
        cues.append({"word": w, "start": round(t, 3), "end": round(t + wd, 3)})
        t += wd
    return cues


def main():
    parser = argparse.ArgumentParser(description="Generate Kokoro TTS voiceover + timeline.json")
    parser.add_argument("--script", required=True, help="Input script JSON file")
    parser.add_argument("--out-dir", required=True, help="Output directory for voiceover.wav, timeline.json, captions.srt")
    parser.add_argument("--model", default=os.environ.get("KOKORO_MODEL", DEFAULT_MODEL))
    parser.add_argument("--voices", default=os.environ.get("KOKORO_VOICES", DEFAULT_VOICES))
    args = parser.parse_args()

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    with open(args.script, "r", encoding="utf-8") as f:
        spec = json.load(f)

    default_voice = spec.get("voice", "af_heart")
    default_speed = float(spec.get("speed", 1.03))
    lead_in = float(spec.get("lead_in", 0.45))
    tail_out = float(spec.get("tail_out", 1.1))
    lang = spec.get("lang", "en-us")

    kokoro = Kokoro(args.model, args.voices)
    sr = 24000
    chunks = [np.zeros(int(lead_in * sr), dtype=np.float32)]
    cursor = lead_in

    segments_out = []
    all_captions = []
    srt_lines = []

    for i, seg in enumerate(spec["segments"]):
        text = seg["text"].strip()
        voice = seg.get("voice", default_voice)
        speed = float(seg.get("speed", default_speed))
        pause_after = float(seg.get("pause_after", 0.35))

        samples, seg_sr = kokoro.create(text, voice=voice, speed=speed, lang=lang)
        sr = seg_sr
        samples = trim_silence(samples.astype(np.float32), sr)

        seg_start = cursor
        seg_dur = len(samples) / float(sr)
        seg_end = seg_start + seg_dur

        chunks.append(samples)
        if pause_after > 0:
            chunks.append(np.zeros(int(pause_after * sr), dtype=np.float32))

        scene_end = seg_end + pause_after
        word_cues = build_word_cues(text, seg_start, seg_end)

        segments_out.append({
            "id": seg["id"],
            "act": i + 1,
            "title": seg.get("title", seg["id"]),
            "text": text,
            "voice": voice,
            "speech_start": round(seg_start, 3),
            "speech_end": round(seg_end, 3),
            "start": round(seg_start if i > 0 else 0.0, 3),
            "end": round(scene_end, 3),
            "duration": round(scene_end - (seg_start if i > 0 else 0.0), 3),
            "words": word_cues,
        })

        # Split captions into short readable phrases (<= 9 words each)
        chunk_size = 8
        for j in range(0, len(word_cues), chunk_size):
            sub = word_cues[j : j + chunk_size]
            c_text = " ".join(w["word"] for w in sub)
            c_start = sub[0]["start"]
            c_end = sub[-1]["end"]
            all_captions.append({"start": c_start, "end": c_end, "text": c_text})
            idx_num = len(all_captions)
            srt_lines.append(f"{idx_num}\n{format_srt_time(c_start)} --> {format_srt_time(c_end)}\n{c_text}\n")

        cursor = scene_end

    # Extend last scene end with tail_out
    chunks.append(np.zeros(int(tail_out * sr), dtype=np.float32))
    total_duration = round(cursor + tail_out, 3)
    if segments_out:
        segments_out[-1]["end"] = total_duration
        segments_out[-1]["duration"] = round(total_duration - segments_out[-1]["start"], 3)

    full_audio = np.concatenate(chunks)
    # Peak normalize voiceover to -2 dBFS before mixing
    peak = float(np.max(np.abs(full_audio))) if len(full_audio) else 1.0
    if peak > 0:
        full_audio = full_audio * (0.8 / peak)

    wav_path = out_dir / "voiceover.wav"
    sf.write(str(wav_path), full_audio, sr, subtype="PCM_16")

    timeline = {
        "title": spec.get("title", "Video Showcase"),
        "skill": spec.get("skill", ""),
        "voice": default_voice,
        "duration": total_duration,
        "sample_rate": sr,
        "segments": segments_out,
        "captions": all_captions,
    }
    with open(out_dir / "timeline.json", "w", encoding="utf-8") as f:
        json.dump(timeline, f, indent=2)

    with open(out_dir / "captions.srt", "w", encoding="utf-8") as f:
        f.write("\n".join(srt_lines))

    print(f"Generated Kokoro voiceover: {wav_path} ({total_duration:.2f}s, {len(segments_out)} acts, voice={default_voice})")


if __name__ == "__main__":
    main()
