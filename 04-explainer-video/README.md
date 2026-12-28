# 04 · Explainer-Video Showcase

- **Source Skill:** [doorlessai/explainer-video](https://github.com/doorlessai/explainer-video)
- **Worlds Demonstrated:** Three.js Physical Daylight Gallery (`ACESFilmicToneMapping` + `PCFSoftShadowMap`), Vox Halftone Journalism, Kurzgesagt Cosmos, 3Blue1Brown Manim Vector Field
- **Voiceover Engine:** Kokoro ONNX v1.0 (`bm_george`, 24 kHz neural TTS)
- **Audio Master:** `-14 LUFS` stereo mix with sidechain-ducked cinematic underscore & Foley
- **Video Output (Baseline):** [`output/explainer_video_showcase.mp4`](./output/explainer_video_showcase.mp4)
- **Hero Screenshot (Baseline):** [`output/screenshot.png`](./output/screenshot.png)
- **Video Output (MotionMaxxing Edition):** [`output/explainer_video_motionmaxxing.mp4`](./output/explainer_video_motionmaxxing.mp4) ([`motionmaxxing.html`](./motionmaxxing.html) · [`NOTE.md`](./NOTE.md))
- **Hero Screenshot (MotionMaxxing Edition):** [`output/screenshot_motionmaxxing.png`](./output/screenshot_motionmaxxing.png)

## Why This Justifies Explainer-Video's Potential

`doorlessai/explainer-video` replaces expensive per-second generative video APIs with **deterministic pure Three.js & Canvas cinema at $0 AI video cost**:
1. **Lit 3D Physical Worlds** — Real Three.js PBR monoliths, metallic brass geometry, `ACESFilmicToneMapping`, and `PCFSoftShadowMap` shadows.
2. **100+ Iconic YouTube Channel Styles** — Seamless multi-act transitions through Vox Halftone editorial journalism, Kurzgesagt flat-vector orbital dioramas, and 3Blue1Brown mathematical vector fields.
3. **Deterministic Frame-Exact Rendering** — Pure function-of-`t` motion synchronized to Kokoro neural narration and broadcast `-14 LUFS` mastering.

## Reproduce

```bash
python3 ../shared/kokoro_voiceover.py --script script.json --out-dir output
python3 ../shared/audio_master.py --voice output/voiceover.wav --timeline output/timeline.json --out output/master.wav --mood cinema
node ../shared/render_video.mjs --dir . --audio output/master.wav --out output/explainer_video_showcase.mp4 --screenshot output/screenshot.png
```
