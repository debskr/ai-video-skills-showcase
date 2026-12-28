# 01 · OpenMontage Showcase

- **Source Skill:** [OpenMontageInc/OpenMontage](https://github.com/OpenMontageInc/OpenMontage)
- **Voiceover Engine:** Kokoro ONNX v1.0 (`am_michael`, 24 kHz neural TTS)
- **Audio Master:** `-14 LUFS` stereo mix with sidechain-ducked underscore and scene Foley
- **Video Output:** [`output/openmontage_showcase.mp4`](./output/openmontage_showcase.mp4)
- **Hero Screenshot:** [`output/screenshot.png`](./output/screenshot.png)

## Why This Justifies OpenMontage's Potential

OpenMontage turns an AI coding agent into an **executive producer control plane**:
1. **YAML Pipeline Manifest (`pipeline.yaml`)** — Declares stages, director skills, checkpoint policies, and budget constraints upfront.
2. **Stage-Director Architecture** — Separates scripting, voice performance, scene direction, compositing, and automated self-review (`meta/reviewer`).
3. **181 Auto-Discovered Modular Tools** — Unifies video, graphics, 3D, TTS, and subtitles with strict `Estimate → Reserve → Reconcile` cost governance.
4. **Living Backlot Multi-Track Assembly** — Frame-locks video, kinetic overlays, Kokoro narration, Foley, and captions for reproducible delivery.

## Reproduce

```bash
python3 ../shared/kokoro_voiceover.py --script script.json --out-dir output
python3 ../shared/audio_master.py --voice output/voiceover.wav --timeline output/timeline.json --out output/master.wav --mood editorial
node ../shared/render_video.mjs --dir . --audio output/master.wav --out output/openmontage_showcase.mp4 --screenshot output/screenshot.png
```
