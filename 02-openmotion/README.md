# 02 · OpenMotion Showcase

- **Source Skill:** [nexu-io/openmotion](https://github.com/nexu-io/openmotion)
- **Applied Library Recipes:** `openmotion-electric-impact-type`, `openmotion-smooth-wipes`, `openmotion-brandkit`
- **Voiceover Engine:** Kokoro ONNX v1.0 (`af_bella`, 24 kHz neural TTS)
- **Audio Master:** `-14 LUFS` stereo mix with sidechain-ducked kinetic underscore & Foley
- **Video Output:** [`output/openmotion_showcase.mp4`](./output/openmotion_showcase.mp4)
- **Hero Screenshot:** [`output/screenshot.png`](./output/screenshot.png)

## Why This Justifies OpenMotion's Potential

OpenMotion is a full-stack open-source agentic video studio featuring **300+ Motion.md guides** and **104 composable skills**:
1. **Electric Impact Type Spec** — Deep navy `#0F1C2E → #1E3350` backdrop, giant condensed tabular figures punching in `108% → 100%` in `250ms` shifting white to signal red `#E8262F`, and disciplined single-red-accent growth bars.
2. **Live Brandkit Token Switching (`brandkit.json`)** — Demonstrates one HTML/CSS/JS composition smoothly wiping across 3 brand identities without altering keyframes.
3. **Multi-Platform Export** — Simultaneous `16:9` widescreen and `9:16` Shorts/Reels/TikTok preview rendered from one deterministic codebase.

## Reproduce

```bash
python3 ../shared/kokoro_voiceover.py --script script.json --out-dir output
python3 ../shared/audio_master.py --voice output/voiceover.wav --timeline output/timeline.json --out output/master.wav --mood kinetic
node ../shared/render_video.mjs --dir . --audio output/master.wav --out output/openmotion_showcase.mp4 --screenshot output/screenshot.png
```
