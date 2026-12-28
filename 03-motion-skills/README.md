# 03 · Motion-Skills Showcase

- **Source Skill:** [iart-ai/motion-skills](https://github.com/iart-ai/motion-skills)
- **Applied Skills:** `motion-art-direction`, `chart-animation`, `animated-infographic`, `animation-principles`
- **Voiceover Engine:** Kokoro ONNX v1.0 (`bf_emma`, 24 kHz neural TTS)
- **Audio Master:** `-14 LUFS` stereo mix with sidechain-ducked precision underscore & Foley
- **Video Output (Baseline):** [`output/motion_skills_showcase.mp4`](./output/motion_skills_showcase.mp4)
- **Hero Screenshot (Baseline):** [`output/screenshot.png`](./output/screenshot.png)
- **Video Output (MotionMaxxing Edition):** [`output/motion_skills_motionmaxxing.mp4`](./output/motion_skills_motionmaxxing.mp4) ([`motionmaxxing.html`](./motionmaxxing.html) · [`NOTE.md`](./NOTE.md))
- **Hero Screenshot (MotionMaxxing Edition):** [`output/screenshot_motionmaxxing.png`](./output/screenshot_motionmaxxing.png)

## Why This Justifies Motion-Skills' Potential

`iart-ai/motion-skills` teaches coding agents **senior motion design judgment** rather than generic dark-neon dashboards:
1. **Locked Motion Language (`motion-language.json`)** — Commits to Calm-Sharp editorial direction (`cubic-bezier(0.22, 1, 0.36, 1)`, 60 ms stagger, zero chrome, zero glow, warm archival `#F6F2E9` paper + single vermilion `#D9381E` accent).
2. **The Chart Is The Film (`chart-animation`)** — Full-bleed acceleration staircase where step width directly encodes duration without needing a legend.
3. **Spring-Physics Overtake & Tabular Counters** — Physical weight on ranking passes and jitter-free tabular-nums counters.
4. **Animated Infographics** — Spring icon overshoot pops synchronized with path-drawing connectors.

## Reproduce

```bash
python3 ../shared/kokoro_voiceover.py --script script.json --out-dir output
python3 ../shared/audio_master.py --voice output/voiceover.wav --timeline output/timeline.json --out output/master.wav --mood precision
node ../shared/render_video.mjs --dir . --audio output/master.wav --out output/motion_skills_showcase.mp4 --screenshot output/screenshot.png
```
